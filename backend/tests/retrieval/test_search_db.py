from pathlib import Path

import pytest

from navigator.corpus.chunk import Chunk, build_chunks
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


def chunk(pid: str, text: str) -> Chunk:
    return Chunk(
        id=f"{pid}#en", provision_id=pid, lang="en", version="v", kind="annex", binding=True,
        sources=["s"], heading=pid, text=text, embed_text=text, cross_refs=[],
    )  # fmt: skip


def test_lexical_prefers_focused_chunk_over_long_list(db_conn):
    # A long list that mentions the query's words in passing must not outrank a short
    # provision about them: ts_rank_cd without length normalisation favoured long chunks.
    filler = " ".join(
        f"item{n} concerning operation number{n} of the arrangement." for n in range(80)
    )
    long_list = chunk(
        "aia/anx_X/pt_1",
        f"Providers keep records. {filler} Providers report incidents. {filler} "
        "Deployers register in the database. Providers inform users.",
    )
    focused = chunk(
        "aia/art_49/par_1", "Providers shall register high-risk systems in the database."
    )
    build_index(db_conn, [long_list, focused], HashEmbedder())
    retriever = Retriever(db_conn, HashEmbedder())
    hits = retriever.search("Where do providers register?", "en", mode="lexical", k=2).hits
    assert [h.provision_id for h in hits] == ["aia/art_49/par_1", "aia/anx_X/pt_1"]


def test_unknown_mode_rejected(retriever):
    with pytest.raises(ValueError):
        retriever.search("x", "en", mode="semantic")


class ConstantReranker:
    name = "constant"

    def score(self, query: str, texts: list[str]) -> list[float]:
        return [0.25] * len(texts)


def test_relevance_scores_shown_hits_without_reordering(retriever):
    retriever.reranker = ConstantReranker()
    plain = retriever.search("biometric identification", "en", mode="dense", k=4)
    scored = retriever.search("biometric identification", "en", mode="dense", k=4, relevance=True)
    assert [h.chunk_id for h in scored.hits] == [h.chunk_id for h in plain.hits]
    assert [h.rank for h in scored.hits] == [h.rank for h in plain.hits]
    assert all(h.relevance == 0.25 for h in scored.hits)
    assert "relevance" in scored.timings_ms


def test_relevance_off_leaves_none(retriever):
    result = retriever.search("biometric identification", "en", mode="hybrid", k=4)
    assert all(h.relevance is None for h in result.hits)


def test_cosine_filled_and_bounded(retriever):
    result = retriever.search("subliminal techniques", "en", mode="lexical", k=3, relevance=True)
    assert result.hits
    assert all(h.cosine is not None and -1 <= h.cosine <= 1 for h in result.hits)
    assert "cosine" in result.timings_ms


def test_scores_off_keeps_eval_path_unchanged(retriever):
    result = retriever.search("subliminal techniques", "en", mode="lexical", k=3)
    assert all(h.cosine is None for h in result.hits)
    assert set(result.timings_ms) == {"lexical"}


def test_rerank_mode_relevance_is_rerank_score(retriever):
    result = retriever.search("emotion recognition", "en", mode="hybrid_rerank", k=3)
    assert all(h.relevance == h.score for h in result.hits)


def test_has_index(retriever):
    assert retriever.has_index() is True
    retriever.index_model = "hash-64+ctx"
    assert retriever.has_index() is False


def test_hybrid_k_above_candidates_does_not_crash(retriever):
    # The fused list can hold up to twice `candidates` ids; only `candidates` rows were loaded.
    result = retriever.search("biometric identification", "en", mode="hybrid", k=5, candidates=2)
    assert 1 <= len(result.hits) <= 2


def test_hit_carries_the_indexed_passage(retriever):
    """`passage` is the text as indexed: heading chain, parent lead-in, then the text."""
    result = retriever.search("subliminal techniques", "en", mode="lexical", k=3)
    for hit in result.hits:
        assert hit.passage.startswith(hit.heading)
        assert hit.text.strip()[:40] in hit.passage


@pytest.fixture
def referring(db_conn):
    """Article 5 chunks that all refer to Annex III point 8 (administration of justice)."""
    provisions = parse_consolidated(
        (FIXTURES / "cons_art5_en.xhtml").read_bytes(), "aia", "en", "v"
    )
    provisions += parse_consolidated(
        (FIXTURES / "cons_anx3_en.xhtml").read_bytes(), "aia", "en", "v"
    )
    chunks = [
        c.model_copy(update={"cross_refs": ["aia/anx_III/pt_8"]})
        if c.provision_id.startswith("aia/art_5")
        else c
        for c in build_chunks(provisions)
    ]
    embedder = HashEmbedder()
    build_index(db_conn, chunks, embedder)
    return Retriever(db_conn, embedder, OverlapReranker())


