"""
app/schemas/response.py
Pydantic response models for all API endpoints.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SummarizeResponse(BaseModel):
    """Full response returned after a summarization request."""

    # ── Core output ─────────────────────────────────────────────
    summary_text: str = Field(..., description="Generated summary")
    summary_type_used: str = Field(..., description="extractive | abstractive | hybrid")

    # ── Content ──────────────────────────────────────────────────
    key_sentences: List[str] = Field(
        default_factory=list,
        description="Top-ranked sentences (extractive / hybrid modes)"
    )
    keywords: List[str] = Field(
        default_factory=list,
        description="Extracted keywords/tags from the original text"
    )
    bullet_points: List[str] = Field(
        default_factory=list,
        description="Bullet-point version of the summary (derived from key sentences)"
    )

    # ── Metrics ──────────────────────────────────────────────────
    word_count_before: int = Field(..., description="Word count of original input")
    word_count_after: int = Field(..., description="Word count of summary")
    compression_ratio: float = Field(..., description="Ratio of summary length to original length")
    processing_time_seconds: float = Field(..., description="Total server-side processing time")

    # ── Optional evaluation ───────────────────────────────────────
    rouge_scores: Optional[Dict[str, float]] = Field(
        None,
        description="ROUGE-1/2/L scores (only if a reference summary is provided)"
    )

    # ── Status ───────────────────────────────────────────────────
    warnings: List[str] = Field(
        default_factory=list,
        description="Non-fatal warnings (e.g., text was truncated, model slow)"
    )
    error: Optional[str] = Field(None, description="Error message if partial failure occurred")


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_name: str
    version: str


class ModelInfo(BaseModel):
    name: str
    description: str
    requires_model: bool


class ModelsResponse(BaseModel):
    modes: List[ModelInfo]
    active_model: str
    device: str


class ExampleItem(BaseModel):
    title: str
    text: str
    suggested_mode: str


class ExamplesResponse(BaseModel):
    examples: List[ExampleItem]


class FeedbackResponse(BaseModel):
    message: str
