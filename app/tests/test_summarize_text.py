"""
app/tests/test_summarize_text.py
Tests for POST /summarize/text endpoint.
"""
import pytest

SAMPLE_TEXT = (
    "Artificial intelligence (AI) is transforming industries worldwide. "
    "From healthcare to finance, intelligent systems are being deployed to "
    "automate tasks, analyse large datasets, and improve decision-making. "
    "Machine learning algorithms can now diagnose diseases from medical images "
    "with accuracy comparable to specialist physicians. In financial markets, "
    "AI-driven trading systems execute millions of trades per second, optimising "
    "portfolios in real time. Natural language processing enables virtual "
    "assistants to understand and respond to human speech, while computer vision "
    "powers self-driving vehicles and surveillance systems. Despite these advances, "
    "significant challenges remain, including algorithmic bias, explainability, "
    "and the ethical implications of autonomous decision-making. Researchers and "
    "policymakers are working together to establish frameworks that ensure AI "
    "development is safe, fair, and beneficial to humanity."
)


def test_extractive_returns_200(client):
    resp = client.post(
        "/summarize/text",
        json={"text": SAMPLE_TEXT, "mode": "extractive", "length": "short"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["summary_text"]
    assert data["summary_type_used"] == "extractive"
    assert data["word_count_before"] > 0
    assert data["compression_ratio"] < 1.0


def test_extractive_returns_key_sentences(client):
    resp = client.post(
        "/summarize/text",
        json={"text": SAMPLE_TEXT, "mode": "extractive", "length": "medium"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data["key_sentences"], list)
    assert len(data["key_sentences"]) > 0


def test_keywords_present_when_enabled(client):
    resp = client.post(
        "/summarize/text",
        json={"text": SAMPLE_TEXT, "mode": "extractive", "extract_keywords": True},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data["keywords"], list)
    assert len(data["keywords"]) > 0


def test_empty_text_returns_422(client):
    resp = client.post(
        "/summarize/text",
        json={"text": "", "mode": "extractive"},
    )
    assert resp.status_code == 422


def test_too_short_text_returns_400(client):
    resp = client.post(
        "/summarize/text",
        json={"text": "Hello world.", "mode": "extractive"},
    )
    assert resp.status_code == 400


def test_response_schema_complete(client):
    resp = client.post(
        "/summarize/text",
        json={"text": SAMPLE_TEXT, "mode": "extractive", "length": "short"},
    )
    assert resp.status_code == 200
    data = resp.json()
    required_fields = {
        "summary_text", "summary_type_used", "word_count_before",
        "word_count_after", "compression_ratio", "processing_time_seconds",
        "warnings", "key_sentences", "keywords", "bullet_points",
    }
    assert required_fields.issubset(data.keys())


def test_models_endpoint(client):
    resp = client.get("/models")
    assert resp.status_code == 200
    data = resp.json()
    assert "modes" in data
    assert len(data["modes"]) == 3


def test_examples_endpoint(client):
    resp = client.get("/examples")
    assert resp.status_code == 200
    data = resp.json()
    assert "examples" in data
    assert len(data["examples"]) > 0
