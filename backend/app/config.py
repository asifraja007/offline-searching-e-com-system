from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        extra="ignore"
    )

    database_url: str = "sqlite:///./data/products.db"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    search_limit: int = 10
    suggestion_limit: int = 8
    embeddings_dir: str = "data/embeddings"


settings = Settings()
