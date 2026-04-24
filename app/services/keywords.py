"""
app/services/keywords.py

Keyword and named-entity extraction.
  - TF-IDF top-K keywords (always available)
  - Optional spaCy NER (PERSON, ORG, GPE, DATE) — skipped if spaCy not installed
"""
import re
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.logging_config import get_logger
from app.utils.text_preprocessor import clean_text

logger = get_logger(__name__)

# Number of top keywords to return by default
DEFAULT_TOP_K = 10


def extract_keywords_tfidf(text: str, top_k: int = DEFAULT_TOP_K) -> List[str]:
    """
    Extract the most important keywords using TF-IDF scores on single words.
    Works on a single document by treating each sentence as a sub-document.
    """
    cleaned = clean_text(text)
    # Split into sentences as pseudo-documents so IDF is meaningful
    sentences = [s.strip() for s in re.split(r"[.!?]", cleaned) if len(s.strip()) > 5]

    if not sentences:
        return []

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=500,
            ngram_range=(1, 2),       # unigrams + bigrams
            sublinear_tf=True,
        )
        tfidf_matrix = vectorizer.fit_transform(sentences)

        # Sum TF-IDF across all sentences → global importance
        scores = tfidf_matrix.sum(axis=0).A1
        feature_names = vectorizer.get_feature_names_out()

        # Sort descending
        top_indices = scores.argsort()[::-1][:top_k]
        keywords = [feature_names[i] for i in top_indices if scores[i] > 0]
        return keywords

    except Exception as exc:
        logger.warning("Keyword extraction failed: %s", exc)
        return []


def extract_entities(text: str) -> List[str]:
    """
    Extract named entities using spaCy (if installed).
    Returns a deduplicated list of entity strings.
    Falls back to an empty list if spaCy is not available.
    """
    try:
        import spacy  # type: ignore
        try:
            nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model 'en_core_web_sm' not found. Skipping NER.")
            return []

        doc = nlp(text[:10000])  # limit for speed
        keep_labels = {"PERSON", "ORG", "GPE", "DATE", "PRODUCT", "EVENT"}
        seen = set()
        entities: List[str] = []
        for ent in doc.ents:
            if ent.label_ in keep_labels and ent.text not in seen:
                seen.add(ent.text)
                entities.append(ent.text)
        return entities

    except ImportError:
        logger.info("spaCy not installed; skipping named-entity extraction.")
        return []