def test_expansion_needs_rerank_mode(retriever):
    from navigator.retrieval.expand import Expand

    with pytest.raises(ValueError, match="hybrid_rerank"):
        retriever.search("subliminal techniques", "en", mode="hybrid", expand=Expand())


def test_pinned_expansion_puts_the_referenced_chunk_after_the_top_hit(referring):
    from navigator.retrieval.expand import Expand

    query = "subliminal techniques beyond consciousness"
    plain = referring.search(query, "en", k=3)
    assert "aia/anx_III/pt_8" not in [h.provision_id for h in plain.hits]
    pinned = referring.search(query, "en", k=3, expand=Expand(top=1, placement="pin"))
    assert pinned.hits[0].chunk_id == plain.hits[0].chunk_id
    assert pinned.hits[1].provision_id == "aia/anx_III/pt_8"
    assert [h.rank for h in pinned.hits] == [1, 2, 3]
    assert "expand" in pinned.timings_ms


def test_reranked_expansion_keeps_an_off_topic_reference_out(referring):
    from navigator.retrieval.expand import Expand

    query = "subliminal techniques beyond consciousness"
    result = referring.search(query, "en", k=3, expand=Expand(top=1, placement="rerank"))
    assert "aia/anx_III/pt_8" not in [h.provision_id for h in result.hits]


def test_parent_needs_article_texts(retriever):
    with pytest.raises(ValueError, match="article texts"):
        retriever.search("subliminal techniques", "en", parent=True)


def test_parent_merges_paragraphs_of_one_article(db_conn):
    from navigator.retrieval.parent import ArticleText

    provisions = parse_consolidated(
        (FIXTURES / "cons_art5_en.xhtml").read_bytes(), "aia", "en", "v"
    )
    embedder = HashEmbedder()
    build_index(db_conn, build_chunks(provisions), embedder)
    texts = {("en", "aia/art_5"): ArticleText(heading="AI Act › Article 5", text="All of it.")}
    r = Retriever(db_conn, embedder, OverlapReranker(), articles=texts)
    result = r.search("prohibited practices", "en", k=3, parent=True)
    assert result.hits[0].provision_id == "aia/art_5"
    assert result.hits[0].passage == "AI Act › Article 5\nAll of it."
    assert len(result.hits) == 1  # every chunk is in Article 5
    assert "parent" in result.timings_ms


def test_progress_reports_candidates_then_rerank(retriever):
    seen = []
    result = retriever.search("subliminal techniques", "en", k=8, progress=seen.append)
    assert list(seen[0]) == ["candidates"] and [e["stage"] for e in seen[1:]] == ["rerank"]
    detail = seen[1]["detail"]
    assert detail["reranker"] == "overlap" and 1 <= detail["candidates"] <= 50
    provisional = seen[0]["candidates"]
    assert 1 <= len(provisional) <= 8
    assert all(h.relevance is None for h in provisional)
    assert [h.rank for h in provisional] == list(range(1, len(provisional) + 1))
    assert result.hits  # the reranked list still follows


def test_progress_reports_short_fused_list(retriever):
    seen = []
    retriever.search("subliminal techniques", "en", k=8, candidates=3, progress=seen.append)
    assert len(seen[0]["candidates"]) == 3


def test_progress_is_silent_outside_rerank_mode(retriever):
    seen = []
    retriever.search("subliminal techniques", "en", mode="hybrid", progress=seen.append)
    assert seen == []


def test_progress_reports_the_expansion_step(referring):
    from navigator.retrieval.expand import Expand

    seen = []
    referring.search(
        "subliminal techniques beyond consciousness", "en", k=3,
        expand=Expand(top=1, placement="pin"), progress=seen.append,
    )  # fmt: skip
    assert [e.get("stage") for e in seen[1:]] == ["rerank", "expand"]
    assert seen[-1]["detail"] == {"top": 1, "references": 1}  # Annex III point 8


def _pooled(db_conn, database_url, retriever, max_size=3):
    from navigator.index.db import open_pool

    schema = db_conn.execute("SELECT current_schema()").fetchone()[0]
    db_conn.commit()  # the pool's connections must see the fixture's schema and rows
    pool = open_pool(database_url, max_size=max_size, options=f"-c search_path={schema},public")
    return pool, Retriever(pool, retriever.embedder, retriever.reranker)


