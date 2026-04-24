"""
app/models/model_loader.py

Singleton HuggingFace model loader.
Loads the summarization pipeline once at startup and reuses it for all requests.
Falls back gracefully if the model cannot be loaded (e.g., no internet, low RAM).
"""
import gc
import threading
from typing import Optional

from app.core.config import get_settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

_pipeline = None
_load_lock = threading.Lock()
_load_attempted = False
_load_failed = False


def _resolve_device() -> str:
    """Resolve 'auto' to 'cuda' if available, else 'cpu'."""
    setting = get_settings().DEVICE.lower()
    if setting == "auto":
        try:
            import torch
            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"
    return setting


def load_model() -> None:
    """
    Load the HuggingFace summarization pipeline into the module-level singleton.
    Thread-safe; idempotent (no-op if already loaded).

    MODEL_NAME=="none" → abstractive mode disabled; extractive still works.
    """
    global _pipeline, _load_attempted, _load_failed

    settings = get_settings()
    model_name = settings.MODEL_NAME.strip()

    if model_name.lower() == "none":
        logger.info("MODEL_NAME=none → abstractive summarization disabled.")
        _load_attempted = True
        return

    with _load_lock:
        if _load_attempted:
            return
        _load_attempted = True

        try:
            from transformers import pipeline as hf_pipeline  # type: ignore

            device_str = _resolve_device()
            device_id = 0 if device_str == "cuda" else -1  # transformers uses int

            logger.info(
                "Loading summarization model '%s' on device '%s' …",
                model_name, device_str,
            )
            _pipeline = hf_pipeline(
                "summarization",
                model=model_name,
                device=device_id,
            )
            logger.info("Model loaded successfully.")
        except Exception as exc:
            _load_failed = True
            logger.error("Failed to load model '%s': %s", model_name, exc)
            logger.warning(
                "Abstractive summarization will be unavailable. "
                "Extractive mode will still work."
            )


def get_pipeline():
    """
    Return the loaded HuggingFace pipeline, or None if not available.
    Call load_model() first (done at startup in main.py).
    """
    return _pipeline


def is_model_available() -> bool:
    """Return True if the abstractive model was loaded successfully."""
    return _pipeline is not None


def unload_model() -> None:
    """Release model memory (useful for testing or low-resource environments)."""
    global _pipeline, _load_attempted, _load_failed
    _pipeline = None
    _load_attempted = False
    _load_failed = False
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass
