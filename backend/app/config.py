from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    environment: str = "development"
    storage_dir: Path = Path("backend/storage/uploads")
    openai_api_key: str | None = None
    openai_model_vision: str = "gpt-4o-mini"
    openai_model_summary: str = "gpt-5"
    fmp_api_key: str | None = None
    base_currency: str = "USD"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
