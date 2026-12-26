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