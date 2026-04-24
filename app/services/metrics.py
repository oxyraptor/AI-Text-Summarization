"""
app/services/metrics.py

Compute summary quality metrics:
  - Compression ratio
  - Word counts (before / after)
  - Optional ROUGE-1, ROUGE-2, ROUGE-L scores (requires rouge-score package
    and a reference summary; skipped gracefully if unavailable).
"""
from typing import Dict, Optional

from app.core.logging_config import get_logger

logger = get_logger(__name__)


def compute_metrics(
    original_text: str,
    summary_text: str,
    reference_summary: Optional[str] = None,
) -> Dict:
    """
    Compute all available quality metrics for a summary.

    Args:
        original_text:     The source text that was summarised.
        summary_text:      The generated summary.
        reference_summary: Optional gold-standard reference for ROUGE scoring.

    Returns:
        dict with:
          - word_count_before : int
          - word_count_after  : int
          - compression_ratio : float  (0‒1; lower = more compressed)
          - rouge_scores      : dict | None
    """
    wc_before = len(original_text.split())
    wc_after = len(summary_text.split())
    compression = round(wc_after / max(1, wc_before), 4)

    rouge_scores = None
    if reference_summary:
        rouge_scores = _compute_rouge(summary_text, reference_summary)

    return {
        "word_count_before": wc_before,
        "word_count_after": wc_after,
        "compression_ratio": compression,
        "rouge_scores": rouge_scores,
    }


def _compute_rouge(
    hypothesis: str,
    reference: str,
) -> Optional[Dict[str, float]]:
    """
    Compute ROUGE-1, ROUGE-2, and ROUGE-L F1 scores.
    Returns None if the rouge-score package is not installed.
    """
    try:
        from rouge_score import rouge_scorer  # type: ignore

        scorer = rouge_scorer.RougeScorer(
            ["rouge1", "rouge2", "rougeL"], use_stemmer=True
        )
        scores = scorer.score(reference, hypothesis)
        return {
            "rouge1": round(scores["rouge1"].fmeasure, 4),
            "rouge2": round(scores["rouge2"].fmeasure, 4),
            "rougeL": round(scores["rougeL"].fmeasure, 4),
        }
    except ImportError:
        logger.info("rouge-score not installed; ROUGE metrics skipped.")
        return None
    except Exception as exc:
        logger.warning("ROUGE computation failed: %s", exc)
        return None