def test_a_pool_serves_parallel_searches_like_one_connection(db_conn, database_url, retriever):
    from concurrent.futures import ThreadPoolExecutor

    def ids(q):
        return [h.chunk_id for h in pooled.search(q, "en", k=5).hits]

    queries = ["subliminal techniques", "biometric identification", "emotion recognition"] * 4
    expected = [[h.chunk_id for h in retriever.search(q, "en", k=5).hits] for q in queries]
    pool, pooled = _pooled(db_conn, database_url, retriever)
    try:
        assert pooled.has_index()
        with ThreadPoolExecutor(max_workers=6) as workers:
            assert list(workers.map(ids, queries)) == expected
        assert pool.get_stats()["requests_num"] >= len(queries)
    finally:
        pool.close()


def test_a_pool_replaces_a_connection_the_server_dropped(db_conn, database_url, retriever):
    import time

    pool, pooled = _pooled(db_conn, database_url, retriever, max_size=1)
    try:
        before = [h.chunk_id for h in pooled.search("subliminal techniques", "en", k=3).hits]
        with pool.connection() as conn:
            pid = conn.info.backend_pid
        db_conn.execute("SELECT pg_terminate_backend(%s)", (pid,))
        db_conn.commit()
        for _ in range(40):  # termination is asynchronous
            row = db_conn.execute("SELECT 1 FROM pg_stat_activity WHERE pid = %s", (pid,))
            gone = row.fetchone() is None
            db_conn.commit()
            if gone:
                break
            time.sleep(0.05)
        after = [h.chunk_id for h in pooled.search("subliminal techniques", "en", k=3).hits]
        assert after == before
        with pool.connection() as conn:
            assert conn.info.backend_pid != pid
    finally:
        pool.close()


def test_trace_gives_every_stage(retriever):
    r = retriever.search(
        "biometric identification", "en", mode="hybrid_rerank", k=5, candidates=10, trace=True
    )
    assert set(r.stages) == {"dense", "lexical", "fused", "rerank"}
    assert sorted(r.stages["rerank"]) == sorted(r.stages["fused"])
    assert len(r.stages["dense"]) <= 10 and len(r.stages["fused"]) <= 10
    assert [h.chunk_id for h in r.hits] == r.stages["rerank"][:5]


def test_trace_in_dense_mode_has_only_dense(retriever):
    r = retriever.search("biometric identification", "en", mode="dense", k=3, trace=True)
    assert set(r.stages) == {"dense"}
    assert [h.chunk_id for h in r.hits] == r.stages["dense"][:3]


def test_no_trace_by_default(retriever):
    assert retriever.search("biometric identification", "en", mode="hybrid", k=3).stages is None


@pytest.fixture
def recitals(db_conn):
    """Three recitals that match the question better than two binding provisions."""
    chunks = [
        chunk("aia/rct_1", "Providers register high-risk systems in the EU database."),
        chunk("aia/rct_2", "Providers register systems in the database before use."),
        chunk("aiomni/rct_3", "Providers register systems."),
        chunk("aia/art_49/par_1", "Providers shall register."),
        chunk("aia/art_71/par_1", "The Commission sets up the database."),
    ]
    build_index(db_conn, chunks, HashEmbedder())
    return Retriever(db_conn, HashEmbedder(), OverlapReranker())


QUESTION = "Where do providers register high-risk systems in the database?"


def test_recital_cap_gives_recital_places_to_the_next_chunks(recitals):
    plain = [h.provision_id for h in recitals.search(QUESTION, "en", k=3).hits]
    assert plain == ["aia/rct_1", "aia/rct_2", "aiomni/rct_3"]
    capped = recitals.search(QUESTION, "en", k=3, max_recitals=1).hits
    assert [h.provision_id for h in capped] == ["aia/rct_1", "aia/art_49/par_1", "aia/art_71/par_1"]
    assert [h.rank for h in capped] == [1, 2, 3]


def test_recital_cap_not_reached_changes_nothing(recitals):
    plain = recitals.search(QUESTION, "en", k=3).hits
    assert recitals.search(QUESTION, "en", k=3, max_recitals=3).hits == plain


def test_recital_cap_needs_rerank_mode(recitals):
    with pytest.raises(ValueError, match="hybrid_rerank"):
        recitals.search(QUESTION, "en", mode="hybrid", max_recitals=1)
