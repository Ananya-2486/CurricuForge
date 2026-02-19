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
    subtitle_style = ParagraphStyle(
        "SubtitleStyle",
        parent=styles["Normal"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#6366F1"),
        alignment=1,  # Center
    )
    centered_style = ParagraphStyle(
        "CenteredStyle",
        parent=styles["Normal"],
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#475569"),
        alignment=1,  # Center
    )

    # TITLE PAGE
    story = [
        Spacer(1, 60),
        Paragraph("CurricuForge", title_style),
        Spacer(1, 6),
        Paragraph("AI-Assisted Curriculum Design Platform", subtitle_style),
        Spacer(1, 40),
        Paragraph(
            f"<b>Program:</b> {metadata.get('level', 'N/A')} in {metadata.get('skill', 'N/A')}",
            centered_style
        ),
        Spacer(1, 10),
        Paragraph(
            f"<b>Industry Focus:</b> {metadata.get('industry', 'General')}",
            centered_style
        ),
        Spacer(1, 10),
        Paragraph(
            f"<b>Duration:</b> {metadata.get('semesters', 'N/A')} Semesters · {metadata.get('weekly_hours', 'N/A')} Hours/Week",
            centered_style
        ),
        Spacer(1, 60),
        Paragraph(
            f"<i>Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</i>",
            ParagraphStyle(
                "FooterStyle",
                parent=styles["Normal"],
                fontSize=9,
                textColor=colors.HexColor("#94A3B8"),
                alignment=1,
            )
        ),
        Spacer(1, 100),
    ]

    # METADATA TABLE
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

    # CURRICULUM DETAILS
    story.extend([
        Paragraph("Program Structure", h2_style),
        Spacer(1, 8),
        metadata_table,
        Spacer(1, 20),
    ])

    semesters = structured.get("semesters", []) if isinstance(structured, dict) else []
    for semester in semesters:
        sem_num = semester.get("semester", "")
        story.append(Paragraph(f"Semester {sem_num}", h2_style))

        data = [
            ["Course", semester.get("course_name", "")],
            ["Credits", str(semester.get("credits", 4))],
            ["Weekly Hours", str(semester.get("weekly_hours", ""))],
            ["Assessment Method", semester.get("assessment_method", "")],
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
            ["Key Skills Gained", _safe_join(capstone.get("key_skills_gained", []))],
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

    industry_summary = structured.get("industry_readiness_summary", "") if isinstance(structured, dict) else ""
    if industry_summary:
        story.extend(
            [
                Spacer(1, 12),
                Paragraph("Industry Readiness Summary", h2_style),
                Paragraph(industry_summary, body_style),
            ]
        )

    doc.build(story)
    return filename
