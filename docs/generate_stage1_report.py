"""Generate the Stage 1 progress PDF for enterprise-rag."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    CondPageBreak,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Enterprise-RAG-Stage-1-Report.pdf"

NAVY = colors.HexColor("#1B365D")
TEAL = colors.HexColor("#0F6C6C")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
CODE_BG = colors.HexColor("#F4F6F8")
CODE_BORDER = colors.HexColor("#D6DCE3")
ROW_ALT = colors.HexColor("#F8FAFC")
LIGHT_TEAL = colors.HexColor("#E6F3F3")
WHITE = colors.white


def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "cover_kicker": ParagraphStyle(
            "cover_kicker",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=11,
            textColor=TEAL,
            alignment=TA_CENTER,
            tracking=1.2,
            spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Times-Bold",
            fontSize=26,
            leading=32,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=13,
            leading=18,
            textColor=SLATE,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Times-Bold",
            fontSize=16,
            leading=20,
            textColor=NAVY,
            spaceBefore=14,
            spaceAfter=8,
            borderPadding=0,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Times-Bold",
            fontSize=13,
            leading=17,
            textColor=TEAL,
            spaceBefore=11,
            spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=base["Heading3"],
            fontName="Times-Bold",
            fontSize=11.5,
            leading=15,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=15,
            textColor=SLATE,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=14.5,
            textColor=SLATE,
            leftIndent=8,
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=9,
            leading=12,
            textColor=MUTED,
            spaceBefore=2,
            spaceAfter=10,
        ),
        "code": ParagraphStyle(
            "code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=8,
            leading=10.5,
            textColor=colors.HexColor("#1E293B"),
            leftIndent=0,
        ),
        "toc": ParagraphStyle(
            "toc",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=11,
            leading=18,
            textColor=SLATE,
        ),
        "footer": ParagraphStyle(
            "footer",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=8.5,
            textColor=MUTED,
        ),
        "th": ParagraphStyle(
            "th",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=9,
            leading=12,
            textColor=WHITE,
        ),
        "td": ParagraphStyle(
            "td",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=9,
            leading=12,
            textColor=SLATE,
        ),
        "callout": ParagraphStyle(
            "callout",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10,
            leading=14,
            textColor=NAVY,
        ),
    }
    return styles


S = make_styles()


def P(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(item, S["bullet"]), leftIndent=12) for item in items],
        bulletType="bullet",
        start="•",
        leftIndent=16,
        spaceAfter=8,
    )


def wrap_code(text, width=92):
    wrapped = []
    for line in text.rstrip().splitlines():
        if len(line) <= width:
            wrapped.append(line)
            continue
        indent = len(line) - len(line.lstrip(" "))
        prefix = " " * indent
        remaining = line
        first = True
        while remaining:
            limit = width if first else width
            if len(remaining) <= limit:
                wrapped.append(remaining)
                break
            cut = remaining.rfind(" ", 0, limit)
            if cut <= indent:
                cut = limit
            wrapped.append(remaining[:cut].rstrip())
            remaining = prefix + remaining[cut:].lstrip()
            first = False
    return "\n".join(wrapped)


def code_block(text, caption=None):
    pre = Preformatted(wrap_code(text) + "\n", S["code"])
    table = Table([[pre]], colWidths=[170 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.4, CODE_BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    parts = [table]
    if caption:
        parts.append(Paragraph(caption, S["caption"]))
    else:
        parts.append(Spacer(1, 8))
    return KeepTogether(parts)


def info_table(rows, col_widths=None):
    header = [Paragraph(h, S["th"]) for h in rows[0]]
    data = [header]
    for row in rows[1:]:
        data.append([Paragraph(str(cell), S["td"]) for cell in row])
    table = Table(data, colWidths=col_widths or [45 * mm, 125 * mm], repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ROW_ALT]),
        ("GRID", (0, 0), (-1, -1), 0.3, CODE_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    table.setStyle(TableStyle(style_cmds))
    return table


def callout(text):
    inner = Paragraph(text, S["callout"])
    table = Table([[inner]], colWidths=[170 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_TEAL),
                ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return KeepTogether([table, Spacer(1, 10)])


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, height - 12 * mm, width, 12 * mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Times-Bold", 9)
        canvas.drawString(18 * mm, height - 7.5 * mm, "Enterprise RAG  ·  Stage 1 Progress Report")
        canvas.setFont("Times-Roman", 9)
        canvas.drawRightString(width - 18 * mm, height - 7.5 * mm, "PDF Ingestion")
        canvas.setFillColor(TEAL)
        canvas.rect(0, 0, width, 10 * mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Times-Roman", 8.5)
        canvas.drawString(18 * mm, 4 * mm, "What has been built so far")
        canvas.drawRightString(width - 18 * mm, 4 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, 8 * mm, height, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Times-Bold", 12)
    canvas.drawString(24 * mm, height - 32 * mm, "ENTERPRISE DOCUMENT INTELLIGENCE")
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(1.4)
    canvas.line(24 * mm, height - 36 * mm, 90 * mm, height - 36 * mm)
    canvas.setFont("Times-Bold", 28)
    canvas.drawString(24 * mm, height - 58 * mm, "Stage 1 Progress Report")
    canvas.setFont("Times-Roman", 14)
    canvas.drawString(24 * mm, height - 70 * mm, "PDF ingestion pipeline: from upload to cleaned text")
    canvas.setFont("Times-Roman", 11)
    y = height - 100 * mm
    for line in [
        "Project: enterprise-rag",
        "Scope: FastAPI PDF upload, extraction, cleaning, and metadata",
        "Sample document: sample_employee_hr_policy.pdf",
        "Date: 20 December 2026",
    ]:
        canvas.drawString(24 * mm, y, line)
        y -= 8 * mm
    canvas.setFillColor(colors.HexColor("#9FB3C8"))
    canvas.setFont("Times-Italic", 10)
    canvas.drawString(24 * mm, 22 * mm, "This report explains every completed Stage 1 task with code snippets.")
    canvas.restoreState()


def build():
    story = []

    # Cover is drawn by onFirstPage; keep a nearly empty first page.
    story.append(Spacer(1, 240 * mm))
    story.append(PageBreak())

    story.append(P("Contents", "h1"))
    for item in [
        "1.  What this project is",
        "2.  Stage 1 completed tasks",
        "3.  Project structure",
        "4.  End-to-end pipeline",
        "5.  FastAPI application setup",
        "6.  PDF upload API",
        "7.  File validation",
        "8.  PDF text extraction with PyPDF",
        "9.  Page-wise extraction",
        "10. Text normalization",
        "11. Repeated header and footer removal",
        "12. Paragraph reconstruction",
        "13. Metadata extraction",
        "14. API response",
        "15. Sample HR policy test",
        "16. Dependencies, git, and how to run",
        "17. Current limits and next stages",
    ]:
        story.append(P(item, "toc"))
    story.append(PageBreak())

    # 1
    story.append(P("1. What this project is", "h1"))
    story.append(P(
        "enterprise-rag is an Enterprise Document Intelligence platform. The long-term goal is a "
        "Retrieval-Augmented Generation (RAG) system: upload company documents, clean and store them, "
        "then answer questions using the stored content."
    ))
    story.append(P(
        "Stage 1 does not answer questions yet. It builds the first reliable step: take a PDF, extract "
        "the text, clean that text, and return a structured JSON result. Later stages can chunk, embed, "
        "store, and retrieve this cleaned text."
    ))
    story.append(callout(
        "<b>Stage 1 in one sentence.</b> A user uploads a PDF to <font face='Courier'>POST /documents/upload</font>. "
        "The API reads every page, cleans the text, extracts a few metadata fields, and returns the result."
    ))

    # 2
    story.append(P("2. Stage 1 completed tasks", "h1"))
    story.append(P("These ten tasks are implemented in the current codebase and were checked against a sample HR policy PDF."))
    story.append(info_table(
        [
            ["#", "Task", "Status"],
            ["1", "FastAPI application setup", "Done"],
            ["2", "PDF upload API (/documents/upload)", "Done"],
            ["3", "Basic PDF extension validation", "Done"],
            ["4", "PDF text extraction using PyPDF", "Done"],
            ["5", "Page-wise text extraction", "Done"],
            ["6", "Text normalization", "Done"],
            ["7", "Repeated header and footer removal", "Done"],
            ["8", "Paragraph reconstruction", "Done"],
            ["9", "Metadata extraction (document ID, version, effective date)", "Done"],
            ["10", "Tested with a sample HR policy PDF", "Done"],
        ],
        col_widths=[12 * mm, 128 * mm, 30 * mm],
    ))
    story.append(Spacer(1, 8))

    # 3
    story.append(P("3. Project structure", "h1"))
    story.append(P(
        "The working code lives in a small set of files. Empty folders such as "
        "<font face='Courier'>app/chunking</font>, <font face='Courier'>app/embeddings</font>, and "
        "<font face='Courier'>app/retrieval</font> are placeholders for later RAG stages."
    ))
    story.append(code_block(
        """enterprise-rag/
  app/
    main.py                         FastAPI routes and upload pipeline
    ingestion/
      cleaner.py                    Normalize, drop headers/footers, rebuild paragraphs
      metadata_extractor.py         Find document ID, version, effective date
  data/documents/                   Empty folder reserved for stored files
  tests/                            Empty folder reserved for automated tests
  requirements.txt                  Direct Python dependencies
  README.md                         Stage 1 checklist
  .gitignore                        Ignores .venv, cache files, and .env""",
        "Current project layout.",
    ))
    story.append(info_table(
        [
            ["File", "Role"],
            ["app/main.py", "Creates the FastAPI app and runs the upload pipeline."],
            ["app/ingestion/cleaner.py", "Cleans extracted PDF text."],
            ["app/ingestion/metadata_extractor.py", "Pulls Document ID, Version, and Effective date."],
            ["requirements.txt", "Lists the packages needed to run and later extend the project."],
        ],
        col_widths=[62 * mm, 108 * mm],
    ))
    story.append(Spacer(1, 8))

    # 4
    story.append(P("4. End-to-end pipeline", "h1"))
    story.append(P("When a PDF is uploaded, <font face='Courier'>upload_document()</font> runs these steps in order:"))
    story.append(bullets([
        "<b>Validate</b> that the filename ends with <font face='Courier'>.pdf</font>.",
        "<b>Open</b> the uploaded file with PyPDF.",
        "<b>Extract</b> text from each page and keep the raw text.",
        "<b>Normalize</b> Unicode, spaces, and blank lines.",
        "<b>Remove</b> repeated headers and footers across pages.",
        "<b>Reconstruct</b> paragraphs from broken PDF line wraps.",
        "<b>Join</b> cleaned pages into one full-text string.",
        "<b>Extract metadata</b> from that full text.",
        "<b>Return</b> filename, metadata, page count, character count, and per-page text.",
    ]))
    story.append(code_block(
        """Upload PDF
   -> validate .pdf extension
   -> PdfReader(file)
   -> for each page:
         raw_text = page.extract_text()
         cleaned_text = normalize_page_text(raw_text)
   -> remove_repeated_headers_footers(pages)
   -> reconstruct_paragraphs(cleaned_text)
   -> extract_metadata(full_text)
   -> JSON response""",
        "Pipeline order inside POST /documents/upload.",
    ))

    # 5
    story.append(P("5. FastAPI application setup", "h1"))
    story.append(P(
        "FastAPI is the web framework. In <font face='Courier'>app/main.py</font> the application object "
        "is created with a title, description, and version. Two simple GET routes confirm that the server is alive."
    ))
    story.append(code_block(
        '''from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader
from app.ingestion.cleaner import (
    normalize_page_text,
    remove_repeated_page_headers,
    remove_repeated_headers_footers,
    reconstruct_paragraphs
)
from app.ingestion.metadata_extractor import extract_metadata

app = FastAPI(
    title="Enterprise Document Intelligence",
    description="An AI-powered RAG platform",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"message": "Enterprise RAG API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}''',
        "Application setup and health routes in app/main.py.",
    ))
    story.append(P(
        "<font face='Courier'>GET /</font> returns a running message. "
        "<font face='Courier'>GET /health</font> returns <font face='Courier'>{\"status\": \"healthy\"}</font>. "
        "These routes are useful when starting the server or checking that the process is up."
    ))

    # 6
    story.append(P("6. PDF upload API", "h1"))
    story.append(P(
        "The main Stage 1 endpoint is <font face='Courier'>POST /documents/upload</font>. "
        "It accepts one uploaded file through FastAPI’s <font face='Courier'>UploadFile</font>. "
        "<font face='Courier'>python-multipart</font> is required because browsers and API clients send files as multipart form data."
    ))
    story.append(code_block(
        '''@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    # 1. Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )''',
        "Upload route declaration and first validation check.",
    ))
    story.append(P(
        "The function is <font face='Courier'>async</font> so FastAPI can close the uploaded file with "
        "<font face='Courier'>await file.close()</font> after processing. The PDF bytes are read from "
        "<font face='Courier'>file.file</font> and passed to PyPDF."
    ))

    # 7
    story.append(P("7. File validation", "h1"))
    story.append(P(
        "Stage 1 uses basic extension validation. The filename is lowercased, then checked with "
        "<font face='Courier'>endswith(\".pdf\")</font>. That means both <font face='Courier'>policy.pdf</font> "
        "and <font face='Courier'>POLICY.PDF</font> are accepted. A <font face='Courier'>.txt</font> upload is rejected."
    ))
    story.append(KeepTogether([
        info_table(
            [
                ["Check", "Result"],
                ["Filename ends with .pdf", "Continue processing"],
                ["Filename does not end with .pdf", "HTTP 400: Only PDF files are supported"],
                ["PDF has no extractable text", "HTTP 422: No extractable text found in PDF"],
                ["PDF cannot be read", "HTTP 400: Unable to process PDF"],
            ],
            col_widths=[70 * mm, 100 * mm],
        ),
        Spacer(1, 8),
    ]))
    story.append(P(
        "This is intentionally basic. It checks the name, not the file’s magic bytes or MIME type. "
        "A later stage can add stronger checks such as file size limits and content-type validation."
    ))

    # 8
    story.append(P("8. PDF text extraction with PyPDF", "h1"))
    story.append(P(
        "PyPDF opens the uploaded PDF in memory. The code does not save the file to disk during Stage 1. "
        "<font face='Courier'>PdfReader(file.file)</font> loads the document, and each page can then be asked for its text."
    ))
    story.append(code_block(
        '''# 2. Read PDF directly from the uploaded file
pdf_reader = PdfReader(file.file)''',
        "PyPDF reads the uploaded file object directly.",
    ))
    story.append(P(
        "PDF text extraction is imperfect. A PDF stores drawing instructions, not clean paragraphs. "
        "PyPDF often returns one visual line per extracted line, extra spaces, and repeated running headers. "
        "That is why later cleaning steps exist."
    ))

    # 9
    story.append(P("9. Page-wise text extraction", "h1"))
    story.append(P(
        "The pipeline does not flatten the PDF immediately. It walks pages in order, starting at page 1, "
        "and stores a dictionary for each page. Keeping page numbers is useful later for citations in RAG answers."
    ))
    story.append(code_block(
        '''extracted_pages = []

for page_number, page in enumerate(pdf_reader.pages, start=1):
    raw_text = page.extract_text() or ""
    cleaned_text = normalize_page_text(raw_text)

    extracted_pages.append({
        "page_number": page_number,
        "raw_text": raw_text,
        "cleaned_text": cleaned_text
    })''',
        "Each page keeps its number, original extracted text, and cleaned text.",
    ))
    story.append(P(
        "<font face='Courier'>raw_text</font> is the untouched PyPDF output. "
        "<font face='Courier'>cleaned_text</font> starts as the normalized version and is updated by later steps. "
        "If a page has no text, <font face='Courier'>extract_text()</font> may return "
        "<font face='Courier'>None</font>, so the code stores an empty string instead."
    ))

    # 10
    story.append(P("10. Text normalization", "h1"))
    story.append(P(
        "<font face='Courier'>normalize_page_text()</font> in <font face='Courier'>cleaner.py</font> makes "
        "extracted text more consistent without trying to understand document meaning yet."
    ))
    story.append(code_block(
        '''def normalize_page_text(text: str) -> str:
    if not text:
        return ""

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Normalize line endings
    text = text.replace("\\r\\n", "\\n").replace("\\r", "\\n")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \\t]+", " ", text)

    # Remove spaces around line breaks
    text = re.sub(r" *\\n *", "\\n", text)

    # Reduce excessive blank lines
    text = re.sub(r"\\n{3,}", "\\n\\n", text)

    return text.strip()''',
        "Normalization steps in app/ingestion/cleaner.py.",
    ))
    story.append(info_table(
        [
            ["Step", "Why it helps"],
            ["NFKC Unicode normalize", "Turns look-alike characters into a standard form."],
            ["Line-ending cleanup", "Makes Windows and old Mac line breaks behave like a newline."],
            ["Collapse spaces/tabs", "PDF extractors often insert repeated spaces."],
            ["Trim spaces around newlines", "Avoids lines that start or end with stray spaces."],
            ["Limit blank lines", "Keeps paragraph gaps without huge empty regions."],
        ],
        col_widths=[50 * mm, 120 * mm],
    ))
    story.append(Spacer(1, 8))
    story.append(P("On the sample HR PDF, normalization also collapsed the metadata line:"))
    story.append(code_block(
        """Before:
