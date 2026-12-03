from flask import (
    Blueprint,
    jsonify,
    current_app,
    render_template,
    request,
    make_response
)

from app.database.db import get_db

from app.modules.network_monitor import (
    get_network_interfaces,
    get_network_statistics
)

from app.modules.packet_monitor import capture_packets

from app.modules.traffic_analyzer import analyze_packets

from app.modules.alert_manager import (
    initialize_alert_table,
    save_alerts,
    get_alerts,
    update_alert_status
)

from app.modules.report_generator import generate_security_report


main = Blueprint("main", __name__)


@main.route("/")
def home():
    return render_template("index.html")


@main.route("/packets")
def packet_monitor_page():
    return render_template("packets.html")


@main.route("/alerts")
def alert_monitor_page():
    return current_app.send_static_file("alerts.html")


@main.route("/reports")
def reports_page():
    return current_app.send_static_file("reports.html")


@main.route("/api/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "Network Security Monitor"
    })


@main.route("/api/dashboard")
def dashboard():
    connection = get_db(current_app.config["DATABASE"])
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM devices")
        total_devices = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM security_events")
        total_events = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE severity = 'High'
        """)
        high_alerts = cursor.fetchone()[0]

        cursor.execute("""
            SELECT *
            FROM security_events
            ORDER BY created_at DESC
            LIMIT 5
        """)

        recent_events = [dict(row) for row in cursor.fetchall()]

        return jsonify({
            "total_devices": total_devices,
            "total_events": total_events,
            "high_alerts": high_alerts,
            "recent_events": recent_events
        })

    finally:
        connection.close()


@main.route("/api/devices")
def devices():
    connection = get_db(current_app.config["DATABASE"])

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM devices
            ORDER BY last_seen DESC
        """)

        results = [dict(row) for row in cursor.fetchall()]

        return jsonify(results)

    finally:
        connection.close()


@main.route("/api/events")
def events():
    connection = get_db(current_app.config["DATABASE"])

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM security_events
            ORDER BY created_at DESC
        """)

        results = [dict(row) for row in cursor.fetchall()]

        return jsonify(results)

    finally:
        connection.close()


@main.route("/api/network/interfaces")
def network_interfaces():
    return jsonify({
        "interfaces": get_network_interfaces()
    })


@main.route("/api/network/statistics")
def network_statistics():
    return jsonify(get_network_statistics())


@main.route("/api/packets")
def packet_data():
    connection = None

    try:
        packets = capture_packets(
            packet_count=10,
            timeout=5
        )

        connection = get_db(current_app.config["DATABASE"])
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS captured_packets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                source_ip TEXT NOT NULL,
                destination_ip TEXT NOT NULL,
                protocol TEXT NOT NULL,
                source_port INTEGER,
                destination_port INTEGER,
                packet_size INTEGER NOT NULL
            )
        """)

        for packet in packets:
            cursor.execute("""
                INSERT INTO captured_packets (
                    timestamp,
                    source_ip,
                    destination_ip,
                    protocol,
                    source_port,
                    destination_port,
                    packet_size
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                packet["timestamp"],
                packet["source_ip"],
                packet["destination_ip"],
                packet["protocol"],
                packet["source_port"],
                packet["destination_port"],
                packet["packet_size"]
            ))

        connection.commit()

        return jsonify({
            "status": "success",
            "total_packets": len(packets),
            "packets": packets,
            "saved_to_database": True
        })

    except Exception:
        current_app.logger.exception("Packet capture failed")

        if connection:
            connection.rollback()

        return jsonify({
            "status": "error",
            "message": "Packet capture or database storage failed."
        }), 500

    finally:
        if connection:
            connection.close()


@main.route("/api/packets/history")
def packet_history():
    connection = get_db(current_app.config["DATABASE"])

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM captured_packets
            ORDER BY id DESC
            LIMIT 100
        """)

        packets = [dict(row) for row in cursor.fetchall()]

        return jsonify({
            "status": "success",
            "total_packets": len(packets),
            "packets": packets
        })

    except Exception:
        current_app.logger.exception("Packet history retrieval failed")

        return jsonify({
            "status": "error",
            "message": "Could not retrieve packet history."
        }), 500

    finally:
        connection.close()


