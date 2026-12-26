# enterprise-rag

Enterprise Document Intelligence platform. The long-term goal is a Retrieval-Augmented Generation (RAG) system: upload company documents, clean and store them, then answer questions from that content.

**Stage 1 is complete.** It covers PDF ingestion: upload a PDF, extract text page by page, clean the text, extract metadata, and return JSON.

A detailed write-up with code snippets is in [`docs/Enterprise-RAG-Stage-1-Report.pdf`](docs/Enterprise-RAG-Stage-1-Report.pdf).

## Stage 1 — Completed tasks

1. FastAPI application setup.
2. PDF upload API (`/documents/upload`).
3. Basic PDF extension validation.
4. PDF text extraction using PyPDF.
5. Page-wise text extraction.
6. Text normalization.
7. Repeated header and footer removal.
8. Paragraph reconstruction.
9. Metadata extraction (document ID, version, effective date).
10. Tested the PDF ingestion pipeline using a sample HR policy PDF.

## What Stage 1 does

`POST /documents/upload` runs this pipeline:

1. Check that the filename ends with `.pdf`.
2. Open the uploaded file with PyPDF.
3. Extract text from each page and keep the raw text.
4. Normalize Unicode, spaces, and blank lines.
5. Remove repeated headers and footers.
6. Reconstruct paragraphs from wrapped PDF lines.
7. Extract `document_id`, `version`, and `effective_date`.
8. Return filename, metadata, page count, character count, and per-page text.

Stage 1 does not chunk, embed, store, or answer questions yet.

## Project structure

```text
enterprise-rag/
  app/
    main.py                         FastAPI routes and upload pipeline
    ingestion/
      cleaner.py                    Normalize, drop headers/footers, rebuild paragraphs
      metadata_extractor.py         Find document ID, version, effective date
  data/documents/                   Reserved for stored files
  tests/                            Reserved for automated tests
  docs/
    Enterprise-RAG-Stage-1-Report.pdf
  requirements.txt
  README.md
```

Empty folders such as `app/chunking`, `app/embeddings`, and `app/retrieval` are placeholders for later RAG stages.

| File | Role |
|---|---|
| `app/main.py` | Creates the FastAPI app and runs the upload pipeline |
| `app/ingestion/cleaner.py` | Cleans extracted PDF text |
| `app/ingestion/metadata_extractor.py` | Pulls Document ID, Version, and Effective date |
| `requirements.txt` | Direct Python dependencies |

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Confirms the API is running |
| `GET` | `/health` | Returns `{"status": "healthy"}` |
| `POST` | `/documents/upload` | Uploads a PDF and returns cleaned extraction results |

### Upload rules

- Filename must end with `.pdf` (case-insensitive). Otherwise the API returns `400`.
- If the PDF has no extractable text, the API returns `422`.
- If the PDF cannot be read, the API returns `400`.

### Successful response


```json
{
  "filename": "sample_employee_hr_policy.pdf",
  "metadata": {
    "document_id": "HR-POL-001",
    "version": "2.1",
    "effective_date": "1 January 2026"
  },
  "total_pages": 3,
  "extracted_characters": 6376,
  "pages": [
    {
      "page_number": 1,
      "raw_text": "...",
      "cleaned_text": "..."
    }
  ]
}
```

## Cleaning steps

**Normalization** (`normalize_page_text`) standardizes Unicode, line endings, extra spaces, and blank lines.

**Header and footer removal** (`remove_repeated_headers_footers`) looks at the first 3 and last 3 lines of each page. A line is removed only if it repeats on enough pages. Page numbers such as `Page 1` and `Page 2` are treated as the same pattern.

**Paragraph reconstruction** (`reconstruct_paragraphs`) joins wrapped PDF lines into paragraphs and keeps numbered headings such as `1.1 Standard schedule` on their own lines.

**Metadata extraction** (`extract_metadata`) searches the cleaned full text for:

- `Document ID:`
- `Version:`
- `Effective date:`

## Sample test

The pipeline was tested with `sample_employee_hr_policy.pdf`, a 3-page fictional HR handbook.

| Check | Result |
|---|---|
| Upload sample PDF | `200` |
| Pages | `3` |
| Cleaned characters | `6376` |
| Document ID | `HR-POL-001` |
| Version | `2.1` |
| Effective date | `1 January 2026` |
| Repeated header removed | Yes |
| Upload of a `.txt` file | `400` |

## Setup and run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) and call `POST /documents/upload`.

Current API needs FastAPI, Uvicorn, `python-multipart`, and PyPDF. Other packages in `requirements.txt` are installed for later RAG work.

## Current limits

- Validation checks the filename extension only.
- There is no file-size limit yet.
- Uploaded files are processed in memory and are not saved to `data/documents`.
- Only PDF is supported.
- Unnumbered titles can be merged into nearby paragraph text.
- Metadata extraction depends on the labels `Document ID`, `Version`, and `Effective date`.
- `tests/` is still empty.

## Next stages

The next useful step is to split cleaned text into chunks and prepare those chunks for embeddings, storage, and retrieval.