Document ID: HR-POL-001    Version: 2.1    Effective date: 1 January 2026

After:
Document ID: HR-POL-001 Version: 2.1 Effective date: 1 January 2026""",
        "Normalization keeps the words and removes extra spacing.",
    ))

    # 11
    story.append(P("11. Repeated header and footer removal", "h1"))
    story.append(P(
        "Many PDFs print the same title or page number on every page. Those lines are noise for search and RAG. "
        "Stage 1 first used a hardcoded rule for the sample file, then replaced it with a generic detector."
    ))
    story.append(P("11.1 Earlier sample-specific cleaner", "h2"))
    story.append(P(
        "<font face='Courier'>remove_repeated_page_headers()</font> still exists in "
        "<font face='Courier'>cleaner.py</font>, but the upload route no longer calls it. "
        "It only removed one exact line from the sample document:"
    ))
    story.append(code_block(
        r'''r"^Sample Employee HR Policy \| For RAG testing Page \d+$"''',
        "This pattern only matches the sample HR policy header.",
    ))
    story.append(P("11.2 Current generic cleaner", "h2"))
    story.append(P(
        "The live function is <font face='Courier'>remove_repeated_headers_footers()</font>. "
        "It looks at the first 3 lines of each page as header candidates and the last 3 lines as footer candidates. "
        "A line is treated as a running header or footer only if it appears on enough pages."
    ))
    story.append(code_block(
        '''extracted_pages = remove_repeated_headers_footers(extracted_pages)''',
        "The upload pipeline now uses the generic header/footer cleaner.",
    ))
    story.append(P(
        "Page numbers are normalized before counting, so <font face='Courier'>Page 1</font> and "
        "<font face='Courier'>Page 2</font> are treated as the same pattern: "
        "<font face='Courier'>Page &lt;number&gt;</font>."
    ))
    story.append(code_block(
        '''def normalize_candidate(line: str) -> str:
    line = line.strip()
    line = re.sub(
        r"\\b(page\\s*)\\d+\\b",
        r"\\1<number>",
        line,
        flags=re.IGNORECASE
    )
    return line

min_repetitions = max(
    2,
    math.ceil(total_pages * 0.6)
)''',
        "A candidate must appear on at least 2 pages and on at least 60% of pages.",
    ))
    story.append(P(
        "After the repeated patterns are known, the function walks each page again and drops matching lines "
        "only when they sit in the top or bottom window. Body text is left alone. "
        "<font face='Courier'>raw_text</font> is preserved, so the original extraction is still available."
    ))
    story.append(code_block(
        """Sample PDF page 1 before cleaning:
