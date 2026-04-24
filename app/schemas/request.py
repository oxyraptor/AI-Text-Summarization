"""
app/schemas/request.py
Pydantic request models for all API endpoints.
"""
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class SummaryMode(str, Enum):
    extractive = "extractive"
    abstractive = "abstractive"
    hybrid = "hybrid"


class SummaryLength(str, Enum):
    short = "short"
    medium = "medium"
    long = "long"


class SummarizeTextRequest(BaseModel):
    """
    Request body for POST /summarize/text.
    """
    text: str = Field(..., description="Input text to summarize (min 30, max 15 000 words)")
    mode: SummaryMode = Field(SummaryMode.hybrid, description="Summarization strategy")
    length: SummaryLength = Field(SummaryLength.medium, description="Desired summary length")
    extract_keywords: bool = Field(True, description="Whether to extract keywords from the text")
    max_sentences: Optional[int] = Field(
        None, ge=1, le=50,
        description="Max sentences for extractive mode (overrides 'length' if set)"
    )
    max_tokens: Optional[int] = Field(
        None, ge=50, le=512,
        description="Max tokens for abstractive model output (overrides 'length' if set)"
    )

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Input text cannot be empty.")
        return stripped


class FeedbackRequest(BaseModel):
    """
    Optional user feedback on a generated summary.
    """
    summary_text: str = Field(..., description="The summary that was generated")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 (poor) to 5 (excellent)")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment")
    mode_used: Optional[SummaryMode] = None
