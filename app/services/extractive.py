"""
app/services/extractive.py

Extractive summarisation using TF-IDF sentence scoring combined with a
TextRank-style graph ranking approach.

Pipeline:
  1. Preprocess text → raw sentences + token lists
  2. Build TF-IDF matrix (sentence × term)
  3. Compute sentence-centroid cosine similarity scores (TF-IDF importance)
  4. Build sentence-similarity graph and run PageRank (TextRank)
  5. Blend both scores with length normalisation
  6. Deduplicate near-identical sentences (cosine sim > 0.85)
  7. Return top-N sentences in original document order
"""
import math
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.logging_config import get_logger
from app.utils.text_preprocessor import preprocess

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Length preference → number of sentences
# ---------------------------------------------------------------------------
_LENGTH_MAP: Dict[str, int] = {
    "short": 3,
    "medium": 6,
    "long": 10,
}


# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def _tfidf_scores(tfidf_matrix: np.ndarray) -> np.ndarray:
    """
    Score each sentence as its cosine similarity to the document centroid.
    Higher score ↔ sentence is more representative of the document vocabulary.
    """
    centroid = tfidf_matrix.mean(axis=0)                   # (1, n_terms)
    scores = cosine_similarity(tfidf_matrix, centroid.reshape(1, -1))
    return scores.flatten()                                # (n_sentences,)


def _textrank_scores(tfidf_matrix: np.ndarray, damping: float = 0.85, iters: int = 50) -> np.ndarray:
    """
    Run PageRank on the sentence similarity graph derived from the TF-IDF matrix.
    This is the TextRank algorithm: sentences that are similar to many
    other important sentences receive a higher rank.
    """
    n = tfidf_matrix.shape[0]
    if n == 1:
        return np.array([1.0])

    # Build similarity matrix
    sim_matrix = cosine_similarity(tfidf_matrix)
    np.fill_diagonal(sim_matrix, 0)

    # Row-normalise (transition probability matrix)
    row_sums = sim_matrix.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1e-10
    sim_matrix = sim_matrix / row_sums

    # Power-iteration PageRank
    scores = np.ones(n) / n
    for _ in range(iters):
        scores = (1 - damping) / n + damping * sim_matrix.T @ scores

    return scores


def _length_penalty(sentences: List[str]) -> np.ndarray:
    """
    Mild length normalisation factor per sentence.
    Very short (< 8 words) and very long (> 50 words) sentences are penalised.
    """
    lengths = np.array([len(s.split()) for s in sentences], dtype=float)
    # Optimal range: 10–35 words → factor ≈ 1.0; outside → < 1.0
    factor = np.clip(lengths / 20.0, 0.3, 1.5)
    # Penalise very long sentences
    too_long = lengths > 50
    factor[too_long] *= 0.7
    return factor


def _deduplicate(
    ranked_indices: List[int],
    tfidf_matrix: np.ndarray,
    threshold: float = 0.85,
) -> List[int]:
    """
    Remove near-duplicate sentences.
    A sentence is dropped if its cosine similarity to any already-selected
    sentence exceeds *threshold*.
    """
    selected: List[int] = []
    selected_vectors: List[np.ndarray] = []

    for idx in ranked_indices:
        vec = tfidf_matrix[idx]
        is_duplicate = False
        for sel_vec in selected_vectors:
            sim = cosine_similarity(vec.reshape(1, -1), sel_vec.reshape(1, -1))[0, 0]
            if sim >= threshold:
                is_duplicate = True
                break
        if not is_duplicate:
            selected.append(idx)
            selected_vectors.append(vec)

    return selected


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extractive_summarize(
    text: str,
    length: str = "medium",
    max_sentences: Optional[int] = None,
) -> Dict:
    """
    Perform extractive summarisation on *text*.

    Args:
        text:          Input text (already cleaned; can be raw).
        length:        "short" | "medium" | "long" — target number of sentences.
        max_sentences: If provided, overrides the *length* preset.

    Returns:
        dict with keys:
          - summary_text    : str  – final summary (sentences joined)
          - key_sentences   : list – selected sentence strings
          - sentence_scores : dict – {sentence: score} for all sentences
    """
    # 1. Preprocess
    sentences, token_lists = preprocess(text)

    if len(sentences) < 3:
        logger.warning("Text too short for extractive summarisation (%d sentences).", len(sentences))
        return {
            "summary_text": " ".join(sentences),
            "key_sentences": sentences,
            "sentence_scores": {s: 1.0 for s in sentences},
        }

    # 2. Determine target number of sentences
    n_target = max_sentences if max_sentences else _LENGTH_MAP.get(length, 6)
    n_target = min(n_target, len(sentences) - 1)

    # 3. Build TF-IDF matrix on processed token strings
    token_strings = [" ".join(tokens) if tokens else "" for tokens in token_lists]

    try:
        vectorizer = TfidfVectorizer(min_df=1, sublinear_tf=True)
        tfidf_matrix = vectorizer.fit_transform(token_strings).toarray()
    except ValueError:
        # Fallback: all sentences are stop-words only
        logger.warning("TF-IDF vectorization failed; using uniform scores.")
        tfidf_matrix = np.ones((len(sentences), 1))

    # 4. Score sentences
    tfidf_sc = _tfidf_scores(tfidf_matrix)          # centroid similarity
    textrank_sc = _textrank_scores(tfidf_matrix)     # PageRank
    length_factor = _length_penalty(sentences)

    # Blend: 50% TF-IDF centroid + 50% TextRank, then apply length factor
    combined = (0.5 * tfidf_sc + 0.5 * textrank_sc) * length_factor

    # 5. Rank descending
    ranked_indices = list(np.argsort(combined)[::-1])

    # 6. Deduplicate
    deduped_indices = _deduplicate(ranked_indices, tfidf_matrix, threshold=0.85)

    # 7. Take top-N and restore original order
    top_indices = sorted(deduped_indices[:n_target])
    key_sentences = [sentences[i] for i in top_indices]

    summary_text = " ".join(key_sentences)

    # Build score map for debugging / visualisation
    sentence_scores = {s: float(combined[i]) for i, s in enumerate(sentences)}

    logger.info(
        "Extractive: %d → %d sentences (target %d).",
        len(sentences), len(key_sentences), n_target,
    )

    return {
        "summary_text": summary_text,
        "key_sentences": key_sentences,
        "sentence_scores": sentence_scores,
    }