Sample Employee HR Policy | For RAG testing Page 1
EMPLOYEE HANDBOOK
Human Resources Policies & Procedures
Document ID: HR-POL-001 Version: 2.1 Effective date: 1 January 2026

Sample PDF page 1 after header removal:
EMPLOYEE HANDBOOK
Human Resources Policies & Procedures
Document ID: HR-POL-001 Version: 2.1 Effective date: 1 January 2026""",
        "The repeated running header was removed from the sample document.",
    ))

    # 12
    story.append(P("12. Paragraph reconstruction", "h1"))
    story.append(P(
        "PDF extractors wrap sentences at the visual line width. A single paragraph often arrives as several short lines. "
        "<font face='Courier'>reconstruct_paragraphs()</font> joins those wrapped lines back together."
    ))
    story.append(code_block(
        '''def reconstruct_paragraphs(text: str) -> str:
    heading_pattern = re.compile(
        r"^\\s*\\d+(?:\\.\\d+)*\\.?\\s+[A-Z]"
    )
    # blank line  -> end current paragraph
    # numbered heading such as "1.1 Standard schedule"
    #              -> keep heading on its own line
    # other lines  -> join with spaces into one paragraph''',
        "Reconstruction rules used by cleaner.py.",
    ))
    story.append(P("The function treats three kinds of lines differently:"))
    story.append(bullets([
        "<b>Blank line:</b> finish the current paragraph.",
        "<b>Numbered heading</b> such as <font face='Courier'>1. Working Hours and Attendance</font> or <font face='Courier'>1.1 Standard schedule</font>: keep it as its own block.",
        "<b>Normal text:</b> collect consecutive lines and join them with spaces.",
    ]))
    story.append(code_block(
        """Before reconstruction:
