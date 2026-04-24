"""
app/core/config.py
Application settings loaded from environment / .env file.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────
    APP_VERSION: str = "1.0.0"
    LOG_LEVEL: str = "INFO"

    # ── Model ────────────────────────────────────────────────────
    MODEL_NAME: str = "sshleifer/distilbart-cnn-12-6"
    DEVICE: str = "auto"  # auto | cpu | cuda

    # ── Limits ───────────────────────────────────────────────────
    MAX_FILE_SIZE_MB: int = 10
    MIN_TEXT_WORDS: int = 30
    MAX_TEXT_WORDS: int = 15000

    # ── CORS ─────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v: str) -> str:
        return v  # kept as comma-separated string; parsed in main.py

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
