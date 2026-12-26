from docx import Document
from typing import BinaryIO


def extract_docx_paragraphs(file: BinaryIO) -> list[dict]:
    document = Document(file)

    extracted_paragraphs = []

    for paragraph in document.paragraphs:

        text = paragraph.text.strip()

        if not text:
            continue

        extracted_paragraphs.append({
            "text": text,
            "style": paragraph.style.name
        })

    return extracted_paragraphs


def extract_docx_tables(file: BinaryIO) -> list[dict]:
    document = Document(file)

    extracted_tables = []

    for table_index, table in enumerate(document.tables, start=1):

        rows = []

        for row in table.rows:
            row_data = [
                cell.text.strip()
                for cell in row.cells
            ]

            rows.append(row_data)

        extracted_tables.append({
            "table_number": table_index,
            "rows": rows
        })

    return extracted_tables


def convert_docx_table_to_text(rows: list[list]) -> list[dict]:
    if not rows or len(rows) < 2:
        return []
    
    headers = rows[0]
    converted_rows = []

    for row in rows[1:]:
        row_text = []

        for index, header in enumerate(headers):
            value = row[index] if index < len(row) else None

            if value is None or not str(value).strip():
                value = "Not specified"

            row_text.append(
                f"{header}: {str(value).strip()}"
            )

        converted_rows.append({
            "content": ". ".join(row_text) + ".",
            "source_type": "table"
        })

    return converted_rows