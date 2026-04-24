"""
app/services/hybrid.py

Hybrid summarisation:
  - For short-medium documents: run abstractive directly.
  - For long documents (> HYBRID_THRESHOLD words):
      1. Run extractive to reduce to ≤ REDUCED_WORD_LIMIT words.
      2. Run abstractive on the extracted content.
  - Returns both the key sentences (from extractive) and the final summary.
"""
from typing import Dict, List

from app.core.logging_config import get_logger
from app.services.extractive import extractive_summarize
from app.services.abstractive import abstractive_summarize
from app.models.model_loader import is_model_available
from app.utils.text_preprocessor import word_count

logger = get_logger(__name__)

HYBRID_THRESHOLD = 800       # words – use extractive pre-pass above this
REDUCED_WORD_LIMIT = 700     # target word count after extractive pre-pass


def hybrid_summarize(
    text: str,
    length: str = "medium",
    max_sentences: int = None,
    max_tokens: int = None,
) -> Dict:
    """
    Hybrid summarisation pipeline.

    Returns:
        dict with keys:
          - summary_text  : str
          - key_sentences : list[str]
          - warnings      : list[str]
          - intermediate  : str  (extractive output before abstractive pass)
    """
    wc = word_count(text)
    warnings: List[str] = []
    key_sentences: List[str] = []
    intermediate: str = ""

    # -----------------------------------------------------------------
    # Step 1 – Extractive pre-pass if document is long
    # -----------------------------------------------------------------
    if wc > HYBRID_THRESHOLD:
        logger.info(
            "Hybrid: document is %d words → extractive pre-pass.", wc
        )
        # Estimate how many sentences we need to stay ≤ REDUCED_WORD_LIMIT
        approx_words_per_sentence = wc / max(1, len(text.split(". ")))
        target_sentences = max(4, int(REDUCED_WORD_LIMIT / max(1, approx_words_per_sentence)))
        target_sentences = min(target_sentences, 30)

        ext_result = extractive_summarize(
            text, length=length, max_sentences=target_sentences
        )
        key_sentences = ext_result["key_sentences"]
        intermediate = ext_result["summary_text"]
        input_for_abstractive = intermediate
        logger.info(
            "Hybrid: extractive reduced %d → %d words.",
            wc, word_count(input_for_abstractive),
        )
    else:
        # Short doc: extractive key sentences only for display
        ext_result = extractive_summarize(text, length=length, max_sentences=max_sentences)
        key_sentences = ext_result["key_sentences"]
        intermediate = ext_result["summary_text"]
        input_for_abstractive = text

    # -----------------------------------------------------------------
    # Step 2 – Abstractive pass
    # -----------------------------------------------------------------
    if not is_model_available():
        warnings.append(
            "Abstractive model not loaded — returning extractive summary only."
        )
        return {
            "summary_text": intermediate,
            "key_sentences": key_sentences,
            "intermediate": intermediate,
            "warnings": warnings,
        }

    abs_result = abstractive_summarize(
        input_for_abstractive, length=length, max_tokens=max_tokens
    )
    warnings.extend(abs_result.get("warnings", []))

    final_summary = abs_result["summary_text"]
    if not final_summary.strip():
        warnings.append("Abstractive pass produced no output; using extractive summary.")
        final_summary = intermediate

    return {
        "summary_text": final_summary,
        "key_sentences": key_sentences,
        "intermediate": intermediate,
        "warnings": warnings,
    }
