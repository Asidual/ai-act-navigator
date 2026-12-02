"""Runtime settings, read from environment variables or a `.env` file."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    # "embedded" = local Postgres from the pgembed wheel (no Docker); or any Postgres URL.
    database_url: str = "embedded"
    embedder: str = "e5-base"
    reranker: str = "bge-reranker-v2-m3"
    corpus_dir: Path = REPO_ROOT / "corpus"
    eval_dir: Path = REPO_ROOT / "eval"


def get_settings() -> Settings:
    return Settings()
