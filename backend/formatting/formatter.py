from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import re


def add_table_of_contents(doc: Document):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()

    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")

    instrText = OxmlElement("w:instrText")
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'

    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")

    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)


def is_heading(text: str):
    """
    Detect headings like:
    1. Abstract
    2 Introduction
    3.1 Background
    """
    return re.match(r"^\d+(\.\d+)*\s+.+", text)


def create_docx_from_text(text: str, output_path):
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
    # TABLE OF CONTENTS
    # -----------------------
    toc_title = doc.add_paragraph("Table of Contents")
    toc_title.style = "Heading 1"
    toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_table_of_contents(doc)

    doc.add_page_break()

    # -----------------------
    # MAIN CONTENT
    # -----------------------
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines:
        if is_heading(line):
            # Decide heading level
            level = line.count(".") + 1
            level = min(level, 3)

            p = doc.add_paragraph(line)
            p.style = f"Heading {level}"

            for r in p.runs:
                r.font.name = "Segoe UI"
                r.font.size = Pt(14)
                r.bold = True
        else:
            p = doc.add_paragraph(line)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.15

            for r in p.runs:
                r.font.name = "Segoe UI"
                r.font.size = Pt(11)

    doc.save(output_path)
    