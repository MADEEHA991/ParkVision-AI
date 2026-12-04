import json
import urllib.request
import tempfile
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from app_paths import data_path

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
    Image,
    HRFlowable
)

from database.db_connection import get_connection


# Reports are saved in the writable application-data folder.
REPORTS_DIR = data_path("reports")


def safe_text(value):
    if value is None or str(value).strip() == "":
        return "Not available"
    return escape(str(value))


def generate_evidence_report(evidence_id, output_dir=None):

    connection = get_connection()
    image_temp_path = None

    try:
        # Retrieve evidence and associated damage report.
        evidence = connection.execute(
            """
            SELECT
                e.id AS evidence_id,
                e.report_id,
                e.evidence_type,
                e.local_file_path,
                e.cloudinary_public_id,
                e.cloudinary_url,
                e.uploaded_at,
                e.remarks,
                r.report_uid,
                r.reported_at,
                r.damage_type,
                r.total_detections,
                r.confidence,
                r.report_status,
                r.sync_status
            FROM repair_evidence e
            JOIN road_damage_reports r
                ON e.report_id = r.id
            WHERE e.id = ?
            """,
            (evidence_id,)
        ).fetchone()

        if evidence is None:
            raise ValueError(
                f"Evidence ID {evidence_id} was not found."
            )

        # Retrieve associated repair information.
        repair = connection.execute(
            """
            SELECT
                assigned_team,
                assigned_at,
                expected_completion,
                completed_at,
                repair_status,
                remarks
            FROM repair_assignments
            WHERE report_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (evidence["report_id"],)
        ).fetchone()

    finally:
        connection.close()

    # Prepare output directory.
    output_dir = (
        Path(output_dir)
        if output_dir
        else REPORTS_DIR
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    pdf_path = output_dir / (
        f"ParkVision-AI_Evidence_Report_{evidence_id}.pdf"
    )

    # Locate original image.
    image_path = None

    local_path = evidence["local_file_path"]

    if local_path:
        candidate = Path(local_path)

        if candidate.exists():
            image_path = candidate

    # Download Cloudinary image if local image is unavailable.
    if image_path is None and evidence["cloudinary_url"]:
        try:
            temp_file = tempfile.NamedTemporaryFile(
                suffix=".jpg",
                delete=False
            )

            image_temp_path = Path(temp_file.name)
            temp_file.close()

            request = urllib.request.Request(
                evidence["cloudinary_url"],
                headers={"User-Agent": "ParkVision-AI"}
            )

            with urllib.request.urlopen(
                request,
                timeout=30
            ) as response:
                image_temp_path.write_bytes(
                    response.read()
                )

            image_path = image_temp_path

        except Exception:
            image_path = None

    # PDF document configuration.
    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"ParkVision-AI Evidence Report {evidence_id}",
        author="ParkVision-AI"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=21,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#555555"),
        alignment=TA_CENTER
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=7
    )

    normal_style = ParagraphStyle(
        "ReportText",
        parent=styles["Normal"],
        fontSize=9,
        leading=14
    )

    story = []

    # Report heading.
    story.append(
        Paragraph("PARKVISION-AI", title_style)
    )

    story.append(
        Paragraph(
            "SMART CITY ROAD DAMAGE MANAGEMENT",
            subtitle_style
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        HRFlowable(
            width="100%",
            color=colors.HexColor("#17365D"),
            thickness=1
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "ROAD DAMAGE EVIDENCE REPORT",
            section_style
        )
    )

    generated_at = datetime.now().astimezone().strftime(
        "%d %B %Y, %I:%M:%S %p %Z"
    )

    # Evidence and report information.
    details = [
        ["Field", "Details"],
        ["Evidence ID", str(evidence["evidence_id"])],
        ["Associated Report ID", str(evidence["report_id"])],
        ["Report Reference", safe_text(evidence["report_uid"])],
        ["Evidence Type", safe_text(evidence["evidence_type"])],
        ["Damage Type", safe_text(evidence["damage_type"])],
        ["Total Detections", str(evidence["total_detections"])],
        [
            "Average Confidence",
            (
                f"{evidence['confidence'] * 100:.2f}%"
                if evidence["confidence"] is not None
                else "Not available"
            )
        ],
        ["Report Status", safe_text(evidence["report_status"])],
        ["Cloud Sync Status", safe_text(evidence["sync_status"])],
        ["Reported At", safe_text(evidence["reported_at"])],
        ["Evidence Uploaded At", safe_text(evidence["uploaded_at"])],
        ["PDF Generated At", generated_at]
    ]

    table = Table(
        [
            [
                Paragraph(
                    f"<b>{safe_text(row[0])}</b>",
                    normal_style
                ),
                Paragraph(
                    safe_text(row[1]),
                    normal_style
                )
            ]
            for row in details
        ],
        colWidths=[53 * mm, 112 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1),
             0.4, colors.HexColor("#CCCCCC")),
            ("BACKGROUND", (0, 1), (0, -1),
             colors.HexColor("#EAF0F7")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(table)

    # Original evidence photograph.
    story.append(
        Paragraph(
            "ORIGINAL EVIDENCE PHOTOGRAPH",
            section_style
        )
    )

    if image_path:
        try:
            photo = Image(
                str(image_path),
                width=155 * mm,
                height=105 * mm,
                kind="proportional"
            )

            story.append(photo)

        except Exception:
            story.append(
                Paragraph(
                    "The evidence image could not be displayed.",
                    normal_style
                )
            )

    else:
        story.append(
            Paragraph(
                "Original photograph unavailable locally and "
                "could not be retrieved from cloud storage.",
                normal_style
            )
        )

    # Evidence remarks.
    story.append(
        Paragraph(
            "EVIDENCE REMARKS",
            section_style
        )
    )

    remarks = safe_text(evidence["remarks"])

    story.append(
        Paragraph(remarks, normal_style)
    )

    # Repair tracking information.
    story.append(
        Paragraph(
            "REPAIR TRACKING DETAILS",
            section_style
        )
    )

    if repair:

        repair_details = [
            ["Field", "Details"],
            ["Assigned Team", safe_text(repair["assigned_team"])],
            ["Assigned At", safe_text(repair["assigned_at"])],
            [
                "Expected Completion",
                safe_text(repair["expected_completion"])
            ],
            ["Completed At", safe_text(repair["completed_at"])],
            ["Repair Status", safe_text(repair["repair_status"])],
            ["Repair Remarks", safe_text(repair["remarks"])]
        ]

    else:

        repair_details = [
            ["Repair Information", "Details"],
            ["Status", "No repair assignment found"]
        ]

    repair_table = Table(
        [
            [
                Paragraph(
                    f"<b>{row[0]}</b>",
                    normal_style
                ),
                Paragraph(
                    row[1],
                    normal_style
                )
            ]
            for row in repair_details
        ],
        colWidths=[53 * mm, 112 * mm]
    )

    repair_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 1), (0, -1),
             colors.HexColor("#EAF0F7")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(repair_table)

    # Cloudinary reference.
    story.append(
        Paragraph(
            "CLOUD STORAGE REFERENCE",
            section_style
        )
    )

    cloud_url = evidence["cloudinary_url"]

    if cloud_url:

        safe_url = escape(
            cloud_url,
            {'"': "&quot;"}
        )

        story.append(
            Paragraph(
                f'<link href="{safe_url}" color="blue">'
                "Open original cloud evidence image</link>",
                normal_style
            )
        )

    else:

        story.append(
            Paragraph(
                "No cloud image URL available.",
                normal_style
            )
        )

    story.append(Spacer(1, 18))

    story.append(
        HRFlowable(
            width="100%",
            color=colors.HexColor("#CCCCCC"),
            thickness=0.6
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Generated by ParkVision-AI Smart City Management System. "
            "This document contains evidence retrieved from the "
            "application database.",
            subtitle_style
        )
    )

    # Generate PDF.
    document.build(story)

    # Remove temporary downloaded image.
    if image_temp_path and image_temp_path.exists():
        image_temp_path.unlink()

    return pdf_path


if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser(
        description="Generate ParkVision-AI evidence PDF reports."
    )

    parser.add_argument(
        "--evidence-id",
        type=int,
        required=True
    )

    args = parser.parse_args()

    try:

        result = generate_evidence_report(
            args.evidence_id
        )

        print("\nPDF REPORT GENERATED SUCCESSFULLY")
        print(f"Evidence ID: {args.evidence_id}")
        print(f"Report location: {result}")

    except Exception as error:

        print(f"\nReport generation failed: {error}")