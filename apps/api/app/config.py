from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central config: limits, CORS, price tables. No magic numbers in logic."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="MDROP_")

    app_name: str = "MDrop API"
    debug: bool = False

    cors_origins: list[str] = ["http://localhost:3000"]

    max_upload_size_bytes: int = 25 * 1024 * 1024  # 25 MB
    allowed_extensions: set[str] = {
        ".pdf",
        ".docx",
        ".xlsx",
        ".pptx",
        ".html",
        ".htm",
        ".txt",
        ".md",
    }

    # $ per 1K tokens, used to estimate cost saved by optimization
    token_price_per_1k: dict[str, float] = {
        "gpt": 0.005,
        "claude": 0.003,
        "gemini": 0.00125,
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()
