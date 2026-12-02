from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Depends, Query

from navigator.retrieval.search import Mode, Retriever, SearchResult

router = APIRouter(prefix="/v1", tags=["search"])


@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    """One retriever per process; models load on the first request."""
    from navigator.config import get_settings
    from navigator.index.db import connect
    from navigator.index.embed import get_embedder
    from navigator.retrieval.rerank import get_reranker

    settings = get_settings()
    conn = connect(settings.database_url)
    return Retriever(conn, get_embedder(settings.embedder), get_reranker(settings.reranker))


@router.get("/search", response_model=SearchResult)
def search(
    q: str = Query(..., min_length=1, max_length=1000),
    lang: Literal["en", "it"] = "en",
    mode: Mode = "hybrid_rerank",
    k: int = Query(8, ge=1, le=50),
    retriever: Retriever = Depends(get_retriever),
) -> SearchResult:
    return retriever.search(q, lang, mode=mode, k=k)
