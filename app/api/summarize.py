"""
app/api/summarize.py

POST /summarize/text  — summarise plain text sent as JSON body.
POST /summarize/file  — summarise uploaded PDF or plain-text file.

Both endpoints share the same summarisation orchestration logic.
"""
import time
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.schemas.request import FeedbackRequest, SummaryLength, SummaryMode, SummarizeTextRequest
from app.schemas.response import SummarizeResponse
from app.services.extractive import extractive_summarize
from app.services.abstractive import abstractive_summarize
from app.services.hybrid import hybrid_summarize
from app.services.keywords import extract_keywords_tfidf
from app.services.metrics import compute_metrics
from app.utils.pdf_extractor import extract_text_from_pdf
from app.utils.text_preprocessor import word_count

logger = get_logger(__name__)
router = APIRouter(tags=["Summarize"])

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "text/plain",
    "text/markdown",
}


# ---------------------------------------------------------------------------
# Shared orchestration logic
# ---------------------------------------------------------------------------

def _validate_text(text: str, settings) -> list[str]:
    """
    Perform word-count validation. Returns a list of (possibly empty) warnings.
    Raises HTTPException on hard failures.
    """
    wc = word_count(text)
    warnings: list[str] = []

    if wc < settings.MIN_TEXT_WORDS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Input text is too short ({wc} words). "
                f"Please provide at least {settings.MIN_TEXT_WORDS} words."
            ),
        )

    if wc > settings.MAX_TEXT_WORDS:
        warnings.append(
            f"Input text ({wc} words) exceeds the soft limit of "
            f"{settings.MAX_TEXT_WORDS} words. Text will be processed in chunks, "
            "which may reduce summary coherence."
        )

    return warnings


def _run_summarization(
    text: str,
    mode: SummaryMode,
    length: SummaryLength,
    extract_keywords: bool,
    max_sentences: Optional[int],
    max_tokens: Optional[int],
    settings,
) -> SummarizeResponse:
    """
    Core summarisation logic, shared between text and file endpoints.
    """
    start_time = time.perf_counter()
    warnings = _validate_text(text, settings)

    key_sentences: list[str] = []
    summary_text: str = ""

    # ----------------------------------------------------------------
    # Dispatch to the correct service
    # ----------------------------------------------------------------
    if mode == SummaryMode.extractive:
        result = extractive_summarize(text, length=length.value, max_sentences=max_sentences)
        summary_text = result["summary_text"]
        key_sentences = result["key_sentences"]

    elif mode == SummaryMode.abstractive:
        result = abstractive_summarize(text, length=length.value, max_tokens=max_tokens)
        summary_text = result["summary_text"]
        warnings.extend(result.get("warnings", []))
        if not summary_text.strip():
            logger.warning("Abstractive mode produced empty output; falling back to extractive.")
            fallback = extractive_summarize(text, length=length.value, max_sentences=max_sentences)
            summary_text = fallback["summary_text"]
            key_sentences = fallback["key_sentences"]
            warnings.append("Abstractive model produced empty output; extractive fallback was used.")

    elif mode == SummaryMode.hybrid:
        result = hybrid_summarize(
            text,
            length=length.value,
            max_sentences=max_sentences,
            max_tokens=max_tokens,
        )
        summary_text = result["summary_text"]
        key_sentences = result.get("key_sentences", [])
        warnings.extend(result.get("warnings", []))

    # ----------------------------------------------------------------
    # Keywords
    # ----------------------------------------------------------------
    keywords: list[str] = []
    if extract_keywords:
        keywords = extract_keywords_tfidf(text, top_k=12)

    # ----------------------------------------------------------------
    # Bullet points (derived from key_sentences or summary sentences)
    # ----------------------------------------------------------------
    if key_sentences:
        bullet_points = [f"• {s}" for s in key_sentences[:7]]
    else:
        import re
        raw_sentences = re.split(r"(?<=[.!?])\s+", summary_text)
        bullet_points = [f"• {s.strip()}" for s in raw_sentences[:7] if len(s.split()) > 3]

    # ----------------------------------------------------------------
    # Metrics
    # ----------------------------------------------------------------
    metrics = compute_metrics(text, summary_text)
    elapsed = round(time.perf_counter() - start_time, 3)

    logger.info(
        "Summarised [mode=%s, length=%s, words: %d→%d, time=%.2fs]",
        mode.value, length.value,
        metrics["word_count_before"], metrics["word_count_after"],
        elapsed,
    )

    return SummarizeResponse(
        summary_text=summary_text,
        summary_type_used=mode.value,
        key_sentences=key_sentences,
        keywords=keywords,
        bullet_points=bullet_points,
        word_count_before=metrics["word_count_before"],
        word_count_after=metrics["word_count_after"],
        compression_ratio=metrics["compression_ratio"],
        rouge_scores=metrics.get("rouge_scores"),
        processing_time_seconds=elapsed,
        warnings=warnings,
        error=None,
    )


