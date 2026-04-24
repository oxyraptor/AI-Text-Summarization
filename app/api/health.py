"""
app/api/health.py
GET /health — service health check.
"""
from fastapi import APIRouter
from app.core.config import get_settings
from app.models.model_loader import is_model_available
from app.schemas.response import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Health Check")
async def health_check() -> HealthResponse:
    """Returns current service health and model status."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        model_loaded=is_model_available(),
        model_name=settings.MODEL_NAME,
        version=settings.APP_VERSION,
    )
