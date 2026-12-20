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