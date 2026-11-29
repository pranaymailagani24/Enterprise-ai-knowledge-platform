"""Environment-backed application settings."""
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k: int = 5
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    max_upload_size_mb: int = 20
    data_dir: Path = ROOT / "data"
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def uploads_dir(self) -> Path: return self.data_dir / "uploads"
    @property
    def vector_dir(self) -> Path: return self.data_dir / "vector_store"

@lru_cache
def get_settings() -> Settings:
    return Settings()
