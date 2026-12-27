from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ENGIMIND_", env_file=".env", extra="ignore")

    environment: str = "development"
    data_dir: Path = Path("./data")
    max_upload_bytes: int = Field(default=20_000_000, gt=0, le=100_000_000)
    vector_search_enabled: bool = False
    embedding_dimensions: int = Field(default=384, gt=0)
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "engimind"
    api_key: SecretStr | None = None
    llm_base_url: str | None = None
    llm_api_key: SecretStr | None = None
    llm_model: str | None = None
    embedding_model: str = "BAAI/bge-small-en-v1.5"


@lru_cache
def get_settings() -> Settings:
    return Settings()