The standard working week is Monday through Friday.
Normal office hours are 9:30 a.m. to 6:30 p.m., including
a one-hour lunch break. Employees assigned to customer
support may follow a shift schedule approved by their
department head.

After reconstruction:
The standard working week is Monday through Friday. Normal office hours are 9:30 a.m. to 6:30 p.m., including a one-hour lunch break. Employees assigned to customer support may follow a shift schedule approved by their department head.""",
        "Wrapped PDF lines become one readable paragraph.",
    ))
    story.append(P(
        "One current limitation: unnumbered title lines such as <font face='Courier'>EMPLOYEE HANDBOOK</font> "
        "are treated as normal text, so they can be joined with the following lines. Numbered policy headings are preserved."
    ))

    # 13
    story.append(P("13. Metadata extraction", "h1"))
    story.append(P(
        "After pages are cleaned, the pipeline joins them into one string and searches for three labeled fields. "
        "This is regex-based extraction, which works well when the document uses consistent labels."
    ))
    story.append(code_block(
        '''def extract_metadata(text: str) -> dict:
    metadata = {
        "document_id": None,
        "version": None,
        "effective_date": None
    }

    patterns = {
        "document_id": r"Document ID:\\s*([A-Za-z0-9-]+)",
        "version": r"Version:\\s*([0-9.]+)",
        "effective_date": (
            r"Effective date:\\s*"
            r"(\\d{1,2}\\s+[A-Za-z]+\\s+\\d{4})"
        )
    }''',
        "Metadata patterns in app/ingestion/metadata_extractor.py.",
    ))
    story.append(info_table(
        [
            ["Field", "Looks for", "Sample result"],
            ["document_id", "Document ID: HR-POL-001", "HR-POL-001"],
            ["version", "Version: 2.1", "2.1"],
            ["effective_date", "Effective date: 1 January 2026", "1 January 2026"],
        ],
        col_widths=[38 * mm, 78 * mm, 54 * mm],
    ))
    story.append(Spacer(1, 8))
    story.append(P(
        "If a field is missing, its value stays <font face='Courier'>None</font>. "
        "The search is case-insensitive, so <font face='Courier'>document id:</font> would also match."
    ))

    # 14
    story.append(P("14. API response", "h1"))
    story.append(P(
        "If cleaning succeeds and the combined text is not empty, the endpoint returns JSON. "
        "The response includes both a document-level summary and the per-page details."
    ))
    story.append(code_block(
        '''return {
    "filename": file.filename,
    "metadata": metadata,
    "total_pages": len(pdf_reader.pages),
    "extracted_characters": len(full_text),
    "pages": extracted_pages
}''',
        "Successful upload response shape.",
    ))
    story.append(info_table(
        [
            ["Field", "Meaning"],
            ["filename", "Original uploaded file name."],
            ["metadata", "document_id, version, and effective_date."],
            ["total_pages", "Number of pages in the PDF."],
            ["extracted_characters", "Length of the cleaned full text."],
            ["pages", "List of page_number, raw_text, and cleaned_text."],
        ],
        col_widths=[48 * mm, 122 * mm],
    ))
    story.append(Spacer(1, 8))

    # 15
    story.append(P("15. Sample HR policy test", "h1"))
    story.append(P(
        "The pipeline was tested with <font face='Courier'>sample_employee_hr_policy.pdf</font>, "
        "a 3-page fictional employee handbook created for RAG testing. The same file was run again "
        "while preparing this report."
    ))
    story.append(info_table(
        [
            ["Check", "Result"],
            ["GET /", "200, API running message"],
            ["GET /health", "200, status healthy"],
            ["POST /documents/upload with the sample PDF", "200"],
            ["Pages returned", "3"],
            ["Extracted cleaned characters", "6376"],
            ["document_id", "HR-POL-001"],
            ["version", "2.1"],
            ["effective_date", "1 January 2026"],
            ["Repeated header removed", "Yes, on all 3 pages"],
            ["Upload of notes.txt", "400, Only PDF files are supported"],
        ],
        col_widths=[85 * mm, 85 * mm],
    ))
    story.append(Spacer(1, 8))
    story.append(P("Cleaned page 1 begins like this after the full pipeline:"))
    story.append(code_block(
        """EMPLOYEE HANDBOOK Human Resources Policies & Procedures
