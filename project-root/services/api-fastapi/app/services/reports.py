"""Informe de una vacante en Excel o PDF."""

import io
import re
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.vacancy import Vacancy
from app.schemas.vacancy import PersonOut

INK, BLUE, LINE = "11162B", "2340FF", "D3DBEE"


def _stage(person: PersonOut) -> str:
    return (person.stage or "").capitalize()


def build_excel(vacancy: Vacancy, people: list[PersonOut], blind: bool) -> bytes:
    contact = [] if blind else [("Teléfono", 20, lambda p: p.phone), ("Correo", 32, lambda p: p.email), ("Enlaces", 44, lambda p: p.links)]
    columns = [
        ("Nombre", 30, lambda p: p.name),
        ("Etapa", 14, _stage),
        ("Encaje", 10, lambda p: p.fit),
        ("Puntaje IA", 12, lambda p: p.score),
        ("Experiencia", 14, lambda p: p.experience),
        ("Proyectos propios", 18, lambda p: "Sí" if p.has_projects else ""),
        *contact,
        ("Cumple", 40, lambda p: ", ".join(p.matched)),
        ("Le falta", 40, lambda p: ", ".join(p.missing)),
        ("Todas sus habilidades", 60, lambda p: p.skills),
    ]
    book = Workbook()
    sheet = book.active
    sheet.title = "Candidatos"
    for i, (title, width, _) in enumerate(columns, 1):
        cell = sheet.cell(1, i, title)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=INK)
        sheet.column_dimensions[get_column_letter(i)].width = width
    for row, person in enumerate(people, 2):
        for i, (_, _, value) in enumerate(columns, 1):
            cell = sheet.cell(row, i)
            content = value(person)
            cell.value = content
            if isinstance(content, str):
                cell.data_type = "s"  # un texto que empieza por "=" no debe ejecutarse como formula
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = sheet.dimensions

    details = book.create_sheet("Vacante")
    details.column_dimensions["A"].width = 110
    for row, content in enumerate((vacancy.title, vacancy.description), 1):
        cell = details.cell(row, 1, content)
        cell.data_type = "s"
        cell.alignment = Alignment(vertical="top", wrap_text=True)
    details["A1"].font = Font(bold=True, size=14)

    output = io.BytesIO()
    book.save(output)
    return output.getvalue()


def _safe(text) -> str:
    # Las fuentes estandar de PDF solo cubren cp1252
    return escape(str(text).encode("cp1252", "ignore").decode("cp1252"))


def _markdown(text: str, body: ParagraphStyle, heading: ParagraphStyle) -> list[Paragraph]:
    parts = []
    for line in filter(None, map(str.strip, text.splitlines())):
        is_heading = line.startswith("#")
        line = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", _safe(line.lstrip("# ")))
        line = re.sub(r"^[*-]\s+", "\u2022 ", line)
        parts.append(Paragraph(line, heading if is_heading else body))
    return parts


def build_pdf(vacancy: Vacancy, people: list[PersonOut], blind: bool) -> bytes:
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=f"#{INK}")
    small = ParagraphStyle("small", parent=body, textColor="#505873")
    title = ParagraphStyle("title", parent=body, fontName="Helvetica-Bold", fontSize=22, leading=26)
    name = ParagraphStyle("name", parent=body, fontName="Helvetica-Bold", fontSize=13, leading=17)
    heading = ParagraphStyle("heading", parent=body, fontName="Helvetica-Bold", spaceBefore=5)
    head = ParagraphStyle("head", parent=body, fontName="Helvetica-Bold", textColor=colors.white)

    count = f"{len(people)} {'persona' if len(people) == 1 else 'personas'}"
    story = [
        Paragraph(_safe(vacancy.title), title),
        Paragraph(count + (". Informe a ciegas: sin nombres ni contacto" if blind else ""), small),
        Spacer(1, 6 * mm),
    ]

    rows = [[Paragraph(t, head) for t in ("Nombre", "Etapa", "Encaje", "Puntaje IA", "Experiencia")]]
    for p in people:
        score = "Sin evaluar" if p.score is None else p.score
        rows.append([Paragraph(_safe(v), body) for v in (p.name, _stage(p), p.fit, score, p.experience or "Sin dato")])
    table = Table(rows, colWidths=[62 * mm, 28 * mm, 22 * mm, 28 * mm, 34 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), f"#{INK}"),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, f"#{LINE}"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [table, Spacer(1, 8 * mm)]

    for p in people:
        block = [Paragraph(_safe(p.name), name)]
        contact = "  |  ".join(filter(None, (p.phone, p.email)))
        if contact:
            block.append(Paragraph(_safe(contact), small))
        if p.links:
            urls = [escape(link, {'"': "&quot;"}) for link in p.links.split()]
            block.append(Paragraph("<br/>".join(f'<link href="{u}" color="#{BLUE}">{u}</link>' for u in urls), small))
        if p.has_projects:
            block.append(Paragraph("Presenta proyectos propios", small))
        if p.matched:
            block.append(Paragraph(f"<b>Cumple:</b> {_safe(', '.join(p.matched))}", body))
        if p.missing:
            block.append(Paragraph(f"<b>Le falta:</b> {_safe(', '.join(p.missing))}", body))
        story.append(KeepTogether(block))
        if p.evaluation:
            story += _markdown(p.evaluation, body, heading)
        story.append(Spacer(1, 7 * mm))

    output = io.BytesIO()
    SimpleDocTemplate(
        output, pagesize=A4, title=vacancy.title,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
    ).build(story)
    return output.getvalue()
