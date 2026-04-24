"""
app/utils/pdf_extractor.py

Safe PDF text extraction using pdfminer.six.
Handles multi-page PDFs, strips common artefacts, and normalises whitespace.
"""
import io
import re
from typing import Optional

from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfpage import PDFPage
from pdfminer.pdfparser import PDFParser

from app.core.logging_config import get_logger

logger = get_logger(__name__)


def _is_valid_pdf(data: bytes) -> bool:
    """Check the PDF magic bytes (%PDF-)."""
    return data[:5] == b"%PDF-"


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract and clean text from a PDF byte stream.

    Args:
        pdf_bytes: Raw PDF file bytes.

    Returns:
        Extracted plain text string.

    Raises:
        ValueError: If the bytes do not represent a valid PDF.
        RuntimeError: If extraction fails unexpectedly.
    """
    if not _is_valid_pdf(pdf_bytes):
        raise ValueError("Uploaded file does not appear to be a valid PDF.")

    try:
        # Count pages first to give useful logging
        parser = PDFParser(io.BytesIO(pdf_bytes))
        doc = PDFDocument(parser)
        page_count = sum(1 for _ in PDFPage.create_pages(doc))
        logger.info("Extracting text from PDF (%d pages)", page_count)
    except Exception as exc:
        logger.warning("Could not count PDF pages: %s", exc)

    # Use pdfminer high-level extraction
    output_buffer = io.StringIO()
    laparams = LAParams(
        line_margin=0.5,
        char_margin=2.0,
        all_texts=True,
    )
    try:
        extract_text_to_fp(
            io.BytesIO(pdf_bytes),
            output_buffer,
            laparams=laparams,
            output_type="text",
            codec="utf-8",
        )
    except Exception as exc:
        raise RuntimeError(f"PDF text extraction failed: {exc}") from exc

    raw_text = output_buffer.getvalue()
    return _clean_pdf_text(raw_text)


def _clean_pdf_text(text: str) -> str:
    """
    Post-process extracted PDF text to:
    - Remove page number artifacts
    - Re-join hyphenated line breaks
    - Collapse excessive blank lines
    - Normalise whitespace
    """
    # Re-join words broken by hyphen + newline
    text = re.sub(r"-\n", "", text)

    # Remove isolated page numbers (lines that are just a number)
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)

    # Collapse 3+ consecutive blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Normalise horizontal whitespace within lines
    lines = []
    for line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", line).strip()
        lines.append(line)
    text = "\n".join(lines)

    return text.strip()
