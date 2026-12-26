import pdfplumber
from typing import BinaryIO


def extract_tables_from_pdf(file: BinaryIO) -> list[dict]:
    extracted_tables = []

    with pdfplumber.open(file) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):

            tables = page.extract_tables()

            for table_index, table in enumerate(tables, start=1):

                if not table:
                    continue

                extracted_tables.append({
                    "page_number": page_number,
                    "table_number": table_index,
                    "rows": table
                })

    return extracted_tables



def convert_table_to_text(
    rows: list[list],
    page_number: int,
    document_id: str
) -> list[dict]:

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

        if len(row) > len(headers):
            for index, value in enumerate(row[len(headers):], start=1):
                if value and str(value).strip():
                    row_text.append(
                        f"Additional column {index}: {str(value).strip()}"
                    )

        if not row_text:
            continue

        converted_rows.append({
            "content": ". ".join(row_text) + ".",
            "page_number": page_number,
            "document_id": document_id,
            "source_type": "table"
        })

    return converted_rows