Document ID: HR-POL-001 Version: 2.1 Effective date: 1 January 2026
Purpose. This sample handbook describes fictional company policies
for testing document ingestion, text extraction, chunking, embeddings,
retrieval, and question answering.

1. Working Hours and Attendance

1.1 Standard schedule

The standard working week is Monday through Friday. Normal office
hours are 9:30 a.m. to 6:30 p.m., including a one-hour lunch break.""",
        "Sample output after normalization, header removal, and paragraph reconstruction.",
    ))
    story.append(callout(
        "<b>Test takeaway.</b> Stage 1 can ingest the sample HR policy, keep page structure, "
        "remove the running header, rebuild wrapped paragraphs, and extract the three metadata fields."
    ))

    # 16
    story.append(P("16. Dependencies, git, and how to run", "h1"))
    story.append(P("16.1 Direct dependencies", "h2"))
    story.append(P(
        "The current API needs FastAPI, Uvicorn, python-multipart, and PyPDF. "
        "The other packages in <font face='Courier'>requirements.txt</font> are installed for later RAG work: "
        "embeddings, local LLM access, PostgreSQL/pgvector, Word documents, and tests."
    ))
    story.append(code_block(
        """fastapi==0.168.3
uvicorn[standard]==0.58.0
python-multipart==0.0.37
pypdf==7.4.2
python-dotenv==1.2.4
python-docx==1.2.0
sentence-transformers==6.3.0
ollama==0.6.5
pgvector==0.5.1
psycopg[binary]==3.3.10
SQLAlchemy==2.1.10
pytest==9.2.0""",
        "requirements.txt lists direct packages, not every transitive dependency.",
    ))
    story.append(P("16.2 Git hygiene", "h2"))
    story.append(P(
        "The repository ignores the virtual environment, Python cache files, and <font face='Courier'>.env</font>. "
        "The first commit added the ingestion source and dependency list. A later commit documented the Stage 1 checklist in the README."
    ))
    story.append(code_block(
        """.venv/
