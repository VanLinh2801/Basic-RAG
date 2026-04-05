from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "Basic RAG Backend"
    app_env: str = "development"
    app_debug: bool = True
    openai_api_key: SecretStr | None = None
    openai_chat_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: SecretStr | None = None
    qdrant_collection: str = "documents"
    embedding_dimensions: int = 1536
    top_k: int = 4
    score_threshold: float = 0.2
    chunk_size: int = 800
    chunk_overlap: int = 120
    max_history_messages: int = 6
    allowed_scan_path: Path = Field(default=Path("../data/raw"))
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if not settings.allowed_scan_path.is_absolute():
        settings.allowed_scan_path = (Path(__file__).resolve().parents[3] / settings.allowed_scan_path).resolve()
    return settings
