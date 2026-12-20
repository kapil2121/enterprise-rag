from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUTPUT = Path("data/documents/sample_hr_policy_with_table.pdf")
styles = getSampleStyleSheet()
body = styles["BodyText"]
h1 = styles["Heading2"]
h2 = styles["Heading3"]


def running_header(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        20 * mm, 287 * mm,
        f"Sample Employee HR Policy | For RAG testing Page {doc.page}",
    )


story = [
    Paragraph("EMPLOYEE HANDBOOK", styles["Title"]),
    Paragraph("Human Resources Policies & Procedures", body),
    Paragraph("Document ID: HR-POL-002    Version: 1.0    Effective date: 1 March 2026", body),
    Spacer(1, 6),
    Paragraph("1. Working Hours and Attendance", h1),
    Paragraph("1.1 Standard schedule", h2),
    Paragraph(
        "The standard working week is Monday through Friday. Normal office hours are "
        "9:30 a.m. to 6:30 p.m., including a one-hour lunch break.", body),
    Paragraph("2. Leave Policy", h1),
    Paragraph("2.1 Annual paid leave", h2),
    Paragraph(
        "Full-time employees receive 18 days of annual paid leave per calendar year. "
        "The full leave entitlement is summarised in section 3.", body),
    PageBreak(),
    Paragraph("3. Leave Entitlement Summary", h1),
    Paragraph(
        "The table below lists each leave type, the yearly entitlement, carry-forward "
        "rules, and who approves the request.", body),
    Spacer(1, 6),
]

rows = [
    ["Leave type", "Days per year", "Carry forward", "Approved by"],
    ["Annual leave", "18", "Up to 5 days", "Manager"],
    ["Sick leave", "10", "Not allowed", "Manager"],
    ["Maternity leave", "182", "Not applicable", "HR"],
    ["Paternity leave", "10", "Not allowed", "HR"],
    ["Bereavement leave", "5", "Not allowed", "Manager"],
]
table = Table(rows, colWidths=[45 * mm, 32 * mm, 40 * mm, 35 * mm])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
]))

story += [
    table,
    Spacer(1, 10),
    Paragraph("4. Questions and Policy Administration", h1),
    Paragraph(
        "Employees may contact the Human Resources team through the internal HR portal "
        "for clarification.", body),
    Paragraph("End of sample handbook — HR-POL-002, Version 1.0", body),
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
SimpleDocTemplate(str(OUTPUT), pagesize=A4, topMargin=25 * mm).build(
    story, onFirstPage=running_header, onLaterPages=running_header,
)
print(f"Wrote {OUTPUT}")
