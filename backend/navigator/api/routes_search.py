import threading
from collections.abc import Callable
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from navigator.retrieval.parent import articles_if_needed
from navigator.retrieval.search import Mode, Retriever, SearchResult

router = APIRouter(prefix="/v1", tags=["search"])

CONTEXTS_FILE = "../corpus/contexts/ollama_chat_gemma4-26b.jsonl"
# lru_cache does not lock: the UI's two columns send their first requests at the same time,
# and without this both threads would load the models and open a connection.
_LOAD_LOCK = threading.Lock()


def _load_shared():
    from navigator.config import get_settings
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.rerank import get_reranker

    settings = get_settings()
    # autocommit: one SQL error must not leave the shared connection in an aborted transaction
    conn = connect(settings.database_url, autocommit=True)
    return settings, conn, get_embedder(settings.embedder), get_reranker(settings.reranker)


@lru_cache(maxsize=1)
def _shared():
    """Connection, embedder and reranker, loaded once per process on the first request."""
    return _load_shared()


@lru_cache(maxsize=2)
def _retriever(contextual: bool) -> Retriever:
    settings, conn, embedder, reranker = _shared()
    index_model = f"{settings.embedder}+ctx" if contextual else settings.embedder
    articles = articles_if_needed(settings)
    return Retriever(conn, embedder, reranker, index_model=index_model, articles=articles)


def get_retriever(
    contextual: bool = Query(False, description="Search the '<embedder>+ctx' index."),
) -> Retriever:
    with _LOAD_LOCK:
        return _retriever(contextual)


def get_search_options() -> Callable[[str], dict]:
    """`lang -> Retriever.search options` from the settings (expansion, parent articles)."""
    from navigator.config import get_settings

    return get_settings().search_options


def missing_index_detail(model: str) -> str:
    command = f"uv run navigator index build --embedder {model.removesuffix('+ctx')}"
    if model.endswith("+ctx"):
        command += f" --contexts {CONTEXTS_FILE}"
    return f"Index '{model}' has no embeddings. Build it with: {command}"


@router.get("/search", response_model=SearchResult)
def search(
    q: str = Query(..., min_length=1, max_length=1000),
    lang: Literal["en", "it"] = "en",
    mode: Mode = "hybrid_rerank",
    k: int = Query(8, ge=1, le=50),
    candidates: int = Query(50, ge=5, le=100),
    relevance: bool = Query(True, description="Score the shown hits (relevance, cosine)."),
    expand: bool = Query(
        True, description="Follow cross-references as set in `search_expand` (hybrid_rerank)."
    ),
    retriever: Retriever = Depends(get_retriever),
    search_options: Callable[[str], dict] = Depends(get_search_options),
) -> SearchResult:
    if mode != "lexical" and not retriever.has_index():
        raise HTTPException(409, missing_index_detail(retriever.index_model))
    options = search_options(lang) if mode == "hybrid_rerank" else {}
    if not expand:
        options.pop("expand", None)
    return retriever.search(
        q, lang, mode=mode, k=k, candidates=candidates, relevance=relevance, **options
    )
