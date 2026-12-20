
import re

def extract_metadata(text: str) -> dict:
    metadata = {
        "document_id": None,
        "version": None,
        "effective_date": None
    }

    patterns = {
        "document_id": r"Document ID:\s*([A-Za-z0-9-]+)",
        "version": r"Version:\s*([0-9.]+)",
        "effective_date": (
            r"Effective date:\s*"
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})"
        )
    }

    for field, pattern in patterns.items():
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            metadata[field] = match.group(1).strip()

    return metadata