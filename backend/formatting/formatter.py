from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")

    instrText = OxmlElement("w:instrText")
    instrText.text = "PAGE"

    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def create_docx_from_text(text: str, output_path, title_data: dict):
    doc = Document()

    # -----------------------
    # Page setup
    # -----------------------
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    # -----------------------
    # TITLE PAGE
    # -----------------------
    title = doc.add_paragraph("LAB EXPERIMENT REPORT")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.runs[0]
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)

    doc.add_paragraph("\n")

    # Title page table
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    def add_row(label, value):
        row = table.add_row().cells
        row[0].text = label
        row[1].text = value if value else ""

        for cell in row:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(12)

    add_row("Department", title_data.get("Department"))
    add_row("Semester", title_data.get("Semester"))
    add_row("Subject", title_data.get("Subject"))
    add_row("Student Name", title_data.get("Student Name"))
    add_row("Roll Number", title_data.get("Roll Number"))
    add_row("Experiment Title", title_data.get("Experiment Title"))

    # Page break after title page
    doc.add_page_break()

    # -----------------------
    # MAIN CONTENT
    # -----------------------
    content_title = doc.add_paragraph("Experiment Content")
    content_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = content_title.runs[0]
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)

    doc.add_paragraph("\n")

    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]

    for para in paragraphs:
        p = doc.add_paragraph(para)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.line_spacing = 1.5

        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(12)

    doc.save(output_path)