# Analyze the latest 100 saved packets and save findings as alerts.
@main.route("/api/packets/analyze")
def packet_analysis():
    connection = get_db(current_app.config["DATABASE"])

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM captured_packets
            ORDER BY id DESC
            LIMIT 100
        """)

        packets = [dict(row) for row in cursor.fetchall()]

        results = analyze_packets(packets)

        initialize_alert_table(connection)

        saved_count = save_alerts(
            connection,
            results["findings"]
        )

        results["alerts_saved"] = saved_count

        return jsonify(results)

    except Exception:
        current_app.logger.exception("Packet analysis failed")

        return jsonify({
            "status": "error",
            "message": "Could not analyze captured packets."
        }), 500

    finally:
        connection.close()


# Retrieve saved security alerts.
@main.route("/api/alerts", methods=["GET"])
def alert_history():
    connection = get_db(current_app.config["DATABASE"])

    try:
        initialize_alert_table(connection)

        alerts = get_alerts(connection)

        return jsonify({
            "status": "success",
            "total_alerts": len(alerts),
            "alerts": alerts
        })

    except Exception:
        current_app.logger.exception("Alert retrieval failed")

        return jsonify({
            "status": "error",
            "message": "Could not retrieve security alerts."
        }), 500

    finally:
        connection.close()


# Update an alert's status.
@main.route("/api/alerts/<int:alert_id>/status", methods=["POST"])
def change_alert_status(alert_id):
    connection = get_db(current_app.config["DATABASE"])

    try:
        initialize_alert_table(connection)

        data = request.get_json(silent=True) or {}
        status = data.get("status")

        if not isinstance(status, str):
            return jsonify({
                "status": "error",
                "message": "A valid alert status is required."
            }), 400

        try:
            updated = update_alert_status(
                connection,
                alert_id,
                status
            )
        except ValueError:
            return jsonify({
                "status": "error",
                "message": "Status must be Open, Reviewed, or Resolved."
            }), 400

        if not updated:
            return jsonify({
                "status": "error",
                "message": "Alert not found."
            }), 404

        return jsonify({
            "status": "success",
            "message": "Alert status updated.",
            "alert_id": alert_id,
            "new_status": status
        })

    except Exception:
        current_app.logger.exception("Alert status update failed")

        return jsonify({
            "status": "error",
            "message": "Could not update alert status."
        }), 500

    finally:
        connection.close()


@main.route("/api/alerts/statistics")
def alert_statistics():
    connection = get_db(current_app.config["DATABASE"])

    try:
        initialize_alert_table(connection)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_alerts,
                SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) AS open_alerts,
                SUM(CASE WHEN status = 'Reviewed' THEN 1 ELSE 0 END) AS reviewed_alerts,
                SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) AS resolved_alerts
            FROM traffic_alerts
        """)

        result = dict(cursor.fetchone())

        return jsonify({
            "status": "success",
            "statistics": {
                key: value or 0
                for key, value in result.items()
            }
        })

    except Exception:
        current_app.logger.exception("Alert statistics retrieval failed")

        return jsonify({
            "status": "error",
            "message": "Could not retrieve alert statistics."
        }), 500

    finally:
        connection.close()


# Generate and download the PDF security report.
@main.route("/api/reports/security")
def download_security_report():
    connection = get_db(current_app.config["DATABASE"])

    try:
        initialize_alert_table(connection)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM traffic_alerts
            ORDER BY id DESC
        """)

        alerts = [dict(row) for row in cursor.fetchall()]

        cursor.execute("""
            SELECT
                COUNT(*) AS total_alerts,
                SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) AS open_alerts,
                SUM(CASE WHEN status = 'Reviewed' THEN 1 ELSE 0 END) AS reviewed_alerts,
                SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) AS resolved_alerts
            FROM traffic_alerts
        """)

        result = dict(cursor.fetchone())

        statistics = {
            key: value or 0
            for key, value in result.items()
        }

        pdf_data = generate_security_report(
            alerts,
            statistics
        )

        response = make_response(pdf_data)
        response.headers["Content-Type"] = "application/pdf"
        response.headers["Content-Disposition"] = (
            'attachment; filename="NetGuard_Security_Report.pdf"'
        )

        return response

    except Exception:
        current_app.logger.exception("PDF report generation failed")

        return jsonify({
            "status": "error",
            "message": "Could not generate the security report."
        }), 500

    finally:
        connection.close()
