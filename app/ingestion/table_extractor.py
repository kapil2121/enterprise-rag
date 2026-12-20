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



def convert_table_to_text(rows: list[list]) -> list[str]:
    if not rows or len(rows) < 2:
        return []

    headers = rows[0]
    converted_rows = []

    for row in rows[1:]:
        row_text = []

        for header, value in zip(headers, row):
            if value:
                row_text.append(f"{header}: {value}")

        converted_rows.append(". ".join(row_text) + ".")

    return converted_rows