__pycache__/
*.pyc
.env""",
        ".gitignore keeps generated files and local secrets out of git.",
    ))
    story.append(P("16.3 How to run", "h2"))
    story.append(code_block(
        """python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload""",
        "Start the API locally, then open http://127.0.0.1:8000/docs to upload a PDF.",
    ))
    story.append(P(
        "FastAPI also serves interactive docs at <font face='Courier'>/docs</font>. "
        "That page can be used to call <font face='Courier'>POST /documents/upload</font> without writing a client."
    ))

    # 17
    story.append(P("17. Current limits and next stages", "h1"))
    story.append(P("Stage 1 is complete for PDF ingestion, with a few known limits:"))
    story.append(bullets([
        "Validation checks the filename extension only.",
        "There is no file-size limit yet.",
        "Uploaded files are processed in memory and are not stored in <font face='Courier'>data/documents</font>.",
        "Only PDF is supported. Word support is planned; <font face='Courier'>python-docx</font> is already installed.",
        "Unnumbered titles can be merged into nearby paragraph text.",
        "Metadata extraction depends on the labels Document ID, Version, and Effective date.",
        "<font face='Courier'>tests/</font> is still empty; testing so far was done with the sample PDF and API calls.",
        "Chunking, embeddings, retrieval, and question answering are not implemented yet.",
    ]))
    story.append(P(
        "The empty folders <font face='Courier'>app/chunking</font>, <font face='Courier'>app/embeddings</font>, "
        "<font face='Courier'>app/retrieval</font>, <font face='Courier'>app/services</font>, and "
        "<font face='Courier'>app/api</font> mark the next layers of the RAG system. "
        "The next useful stage is to split cleaned text into chunks and prepare those chunks for embedding."
    ))
    story.append(Spacer(1, 8))
    story.append(callout(
        "<b>Summary.</b> Stage 1 delivered a working FastAPI PDF ingestion pipeline. "
        "A PDF can be uploaded, validated, extracted page by page, cleaned, and returned with metadata. "
        "That cleaned text is the input later RAG stages will need."
    ))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=16 * mm,
        title="Enterprise RAG — Stage 1 Progress Report",
        author="enterprise-rag",
    )
    doc.build(story, onFirstPage=cover_page, onLaterPages=header_footer)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
