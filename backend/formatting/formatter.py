from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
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

    # ================= HEADER & FOOTER =================
    section = doc.sections[0]

    # Header
    header = section.header
    header_para = header.paragraphs[0]
    header_para.text = title_data.get("Experiment Title", "")
    header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_para.runs[0].font.name = "Times New Roman"
    header_para.runs[0].font.size = Pt(10)

    # Footer with page number
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_para)

    # ================= TITLE PAGE =================
    table = doc.add_table(rows=0, cols=2)
    table.autofit = True

    for label, value in title_data.items():
        row = table.add_row().cells
        row[0].text = label
        row[1].text = value if value else ""

        for cell in row:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(12)

    doc.add_page_break()

    # ================= MAIN CONTENT =================
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    paragraphs = text.split("\n\n")

    for para in paragraphs:
        p = doc.add_paragraph()
        run = p.add_run(para.strip())

        run.font.name = "Times New Roman"
        run.font.size = Pt(12)

        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(12)

    doc.save(output_path)
