"""Runtime settings, read from environment variables or a `.env` file."""

from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    # "embedded" = local Postgres from the pgembed wheel (no Docker); or any Postgres URL.
    database_url: str = "embedded"
    embedder: str = "e5-base"
    # bfloat16 weights of bge-reranker-v2-m3: same model and candidates, ~2.5x faster rerank
    # on CPU; adopted by the phase D rule on dev and test (eval/results/notes.md, 2026-12-17).
    reranker: str = "bge-reranker-v2-m3-bf16"
    # Answer model (LiteLLM name, local Ollama) and the relevance gate: below this best
    # reranker score the assistant abstains without calling the model. Tuned on dev
    # (`eval tune-gate`): 0, i.e. off; the model's own abstention does the work there.
    # See eval/results/notes.md.
    answer_model: str = "ollama_chat/gemma4:26b"
    # How long Ollama keeps the answer model in memory after an API answer (Ollama's default
    # is 5 minutes). Loading it again costs ~30-35 s before the first token here, most of
    # the wait in a demo with pauses; each answer restarts the timer. Only the API's answers
    # use it: eval runs and the judge keep Ollama's default. `ANSWER_KEEP_ALIVE=5m` to undo.
    answer_keep_alive: str | None = "30m"
    # Load the embedder, the reranker, the database pool and the answer model when the API
    # starts (in the background), instead of on the first question (~13 s for the search
    # models, ~30-35 s for gemma4 here). `API_PRELOAD=false` to start light.
    api_preload: bool = True
    answer_threshold: float = 0.0
    # Grade the passages with the answer model before answering (one extra call); the
    # default comes from the dev comparison in eval/results/notes.md.
    # off | filter (refuse on "none", drop unhelpful passages) | partial (also answer as
    # explicitly partial). Off since the test run (eval/results/notes.md): the check
    # refused multi-hop questions whose passages each cover only part of the answer.
    answer_grade: Literal["off", "filter", "partial"] = "off"
    # The judge of the answers (`eval judge`): another model family than the answer model.
    judge_model: str = "ollama_chat/qwen3:30b-a3b-instruct-2507-q4_K_M"
    # Search defaults for the API and the answer graph (`eval retrieval` takes its own flags).
    # Cross-reference expansion after the rerank, "<rerank|pin>:<top>" or "off": pin top 3
    # passed the phase C rule on test English (eval/results/notes.md, 2026-12-10). Italian
    # was never measured with it, so it applies to the languages in `search_expand_langs`.
    search_expand: str | None = "pin:3"
    search_expand_langs: list[str] = ["en"]
    # Merge hits of one short article into the article: not adopted (dev, phase C).
    search_parent: bool = False
    # Passages the answer model is shown, and at most how many of them may be recitals
    # ("off": no cap; needs hybrid_rerank). Gap analysis 2026-12-21 (G1, G2): recitals fill
    # over a third of the passages and expected provisions sit at ranks 9-15. Today's
    # behaviour by default, until the `dev` gate (`eval context-gate`) says otherwise.
    answer_passages: int = Field(8, ge=1)
    search_max_recitals: int | None = Field(None, ge=0)
    # Interview demo: lets `/v1/ask` provoke faults on purpose (navigator/answer/faults.py).
    # Off by default; turn it on only for a demo (`DEMO_FAULTS=true`).
    demo_faults: bool = False
    # One JSON line per `/v1/ask` answer (timings, LLM calls and tokens, prompt version,
    # provisions shown and cited, errors), until Langfuse can run: `TRACE_LOG=logs/traces.jsonl`.
    # Off by default. See navigator/answer/tracelog.py.
    trace_log: Path | None = None

    @field_validator("trace_log", mode="before")
    @classmethod
    def _trace_log_off(cls, value):
        """Blank, `off`, `none`, `false` and `0` turn the trace log off, as `off` does for
        the other settings; otherwise `Path` would take them as file names."""
        if isinstance(value, str) and value.strip().lower() in ("", "off", "none", "false", "0"):
            return None
        return value

    @field_validator("search_max_recitals", mode="before")
    @classmethod
    def _recital_cap_off(cls, value):
        """Blank, `off`, `none` and `false` mean no cap (`0` is a cap: no recital)."""
        if isinstance(value, str) and value.strip().lower() in ("", "off", "none", "false"):
            return None
        return value

    # Model files made locally (the ONNX export of the reranker); outside the repository.
    models_dir: Path = Path.home() / ".cache" / "navigator" / "models"
    corpus_dir: Path = REPO_ROOT / "corpus"
    eval_dir: Path = REPO_ROOT / "eval"

    def search_options(self, lang: str) -> dict:
        """Keyword options of `Retriever.search` (hybrid_rerank) for a question in `lang`;
        empty when nothing applies."""
        from navigator.retrieval.expand import parse_expand

        options: dict = {}
        expand = parse_expand(self.search_expand)
        if expand is not None and lang in self.search_expand_langs:
            options["expand"] = expand
        if self.search_parent:
            options["parent"] = True
        if self.search_max_recitals is not None:
            options["max_recitals"] = self.search_max_recitals
        return options


def get_settings() -> Settings:
    return Settings()
