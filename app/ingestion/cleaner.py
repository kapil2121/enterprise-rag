import re
import unicodedata
from collections import Counter

def normalize_page_text(text: str) -> str:
    """
    Normalize extracted PDF text while preserving
    paragraphs, headings, and meaningful line breaks.
    """

    if not text:
        return ""

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around line breaks
    text = re.sub(r" *\n *", "\n", text)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_metadata_line(line: str) -> list[str]:
    pattern = (
        r"\s+(?=(?:Document ID|Version|Effective date):)"
    )

    return [
        part.strip()
        for part in re.split(pattern, line.strip(), flags=re.IGNORECASE)
    ]


def remove_repeated_page_headers(pages: list[dict]) -> list[dict]:
    """
    Remove the known repeated running header from each page.
    Preserve page-level metadata and original text.
    """

    cleaned_pages = []

    for page in pages:
        lines = page["cleaned_text"].splitlines()

        filtered_lines = [
            line for line in lines
            if not re.match(
                r"^Sample Employee HR Policy \| For RAG testing Page \d+$",
                line.strip()
            )
        ]

        cleaned_pages.append({
            **page,
            "cleaned_text": "\n".join(filtered_lines).strip()
        })

    return cleaned_pages




def reconstruct_paragraphs(text: str) -> str:
    if not text:
        return ""

    lines = text.splitlines()
    reconstructed = []
    current_paragraph = []
    non_empty_count = 0

    heading_pattern = re.compile(
        r"^\s*\d+(?:\.\d+)*\.?\s+[A-Z]"
    )

    bullet_pattern = re.compile(
        r"^\s*[-*•▪]\s+"
    )

    def flush_paragraph():
        if current_paragraph:
            reconstructed.append(
                " ".join(current_paragraph).strip()
            )
            current_paragraph.clear()

    for line in lines:
        line = line.strip()

        if not line:
            flush_paragraph()
            continue
            
        if line.startswith("End of sample handbook"):
            flush_paragraph()
            reconstructed.append(line)
            continue
        
        non_empty_count += 1

        if non_empty_count <= 2:
            flush_paragraph()
            reconstructed.append(line)
            continue

        if re.match(
            r"^(Document ID|Version|Effective date):",
            line,
            re.IGNORECASE
        ):
            flush_paragraph()

            metadata_fields = split_metadata_line(line)
            reconstructed.extend(metadata_fields)

            continue

        if heading_pattern.match(line):
            flush_paragraph()
            reconstructed.append(line)
            continue

        if bullet_pattern.match(line):
            flush_paragraph()
            reconstructed.append(line)
            continue

        current_paragraph.append(line)

    flush_paragraph()

    return "\n\n".join(reconstructed)



def remove_repeated_headers_footers(
    pages: list[dict],
    top_lines: int = 3,
    bottom_lines: int = 3,
    min_repetition_ratio: float = 0.6
) -> list[dict]:

    if not pages:
        return pages

    total_pages = len(pages)
    min_repetitions = max(
        2,
        __import__("math").ceil(total_pages * min_repetition_ratio)
    )

    def normalize_candidate(line: str) -> str:
        line = line.strip()

        # Normalize page numbers, e.g. Page 1, Page 2 -> Page <number>
        line = re.sub(
            r"\b(page\s*)\d+\b",
            r"\1<number>",
            line,
            flags=re.IGNORECASE
        )

        return line

    header_counts = Counter()
    footer_counts = Counter()

    for page in pages:
        lines = page["cleaned_text"].splitlines()

        header_counts.update({
            normalize_candidate(line)
            for line in lines[:top_lines]
            if line.strip()
        })

        footer_counts.update({
            normalize_candidate(line)
            for line in lines[-bottom_lines:]
            if line.strip()
        })

    repeated_headers = {
        pattern for pattern, count in header_counts.items()
        if count >= min_repetitions
    }

    repeated_footers = {
        pattern for pattern, count in footer_counts.items()
        if count >= min_repetitions
    }

    cleaned_pages = []

    for page in pages:
        lines = page["cleaned_text"].splitlines()
        cleaned_lines = []

        for index, line in enumerate(lines):
            pattern = normalize_candidate(line)

            is_header = (
                index < top_lines
                and pattern in repeated_headers
            )

            is_footer = (
                index >= max(0, len(lines) - bottom_lines)
                and pattern in repeated_footers
            )

            if not is_header and not is_footer:
                cleaned_lines.append(line)

        cleaned_pages.append({
            **page,
            "cleaned_text": "\n".join(cleaned_lines).strip()
        })

    return cleaned_pages