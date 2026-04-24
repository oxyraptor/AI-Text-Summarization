"""
app/utils/text_preprocessor.py

Classic NLP preprocessing pipeline:
  - Text cleaning / normalization
  - Sentence segmentation (NLTK punkt)
  - Tokenization, stopword removal, lemmatization
  - Returns both raw sentences and processed token lists per sentence
"""
import re
import unicodedata
from typing import List, Tuple

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import sent_tokenize, word_tokenize

from app.core.logging_config import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Ensure required NLTK data is present (downloaded once on first import)
# ---------------------------------------------------------------------------
_NLTK_RESOURCES = [
    ("tokenizers/punkt", "punkt"),
    ("tokenizers/punkt_tab", "punkt_tab"),
    ("corpora/stopwords", "stopwords"),
    ("corpora/wordnet", "wordnet"),
    ("corpora/omw-1.4", "omw-1.4"),
]


def ensure_nltk_data() -> None:
    """Download NLTK resources that are not yet present."""
    for path, resource in _NLTK_RESOURCES:
        try:
            nltk.data.find(path)
        except (LookupError, OSError):
            logger.info("Downloading NLTK resource: %s", resource)
            nltk.download(resource, quiet=True)


# ---------------------------------------------------------------------------
# Public preprocessing functions
# ---------------------------------------------------------------------------

def clean_text(text: str) -> str:
    """
    Normalise and sanitise raw text:
      1. Unicode normalisation (NFC)
      2. Remove non-printable / control characters (except newlines)
      3. Collapse excessive whitespace
      4. Keep sentence-ending punctuation intact
    """
    # 1. Unicode normalisation
    text = unicodedata.normalize("NFC", text)

    # 2. Remove control characters except \\n and \\t
    text = re.sub(r"[^\S\n\t]+", " ", text)          # collapse whitespace runs
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)  # strip ctrl chars

    # 3. Fix common PDF / copy-paste artefacts
    text = re.sub(r"-\n", "", text)          # re-join hyphenated line breaks
    text = re.sub(r"\n{3,}", "\n\n", text)   # max two consecutive newlines

    # 4. Trim
    return text.strip()


def segment_sentences(text: str) -> List[str]:
    """
    Split cleaned text into individual sentences using NLTK's punkt tokeniser.
    Filters out very short fragments (fewer than 4 words).
    """
    raw_sentences = sent_tokenize(text)
    sentences = []
    for sent in raw_sentences:
        sent = sent.strip()
        if len(sent.split()) >= 4:         # ignore tiny fragments
            sentences.append(sent)
    return sentences


def tokenize_and_lemmatize(sentence: str) -> List[str]:
    """
    Tokenise a sentence and return a list of cleaned, lemmatised tokens
    with stopwords and punctuation removed.

    Returns meaningful content words only — used for TF-IDF / scoring.
    """
    lemmatizer = WordNetLemmatizer()
    stop_words = set(stopwords.words("english"))

    tokens = word_tokenize(sentence.lower())
    result = []
    for token in tokens:
        if token.isalpha() and token not in stop_words:
            result.append(lemmatizer.lemmatize(token))
    return result


def preprocess(text: str) -> Tuple[List[str], List[List[str]]]:
    """
    Full preprocessing pipeline.

    Args:
        text: Raw input text.

    Returns:
        (sentences, token_lists)
          - sentences     : list of raw sentence strings (original wording)
          - token_lists   : list of processed token lists, one per sentence
    """
    ensure_nltk_data()
    cleaned = clean_text(text)
    sentences = segment_sentences(cleaned)
    token_lists = [tokenize_and_lemmatize(s) for s in sentences]
    return sentences, token_lists


def word_count(text: str) -> int:
    """Return approximate word count for a text string."""
    return len(text.split())
