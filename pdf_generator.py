import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _safe_join(items):
    return "\n".join(str(item) for item in items if str(item).strip())


def generate_pdf(structured, metadata=None):
    metadata = metadata or {}
    filename = f"curriculum_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    output_dir = os.path.join("static", "generated")
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=0,
    )
    h2_style = ParagraphStyle(
        "H2Style",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        fontSize=10,
        leading=14,
    )

    metadata_table = Table(
        [
            ["Skill / Domain", metadata.get("skill", "")],
            ["Education Level", metadata.get("level", "")],
            ["Industry Focus", metadata.get("industry", "")],
            ["Total Semesters", str(metadata.get("semesters", ""))],
            ["Weekly Hours", str(metadata.get("weekly_hours", ""))],
        ],
        colWidths=[42 * mm, 126 * mm],
    )
    metadata_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DBEAFE")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story = [
        Paragraph("CurricuForge - AI Generated Curriculum", title_style),
        Spacer(1, 8),
        Paragraph(f"Generated on: {datetime.now().strftime('%d %b %Y %H:%M')}", body_style),
        Spacer(1, 10),
        metadata_table,
        Spacer(1, 16),
    ]

    semesters = structured.get("semesters", []) if isinstance(structured, dict) else []
    for semester in semesters:
        sem_num = semester.get("semester", "")
        story.append(Paragraph(f"Semester {sem_num}", h2_style))

        data = [
            ["Course", semester.get("course_name", "")],
            ["Credits", str(semester.get("credits", 4))],
            ["Weekly Hours", str(semester.get("weekly_hours", ""))],
            ["Topics", _safe_join(semester.get("topics", []))],
            ["Learning Outcomes", _safe_join(semester.get("learning_outcomes", []))],
        ]

        table = Table(data, colWidths=[42 * mm, 126 * mm], repeatRows=0)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E0E7FF")),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#111827")),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        story.extend([table, Spacer(1, 12)])

    capstone = structured.get("capstone", {}) if isinstance(structured, dict) else {}
    story.append(Paragraph("Capstone Project", h2_style))
    capstone_table = Table(
        [
            ["Title", capstone.get("title", "")],
            ["Description", capstone.get("description", "")],
            ["Deliverables", _safe_join(capstone.get("deliverables", []))],
        ],
        colWidths=[42 * mm, 126 * mm],
    )
    capstone_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DCFCE7")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(capstone_table)

    doc.build(story)
    return filename
