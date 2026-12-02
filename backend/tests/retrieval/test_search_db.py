from pathlib import Path

import pytest

from navigator.corpus.chunk import build_chunks
from navigator.corpus.parse_consolidated import parse_consolidated
from navigator.index.build import build_index
from navigator.index.embed import HashEmbedder
from navigator.retrieval.search import Retriever

pytestmark = pytest.mark.db
FIXTURES = Path(__file__).parents[1] / "fixtures"


class OverlapReranker:
    """Scores by how many query words appear in the text (deterministic stand-in)."""

    name = "overlap"

    def score(self, query: str, texts: list[str]) -> list[float]:
        words = set(query.lower().split())
        return [float(sum(w in t.lower() for w in words)) for t in texts]


class ReverseReranker:
    name = "reverse"

    def score(self, query: str, texts: list[str]) -> list[float]:
        return [float(i) for i in range(len(texts))]


@pytest.fixture
def retriever(db_conn):
    provisions = []
    for name, lang in [("cons_art5_en.xhtml", "en"), ("cons_art5_it.xhtml", "it"),
                       ("cons_anx3_en.xhtml", "en")]:  # fmt: skip
        provisions += parse_consolidated((FIXTURES / name).read_bytes(), "aia", lang, "v")
    embedder = HashEmbedder()
    build_index(db_conn, build_chunks(provisions), embedder)
    return Retriever(db_conn, embedder, OverlapReranker())


def test_lexical_finds_subliminal(retriever):
    result = retriever.search("subliminal techniques", "en", mode="lexical", k=3)
    assert "aia/art_5/par_1/pt_a" in [h.provision_id for h in result.hits]


def test_italian_apostrophes(retriever):
    result = retriever.search("Qual è l'obbligo dell'utilizzatore?", "it", mode="hybrid", k=5)
    assert len(result.hits) >= 1
    assert all(h.chunk_id.endswith("#it") or "#it~" in h.chunk_id for h in result.hits)


def test_stopword_query_falls_back_to_dense(retriever):
    result = retriever.search("the of ?", "en", mode="hybrid", k=4)
    assert len(result.hits) == 4


def test_rerank_reorders(retriever):
    plain = retriever.search("biometric identification", "en", mode="hybrid", k=5, candidates=5)
    retriever.reranker = ReverseReranker()
    reranked = retriever.search(
        "biometric identification", "en", mode="hybrid_rerank", k=5, candidates=5
    )
    assert [h.chunk_id for h in reranked.hits] == [h.chunk_id for h in reversed(plain.hits)]
    assert [h.rank for h in reranked.hits] == [1, 2, 3, 4, 5]


def test_timings_keys(retriever):
    result = retriever.search("emotion recognition", "en", mode="hybrid_rerank", k=3)
    assert set(result.timings_ms) == {"embed", "dense", "lexical", "fuse", "rerank"}
    assert set(retriever.search("x", "en", mode="lexical").timings_ms) == {"lexical"}


def test_unknown_mode_rejected(retriever):
    with pytest.raises(ValueError):
        retriever.search("x", "en", mode="semantic")
