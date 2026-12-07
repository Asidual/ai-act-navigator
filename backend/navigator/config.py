"""Runtime settings, read from environment variables or a `.env` file."""

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    # "embedded" = local Postgres from the pgembed wheel (no Docker); or any Postgres URL.
    database_url: str = "embedded"
    embedder: str = "e5-base"
    reranker: str = "bge-reranker-v2-m3"
    # Answer model (LiteLLM name, local Ollama) and the relevance gate: below this best
    # reranker score the assistant abstains without calling the model. Tuned on dev
    # (`eval tune-gate`): 0, i.e. off; the model's own abstention does the work there.
    # See eval/results/notes.md.
    answer_model: str = "ollama_chat/gemma4:26b"
    answer_threshold: float = 0.0
    # Grade the passages with the answer model before answering (one extra call); the
    # default comes from the dev comparison in eval/results/notes.md.
    # off | filter (refuse on "none", drop unhelpful passages) | partial (also answer as
    # explicitly partial). Off since the test run (eval/results/notes.md): the check
    # refused multi-hop questions whose passages each cover only part of the answer.
    answer_grade: Literal["off", "filter", "partial"] = "off"
    # The judge of the answers (`eval judge`): another model family than the answer model.
    judge_model: str = "ollama_chat/qwen3:30b-a3b-instruct-2507-q4_K_M"
    corpus_dir: Path = REPO_ROOT / "corpus"
    eval_dir: Path = REPO_ROOT / "eval"


def get_settings() -> Settings:
    return Settings()
