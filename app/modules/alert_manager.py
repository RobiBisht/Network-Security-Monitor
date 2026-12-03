from datetime import datetime, timedelta


def initialize_alert_table(connection):
    """Create the security alerts table if it does not exist."""
    connection.execute("""
        CREATE TABLE IF NOT EXISTS traffic_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule TEXT NOT NULL,
            severity TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            packet_count INTEGER DEFAULT 0,
            recommendation TEXT,
            destination_ip TEXT,
            destination_port INTEGER,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open'
        )
    """)
    connection.commit()


def save_alerts(connection, findings):
    """Save findings while preventing recent duplicate alerts."""
    created_at = datetime.now()
    created_at_text = created_at.strftime("%Y-%m-%d %H:%M:%S")
    duplicate_cutoff = (
        created_at - timedelta(minutes=5)
    ).strftime("%Y-%m-%d %H:%M:%S")

    saved_count = 0

    for finding in findings:
        rule = finding.get("rule", "UNKNOWN")
        severity = finding.get("severity", "Low")
        title = finding.get("title", "Security finding")
        packet_count = finding.get("packet_count", 0)
        destination_ip = finding.get("destination_ip")
        destination_port = finding.get("destination_port")

        existing_alert = connection.execute("""
            SELECT id
            FROM traffic_alerts
            WHERE rule = ?
              AND severity = ?
              AND title = ?
              AND packet_count = ?
              AND destination_ip IS ?
              AND destination_port IS ?
              AND created_at >= ?
            LIMIT 1
        """, (
            rule,
            severity,
            title,
            packet_count,
            destination_ip,
            destination_port,
            duplicate_cutoff
        )).fetchone()

        if existing_alert:
            continue

        connection.execute("""
            INSERT INTO traffic_alerts (
                rule,
                severity,
                title,
                description,
                packet_count,
                recommendation,
                destination_ip,
                destination_port,
                created_at,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Open')
        """, (
            rule,
            severity,
            title,
            finding.get("description", ""),
            packet_count,
            finding.get("recommendation", ""),
            destination_ip,
            destination_port,
            created_at_text
        ))

        saved_count += 1

    connection.commit()
    return saved_count


def get_alerts(connection, limit=100):
    """Return the most recent alerts."""
    cursor = connection.execute("""
        SELECT *
        FROM traffic_alerts
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    columns = [description[0] for description in cursor.description]

    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]


def update_alert_status(connection, alert_id, status):
    """Update an alert's status."""
    if status not in ("Open", "Reviewed", "Resolved"):
        raise ValueError("Invalid alert status")

    cursor = connection.execute("""
        UPDATE traffic_alerts
        SET status = ?
        WHERE id = ?
    """, (status, alert_id))

    connection.commit()
    return cursor.rowcount > 0
