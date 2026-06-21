"""Generate a PDF diagnosis report with ReportLab."""
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.config import settings
from app.models.diagnosis import Diagnosis
from app.models.user import User

GREEN = colors.HexColor("#16a34a")
DARK = colors.HexColor("#14532d")


def generate_report(diagnosis: Diagnosis, user: User) -> Path:
    """Render a PDF report for a diagnosis and return its file path."""
    out_path = settings.report_dir / f"rapport_diagnostic_{diagnosis.id}.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        title=f"Rapport diagnostic #{diagnosis.id}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleGreen", parent=styles["Title"], textColor=DARK, alignment=TA_CENTER
    )
    h2 = ParagraphStyle("H2Green", parent=styles["Heading2"], textColor=GREEN)
    normal = styles["Normal"]

    story: list = []
    story.append(Paragraph("PlantCare AI", title_style))
    story.append(Paragraph("Rapport de diagnostic des maladies des plantes", styles["Heading3"]))
    story.append(Spacer(1, 0.5 * cm))

    info = [
        ["Utilisateur", f"{user.first_name} {user.last_name}"],
        ["Email", user.email],
        ["Date du diagnostic", diagnosis.created_at.strftime("%d/%m/%Y %H:%M")],
        ["Source", "Image (CNN)" if diagnosis.source == "image" else "Symptômes (ML/NLP)"],
    ]
    info_table = Table(info, colWidths=[5 * cm, 11 * cm])
    info_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#dcfce7")),
                ("TEXTCOLOR", (0, 0), (0, -1), DARK),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbf7d0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(info_table)
    story.append(Spacer(1, 0.6 * cm))

    if diagnosis.image_path and Path(diagnosis.image_path).exists():
        story.append(Paragraph("Image analysée", h2))
        try:
            story.append(Image(diagnosis.image_path, width=7 * cm, height=7 * cm))
        except Exception:
            story.append(Paragraph("(image non disponible)", normal))
        story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("Résultat du diagnostic", h2))
    result_rows = [
        ["Maladie détectée", diagnosis.disease_name],
        ["Score de confiance", f"{diagnosis.confidence * 100:.1f} %"],
        ["Gravité", diagnosis.severity],
        ["État", "Plante saine" if diagnosis.is_healthy else "Maladie détectée"],
    ]
    result_table = Table(result_rows, colWidths=[5 * cm, 11 * cm])
    result_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f0fdf4")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbf7d0")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(result_table)
    story.append(Spacer(1, 0.5 * cm))

    if diagnosis.description:
        story.append(Paragraph("Description", h2))
        story.append(Paragraph(diagnosis.description, normal))
        story.append(Spacer(1, 0.4 * cm))

    if diagnosis.recommended_treatment:
        story.append(Paragraph("Traitements recommandés", h2))
        for line in diagnosis.recommended_treatment.split("\n"):
            if line.strip():
                story.append(Paragraph("• " + line.strip(), normal))
        story.append(Spacer(1, 0.4 * cm))

    story.append(Spacer(1, 1 * cm))
    story.append(
        Paragraph(
            "<i>Rapport généré localement par PlantCare AI — aucune donnée envoyée "
            "vers un service externe.</i>",
            ParagraphStyle("Footer", parent=normal, textColor=colors.grey, fontSize=8),
        )
    )

    doc.build(story)
    return out_path
