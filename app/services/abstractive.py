"""
app/services/abstractive.py

Abstractive summarisation using a HuggingFace seq2seq transformer model
(default: sshleifer/distilbart-cnn-12-6).

Supports long-document chunking:
  1. Tokenise input → split into overlapping chunks of ≤ MAX_CHUNK_TOKENS
  2. Summarise each chunk individually via the pipeline
  3. Concatenate chunk summaries → optional second-pass summarisation
"""
from typing import Dict, List, Optional

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.models.model_loader import get_pipeline, is_model_available

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
MAX_CHUNK_TOKENS = 900       # stay safely under model's 1024-token limit
CHUNK_OVERLAP_WORDS = 40     # overlap in words between consecutive chunks

# Length preset → (min_length, max_length) in tokens for the model
_LENGTH_PRESETS = {
    "short":  (40,  80),
    "medium": (80,  160),
    "long":   (150, 300),
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _word_chunks(text: str, max_words: int = 600, overlap: int = 40) -> List[str]:
    """
    Split *text* into overlapping word-based chunks.
    Each chunk has at most *max_words* words with *overlap* words carried
    forward to preserve context at chunk boundaries.
    """
    words = text.split()
    if len(words) <= max_words:
        return [text]

    chunks: List[str] = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))
        if end == len(words):
            break
        start = end - overlap  # step back for overlap

    return chunks


def _summarize_chunk(
    text: str,
    min_len: int,
    max_len: int,
) -> str:
    """
    Call the HuggingFace pipeline on a single text chunk.
    Returns the generated summary string.
    """
    pipe = get_pipeline()
    result = pipe(
        text,
        min_length=min_len,
        max_length=max_len,
        do_sample=False,
        truncation=True,
    )
    return result[0]["summary_text"].strip()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def abstractive_summarize(
    text: str,
    length: str = "medium",
    max_tokens: Optional[int] = None,
) -> Dict:
    """
    Generate an abstractive summary using a transformer model.

    Args:
        text:       Input text (raw or pre-extracted).
        length:     "short" | "medium" | "long"
        max_tokens: If set, overrides the length preset's max_length.

    Returns:
        dict with keys:
          - summary_text : str  – final generated summary
          - warnings     : list – non-fatal issues (e.g., chunked, model slow)
    """
    warnings: List[str] = []

    if not is_model_available():
        return {
            "summary_text": "",
            "warnings": [
                "Abstractive model is not available. "
                "Please set MODEL_NAME in .env or use extractive mode."
            ],
        }

    min_len, max_len = _LENGTH_PRESETS.get(length, (80, 160))
    if max_tokens:
        max_len = max_tokens

    # --- Chunk the input ---
    chunks = _word_chunks(text, max_words=600, overlap=CHUNK_OVERLAP_WORDS)

    if len(chunks) > 1:
        logger.info("Long document: splitting into %d chunks for abstractive summarisation.", len(chunks))
        warnings.append(
            f"Document was split into {len(chunks)} chunks for processing. "
            "Final summary is a merge of chunk-level summaries."
        )

    try:
        chunk_summaries: List[str] = []
        for i, chunk in enumerate(chunks):
            logger.debug("Summarising chunk %d/%d …", i + 1, len(chunks))
            # For individual chunks use shorter output to avoid ramps
            chunk_min = max(20, min_len // max(1, len(chunks)))
            chunk_max = max(50, max_len // max(1, len(chunks)) + 30)
            s = _summarize_chunk(chunk, min_len=chunk_min, max_len=chunk_max)
            chunk_summaries.append(s)

        merged = " ".join(chunk_summaries)

        # Second-pass consolidation if multiple chunks
        if len(chunk_summaries) > 1:
            logger.info("Running second-pass summarisation on merged chunk summaries.")
            merged = _summarize_chunk(merged, min_len=min_len, max_len=max_len)

    except Exception as exc:
        logger.error("Abstractive summarisation failed: %s", exc)
        return {
            "summary_text": "",
            "warnings": [f"Model inference failed: {str(exc)}. Try extractive mode."],
        }

    logger.info("Abstractive summarisation complete.")
    return {
        "summary_text": merged,
        "warnings": warnings,
    }
