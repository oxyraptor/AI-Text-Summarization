"""
app/main.py
FastAPI application entry point.

Startup sequence:
  1. Configure logging.
  2. Download NLTK resources (if missing).
  3. Load HuggingFace summarisation model into memory.
  4. Register CORS middleware and all API routers.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging_config import get_logger, setup_logging
from app.models.model_loader import load_model
from app.utils.text_preprocessor import ensure_nltk_data
from app.api import health, summarize, info

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
setup_logging()
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Lifespan — runs on startup / shutdown
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: warm up NLP resources on startup."""
    logger.info("=== AI Text Summarizer starting up ===")
    ensure_nltk_data()
    load_model()
    logger.info("=== Startup complete — API is ready ===")
    yield
    logger.info("=== AI Text Summarizer shutting down ===")


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title="AI Text Summarization API",
        description=(
            "A full-stack NLP tool demonstrating extractive (TF-IDF + TextRank) "
            "and abstractive (HuggingFace Transformers) text summarisation. "
            "Supports plain text and PDF inputs."
        ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────
    application.include_router(health.router)
    application.include_router(summarize.router)
    application.include_router(info.router)

    return application


app = create_app()
