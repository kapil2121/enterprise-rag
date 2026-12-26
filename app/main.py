
from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader
from app.ingestion.cleaner import (
    normalize_page_text,
    remove_repeated_page_headers,
    remove_repeated_headers_footers,
    reconstruct_paragraphs
)
from app.ingestion.metadata_extractor import extract_metadata
from app.ingestion.table_extractor import (
    extract_tables_from_pdf,
    convert_table_to_text
)

app = FastAPI(
    title="Enterprise Document Intelligence",
    description="An AI-powered RAG platform",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Enterprise RAG API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    # 1. Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    try:
        # 2. Read PDF directly from the uploaded file
        pdf_reader = PdfReader(file.file)

        # 3. Extract text page by page
        extracted_pages = []

        for page_number, page in enumerate(pdf_reader.pages, start=1):
            raw_text = page.extract_text() or ""

            cleaned_text = normalize_page_text(raw_text)

            extracted_pages.append({
                "page_number": page_number,
                "raw_text": raw_text,
                "cleaned_text": cleaned_text
            })

        # 4. Remove repeated headers
        # extracted_pages = remove_repeated_page_headers(extracted_pages)

        # Remove generic repeated headers and footers
        extracted_pages = remove_repeated_headers_footers(extracted_pages)

        # 5. Reconstruct paragraphs
        for page in extracted_pages:
            page["cleaned_text"] = reconstruct_paragraphs(
                page["cleaned_text"]
            )

        # 6. Combine cleaned pages
        full_text = "\n".join(
            page["cleaned_text"] for page in extracted_pages
        )

        # Extract document metadata
        metadata = extract_metadata(full_text)

        if not full_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No extractable text found in PDF"
            )

        file.file.seek(0)

        tables = extract_tables_from_pdf(file.file)

        table_chunks = []

        for table in tables:
            table_chunks.extend(
                convert_table_to_text(
                    table["rows"],
                    page_number=table["page_number"],
                    document_id=metadata["document_id"]
                )
            )

        # 5. Return extraction result
        return {
            "filename": file.filename,
            "metadata": metadata,
            "total_pages": len(pdf_reader.pages),
            "extracted_characters": len(full_text),
            "pages": extracted_pages,
            "tables": tables,
            "table_chunks": table_chunks
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to process PDF: {str(exc)}"
        )

    finally:
        await file.close()
