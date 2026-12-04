from pathlib import Path
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image


root = Path(__file__).resolve().parents[1]
source = root / "docs" / "informe.md"
output = root / "docs" / "informe-ap7.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleCenter",
    parent=styles["Title"],
    alignment=TA_CENTER,
    spaceAfter=20,
))
styles.add(ParagraphStyle(
    name="CoverHeading",
    parent=styles["BodyText"],
    alignment=TA_CENTER,
    fontName="Helvetica-Bold",
    fontSize=11,
    leading=15,
))
styles.add(ParagraphStyle(
    name="CoverTitle",
    parent=styles["Title"],
    alignment=TA_CENTER,
    fontName="Helvetica-Bold",
    fontSize=15,
    leading=20,
))
styles.add(ParagraphStyle(
    name="CoverDetails",
    parent=styles["BodyText"],
    alignment=TA_CENTER,
    fontSize=11,
    leading=15,
))

lines = source.read_text(encoding="utf-8").splitlines()
cover_end = next(index for index, line in enumerate(lines) if line.startswith("## "))
cover_lines = lines[:cover_end]
title = next(line[2:].strip() for line in cover_lines if line.startswith("# "))
cover_fields = {}
for line in cover_lines:
    if ": " in line:
        label, value = line.split(": ", 1)
        cover_fields[label.strip()] = value.strip()

story = [
    Spacer(1, 28),
    Paragraph(cover_fields["Instituto"], styles["CoverHeading"]),
    Spacer(1, 22),
    Paragraph(cover_fields["Carrera"], styles["CoverHeading"]),
    Spacer(1, 18),
    Paragraph(title, styles["CoverTitle"]),
    Spacer(1, 18),
    Paragraph("UNIDAD DIDÁCTICA", styles["CoverHeading"]),
    Paragraph(cover_fields["Unidad didáctica"], styles["CoverHeading"]),
    Spacer(1, 35),
    Paragraph("ESTUDIANTE", styles["CoverHeading"]),
    Paragraph(cover_fields["Estudiante"], styles["CoverDetails"]),
    Spacer(1, 28),
    Paragraph("DOCENTE", styles["CoverHeading"]),
    Paragraph(cover_fields["Docente"], styles["CoverDetails"]),
    Spacer(1, 24),
    Paragraph("REPOSITORIO", styles["CoverHeading"]),
    Paragraph(
        f'<link href="https://github.com/aynara-NolazcoYs/andes-eks-NolazcoYataco">{cover_fields["Repositorio"]}</link>',
        styles["CoverDetails"],
    ),
    Spacer(1, 24),
    Paragraph("LUGAR Y FECHA", styles["CoverHeading"]),
    Paragraph(cover_fields["Lugar y fecha"], styles["CoverDetails"]),
    PageBreak(),
]

for raw in lines[cover_end:]:
    line = raw.strip()
    if not line:
        continue
    image_match = re.fullmatch(r"!\[(.*)]\((.*)\)", line)
    if image_match:
        alt_text, image_path = image_match.groups()
        image = Image(str(source.parent / image_path))
        scale = min(A4[0] - 84, 300) / image.imageWidth
        image.drawWidth = image.imageWidth * scale
        image.drawHeight = image.imageHeight * scale
        story.append(image)
        story.append(Paragraph(alt_text, styles["BodyText"]))
    elif line.startswith("# "):
        story.append(Paragraph(line[2:], styles["TitleCenter"]))
    elif line.startswith("## "):
        if line != "## Resumen ejecutivo":
            story.append(PageBreak())
        story.append(Paragraph(line[3:], styles["Heading1"]))
    elif line.startswith("### "):
        story.append(Paragraph(line[4:], styles["Heading2"]))
    else:
        story.append(Paragraph(line.replace("&", "&amp;"), styles["BodyText"]))
    story.append(Spacer(1, 4))

doc = SimpleDocTemplate(
    str(output),
    pagesize=A4,
    rightMargin=42,
    leftMargin=42,
    topMargin=42,
    bottomMargin=42,
    title="Despliegue de Andes Market en Amazon EKS",
)
doc.build(story)
print(output)
