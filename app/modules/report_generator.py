from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def generate_security_report(alerts, statistics):
    """Generate a PDF security report from NetGuard alert data."""

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="NetGuard Security Report",
        author="NetGuard Network Security Monitoring System"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#123B63"),
        fontSize=22,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#526477"),
        fontSize=10,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#123B63"),
        spaceBefore=12,
        spaceAfter=8
    )

    cell_style = ParagraphStyle(
        "CellText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    story = []

    generated_at = datetime.now().strftime("%d %B %Y, %I:%M:%S %p")

    story.append(Paragraph("NETGUARD", title_style))
    story.append(
        Paragraph("Network Security Monitoring Report", subtitle_style)
    )
    story.append(
        Paragraph(
            f"<b>Generated:</b> {escape(generated_at)}",
            styles["Normal"]
        )
    )
    story.append(Spacer(1, 12))

    story.append(Paragraph("1. Executive Summary", heading_style))

    summary_data = [
        ["Metric", "Count"],
        ["Total Alerts", str(statistics.get("total_alerts", 0))],
        ["Open Alerts", str(statistics.get("open_alerts", 0))],
        ["Reviewed Alerts", str(statistics.get("reviewed_alerts", 0))],
        ["Resolved Alerts", str(statistics.get("resolved_alerts", 0))]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[95 * mm, 65 * mm],
        repeatRows=1
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123B63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F1F5F9")),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 14))

    story.append(Paragraph("2. Severity Distribution", heading_style))

    severity_counts = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Other": 0
    }

    for alert in alerts:
        severity = str(alert.get("severity") or "Other")
        if severity in severity_counts:
            severity_counts[severity] += 1
        else:
            severity_counts["Other"] += 1

    severity_data = [["Severity", "Number of Alerts"]]

    for severity, count in severity_counts.items():
        if count > 0:
            severity_data.append([severity, str(count)])

    if len(severity_data) == 1:
        severity_data.append(["No alerts", "0"])

    severity_table = Table(
        severity_data,
        colWidths=[95 * mm, 65 * mm],
        repeatRows=1
    )

    severity_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123B63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(severity_table)
    story.append(Spacer(1, 14))

    story.append(Paragraph("3. Security Findings", heading_style))

    if not alerts:
        story.append(
            Paragraph("No security alerts have been recorded.", styles["Normal"])
        )
    else:
        for index, alert in enumerate(alerts, start=1):
            story.append(
                Paragraph(
                    f"<b>Finding {index}: "
                    f"{escape(str(alert.get('title') or 'Security Finding'))}</b>",
                    styles["Normal"]
                )
            )

            details = [
                ["Field", "Details"],
                ["Alert ID", str(alert.get("id", "N/A"))],
                ["Severity", str(alert.get("severity", "N/A"))],
                ["Status", str(alert.get("status", "N/A"))],
                ["Detection Rule", str(alert.get("rule", "N/A"))],
                ["Destination IP", str(alert.get("destination_ip") or "N/A")],
                ["Destination Port", str(alert.get("destination_port") or "N/A")],
                ["Packet Count", str(alert.get("packet_count", 0))],
                ["Detected At", str(alert.get("created_at") or "N/A")]
            ]

            detail_table = Table(
                [
                    [
                        Paragraph(escape(str(row[0])), cell_style),
                        Paragraph(escape(str(row[1])), cell_style)
                    ]
                    for row in details
                ],
                colWidths=[42 * mm, 118 * mm]
            )

            detail_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6)
            ]))

            story.append(detail_table)
            story.append(Spacer(1, 6))

            description = escape(
                str(alert.get("description") or "No description provided.")
            )
            recommendation = escape(
                str(alert.get("recommendation") or "No recommendation provided.")
            )

            story.append(
                Paragraph(f"<b>Description:</b> {description}", cell_style)
            )
            story.append(
                Paragraph(
                    f"<b>Recommended Action:</b> {recommendation}",
                    cell_style
                )
            )
            story.append(Spacer(1, 14))

    story.append(Paragraph("4. Report Notes", heading_style))
    story.append(
        Paragraph(
            "This report is generated from alert records stored by NetGuard. "
            "Alerts are monitoring findings that should be reviewed by an "
            "administrator. A detected pattern is an indicator for "
            "investigation and does not, by itself, prove malicious activity.",
            styles["BodyText"]
        )
    )

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(18 * mm, 10 * mm, "NetGuard Security Report")
        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    pdf_data = output.getvalue()
    output.close()

    return pdf_data