# ---------------------------------------------------------------------------
# Route: POST /summarize/text
# ---------------------------------------------------------------------------

@router.post(
    "/summarize/text",
    response_model=SummarizeResponse,
    summary="Summarise Plain Text",
)
async def summarize_text(body: SummarizeTextRequest) -> SummarizeResponse:
    """
    Summarise a plain-text string.

    Accepts a JSON body with `text` and optional configuration fields.
    Returns a structured summary with metrics, keywords, and key sentences.
    """
    settings = get_settings()
    return _run_summarization(
        text=body.text,
        mode=body.mode,
        length=body.length,
        extract_keywords=body.extract_keywords,
        max_sentences=body.max_sentences,
        max_tokens=body.max_tokens,
        settings=settings,
    )


# ---------------------------------------------------------------------------
# Route: POST /summarize/file
# ---------------------------------------------------------------------------

@router.post(
    "/summarize/file",
    response_model=SummarizeResponse,
    summary="Summarise Uploaded File (PDF or TXT)",
)
async def summarize_file(
    file: UploadFile = File(..., description="PDF or plain-text file to summarise"),
    mode: SummaryMode = Form(SummaryMode.hybrid),
    length: SummaryLength = Form(SummaryLength.medium),
    extract_keywords: bool = Form(True),
    max_sentences: Optional[int] = Form(None),
    max_tokens: Optional[int] = Form(None),
) -> SummarizeResponse:
    """
    Extract text from an uploaded PDF or plain-text file and summarise it.

    Accepts a multipart/form-data request with the file as `file` plus
    the same configuration options as /summarize/text.
    """
    settings = get_settings()

    # ── File size check ────────────────────────────────────────────────────
    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    file_bytes = await file.read()

    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=(
                f"File size ({len(file_bytes) // 1024} KB) exceeds the "
                f"{settings.MAX_FILE_SIZE_MB} MB limit."
            ),
        )

    # ── Content type / extension check ─────────────────────────────────────
    filename = file.filename or ""
    content_type = file.content_type or ""

    is_pdf = filename.lower().endswith(".pdf") or content_type == "application/pdf"
    is_text = (
        filename.lower().endswith((".txt", ".md"))
        or content_type in ("text/plain", "text/markdown")
    )

    if not (is_pdf or is_text):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                f"Unsupported file type '{filename}'. "
                "Please upload a PDF (.pdf) or plain-text (.txt / .md) file."
            ),
        )

    # ── Text extraction ────────────────────────────────────────────────────
    try:
        if is_pdf:
            text = extract_text_from_pdf(file_bytes)
        else:
            text = file_bytes.decode("utf-8", errors="replace")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )

    if not text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No readable text could be extracted from the uploaded file.",
        )

    return _run_summarization(
        text=text,
        mode=mode,
        length=length,
        extract_keywords=extract_keywords,
        max_sentences=max_sentences,
        max_tokens=max_tokens,
        settings=settings,
    )
