"""
app/tests/test_extractive.py
Unit tests for the extractive summarisation service.
"""
from app.services.extractive import extractive_summarize

PARAGRAPH = (
    "The Amazon rainforest is the world's largest tropical rainforest, "
    "covering over five-and-a-half million square kilometres. "
    "It is home to an incredibly diverse range of plant and animal species, "
    "many of which are found nowhere else on Earth. "
    "Deforestation is the primary threat to the Amazon, driven by agriculture, "
    "logging, and urban expansion. "
    "Scientists estimate that if current deforestation rates continue, "
    "the Amazon could reach a tipping point within decades. "
    "Once past this threshold, large sections of the forest could convert "
    "to dry savanna, releasing vast amounts of stored carbon dioxide. "
    "Conservation efforts include protected areas, indigenous land rights, "
    "and international funding schemes designed to reward countries "
    "that preserve their forests. "
    "Brazil, which contains about 60 percent of the Amazon, has pledged "
    "to achieve zero illegal deforestation by 2030. "
    "Experts emphasise that protecting the Amazon is critical not only "
    "for biodiversity but also for regulating the global climate."
)


def test_extractive_returns_dict():
    result = extractive_summarize(PARAGRAPH, length="short")
    assert isinstance(result, dict)
    assert "summary_text" in result
    assert "key_sentences" in result


def test_extractive_short_fewer_sentences_than_medium():
    short = extractive_summarize(PARAGRAPH, length="short")
    medium = extractive_summarize(PARAGRAPH, length="medium")
    assert len(short["key_sentences"]) <= len(medium["key_sentences"])


def test_extractive_preserves_original_sentences():
    result = extractive_summarize(PARAGRAPH, length="medium")
    for sentence in result["key_sentences"]:
        assert sentence in PARAGRAPH


def test_extractive_no_duplicate_sentences():
    result = extractive_summarize(PARAGRAPH, length="long")
    sentences = result["key_sentences"]
    assert len(sentences) == len(set(sentences))


def test_extractive_max_sentences_override():
    result = extractive_summarize(PARAGRAPH, length="long", max_sentences=2)
    assert len(result["key_sentences"]) <= 2


def test_extractive_very_short_text():
    """Should not crash on text shorter than the ranking threshold."""
    short = "The sky is blue. Birds fly high. Water is wet."
    result = extractive_summarize(short, length="medium")
    assert "summary_text" in result
    assert isinstance(result["summary_text"], str)
