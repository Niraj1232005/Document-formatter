import re
from docx import Document

def replace_placeholders(template_path, output_path, data):
    doc = Document(template_path)

    # Replace in normal paragraphs
    for paragraph in doc.paragraphs:
        for key, value in data.items():
            if f"{{{{{key}}}}}" in paragraph.text:
                paragraph.text = paragraph.text.replace(
                    f"{{{{{key}}}}}", str(value)
                )

    # Replace inside tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for key, value in data.items():
                    if f"{{{{{key}}}}}" in cell.text:
                        cell.text = cell.text.replace(
                            f"{{{{{key}}}}}", str(value)
                        )

    doc.save(output_path)



def extract_placeholders(template_path):
    doc = Document(template_path)
    placeholders = set()

    pattern = r"\{\{(.*?)\}\}"

    # Check paragraphs
    for paragraph in doc.paragraphs:
        matches = re.findall(pattern, paragraph.text)
        for match in matches:
            placeholders.add(match.strip())

    # Check tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                matches = re.findall(pattern, cell.text)
                for match in matches:
                    placeholders.add(match.strip())

    return list(placeholders)