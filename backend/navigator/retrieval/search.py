"""Hybrid retrieval: dense (pgvector) + lexical (Postgres full text), RRF fusion, reranking."""

import time
from collections.abc import Callable
from typing import Literal, get_args

import numpy as np
import psycopg
from pydantic import BaseModel

from navigator.index.db import TS_CONFIG, borrow, has_embeddings
from navigator.index.embed import Embedder
from navigator.retrieval.compose import cap_recitals
from navigator.retrieval.expand import (
    Expand,
    added_chunks,
    ancestors,
    like_below,
    pick_for_ref,
    pin,
)
from navigator.retrieval.parent import ArticleText, merge_parents
from navigator.retrieval.rerank import Reranker

Mode = Literal["dense", "lexical", "hybrid", "hybrid_rerank"]
MODES: tuple[str, ...] = get_args(Mode)


class Hit(BaseModel):
    chunk_id: str
    provision_id: str
    heading: str
    text: str
    passage: str = ""  # the text as indexed: heading chain, parent lead-in, then the text
    score: float
    rank: int
    relevance: float | None = None  # cross-encoder score of question vs chunk, 0-1
    cosine: float | None = None  # raw embedding similarity in the searched index


class SearchResult(BaseModel):
    hits: list[Hit]
    timings_ms: dict[str, float]
    # With `trace`: chunk ids in rank order per stage the mode computes ("dense", "lexical",
    # "fused": the top `candidates` after fusion, "rerank": those candidates reranked,
    # before any expansion). None otherwise.
    stages: dict[str, list[str]] | None = None


def dense_search(
    conn: psycopg.Connection, qvec: np.ndarray, model: str, lang: str, k: int
) -> list[str]:
    rows = conn.execute(
        """
        SELECT c.id FROM embeddings e JOIN chunks c ON c.id = e.chunk_id
        WHERE e.model = %s AND c.lang = %s
        ORDER BY e.embedding <=> %s, c.id
        LIMIT %s
        """,
        (model, lang, np.asarray(qvec, dtype=np.float32), k),
    ).fetchall()
    return [r[0] for r in rows]


def lexical_search(conn: psycopg.Connection, query: str, lang: str, k: int) -> list[str]:
    """Full-text search with the language's stemmer. Terms are OR-ed, because
    natural-language questions rarely contain only words found in one provision.

    Ranked by term frequency divided by 1 + log(chunk length) (`ts_rank` with normalisation
    1). Unnormalised `ts_rank_cd` favoured long list chunks that mention the query's words in
    passing; on the dev split this change took lexical recall@5 from 0.14 to 0.49 (BM25 scored
    about the same and needs an in-memory index)."""
    rows = conn.execute(
        """
        WITH q AS (
            SELECT replace(plainto_tsquery(%s::regconfig, %s)::text, '&', '|')::tsquery AS query
        )
        SELECT c.id FROM chunks c, q
        WHERE c.lang = %s AND q.query <> ''::tsquery AND c.tsv @@ q.query
        ORDER BY ts_rank(c.tsv, q.query, 1) DESC, c.id
        LIMIT %s
        """,
        (TS_CONFIG[lang], query, lang, k),
    ).fetchall()
    return [r[0] for r in rows]


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal rank fusion: score = sum of 1 / (k + rank), ranks from 1.
    Ties keep the order of first appearance."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + rank)
    order: dict[str, int] = {}
    for ranking in rankings:
        for doc in ranking:
            order.setdefault(doc, len(order))
    return sorted(scores.items(), key=lambda item: (-item[1], order[item[0]]))


class Retriever:
    def __init__(
        self,
        conn: psycopg.Connection,
        embedder: Embedder,
        reranker: Reranker | None = None,
        index_model: str | None = None,
        articles: dict[tuple[str, str], ArticleText] | None = None,
    ):
        """`conn`: a connection, or a `psycopg_pool` pool (the API), from which every query
        borrows one. `articles`: whole texts of short articles (`parent.article_texts`), needed
        only by `search(..., parent=True)`."""
        self.conn = conn
        self.embedder = embedder
        self.reranker = reranker
        self.index_model = index_model or embedder.name
        self.articles = articles

    def has_index(self) -> bool:
        with borrow(self.conn) as conn:
            return has_embeddings(conn, self.index_model)

    def search(
        self,
        query: str,
        lang: str,
        mode: str = "hybrid_rerank",
        k: int = 8,
        candidates: int = 50,
        relevance: bool = False,
        expand: Expand | None = None,
        parent: bool = False,
        progress: Callable[[dict], None] | None = None,
        trace: bool = False,
        max_recitals: int | None = None,
    ) -> SearchResult:
        """Rank chunks for `query`. With `relevance`, the `k` shown hits also get their raw
        `cosine` in this index and, when a reranker exists, a cross-encoder `relevance`;
        neither reorders them. In `hybrid_rerank` the rerank score is the relevance anyway.
        The CrossEncoder applies a sigmoid for a single-label model such as
        bge-reranker-v2-m3, so relevance is 0-1. Without the flag (eval runs), nothing
        beyond the ranking is computed.

        `expand` follows the cross-references of the top hits after the rerank (see
        `retrieval/expand.py`); it needs `hybrid_rerank`. `parent` merges hits of one short
        article into the article, last (see `retrieval/parent.py`).

        `progress`, in `hybrid_rerank` only, is told what happens before the slow steps:
        `{"candidates": hits}` (the fused top `k`, provisional: no relevance) and
        `{"stage": "rerank", "detail": {"candidates", "reranker"}}` right after fusion
        (how many fused candidates the cross-encoder scores, and which one),
        `{"stage": "expand", "detail": {"top", "references"}}` before the expansion looks
        the references up (hits followed, distinct references they hold).

        `trace` returns the ranked chunk ids of every stage in `SearchResult.stages` (eval
        runs with `--stages`), at no extra cost.

        `max_recitals` caps the recital chunks among the `k` shown, after the expansion (see
        `retrieval/compose.py`); it needs `hybrid_rerank`."""
        if parent and self.articles is None:
            raise ValueError("parent merging needs article texts (Retriever(articles=...))")
        if mode not in MODES:
            raise ValueError(f"unknown mode {mode!r}; expected one of {MODES}")
        if expand is not None and mode != "hybrid_rerank":
            raise ValueError("expansion needs mode 'hybrid_rerank'")
        if max_recitals is not None and mode != "hybrid_rerank":
            raise ValueError("the recital cap needs mode 'hybrid_rerank'")
        if max_recitals is not None and max_recitals < 0:
            raise ValueError("max_recitals must be 0 or more")
        if mode == "hybrid_rerank" and self.reranker is None:
            raise ValueError("mode 'hybrid_rerank' needs a reranker")
        timings: dict[str, float] = {}

        def timed(key, fn, *args):
            start = time.perf_counter()
            value = fn(*args)
            timings[key] = (time.perf_counter() - start) * 1000
            return value

        rankings: list[list[str]] = []
        stages: dict[str, list[str]] = {}
        qvec = None
        if mode != "lexical":
            qvec = timed("embed", self.embedder.embed_query, query)
            with borrow(self.conn) as conn:
                rankings.append(
                    timed("dense", dense_search, conn, qvec, self.index_model, lang, candidates)
                )
            stages["dense"] = rankings[-1]
        if mode != "dense":
            with borrow(self.conn) as conn:
                rankings.append(timed("lexical", lexical_search, conn, query, lang, candidates))
            stages["lexical"] = rankings[-1]
        if mode.startswith("hybrid"):
            scored = timed("fuse", rrf_fuse, rankings)
            stages["fused"] = [doc for doc, _ in scored[:candidates]]
        else:
            scored = [(doc, 1.0 / rank) for rank, doc in enumerate(rankings[0], start=1)]
        rows = self._rows([doc for doc, _ in scored[:candidates]])
        if mode == "hybrid_rerank":
            ids = [doc for doc, _ in scored[:candidates]]
            if progress is not None:
                fused = [
                    Hit(chunk_id=doc, provision_id=rows[doc][0], heading=rows[doc][1],
                        text=rows[doc][3], passage=rows[doc][2], score=float(score), rank=rank)
                    for rank, (doc, score) in enumerate(scored[: min(k, candidates)], 1)
                ]  # fmt: skip
                progress({"candidates": fused})
                detail = {"candidates": len(ids), "reranker": self.reranker.name}
                progress({"stage": "rerank", "detail": detail})
            texts = [rows[i][2] for i in ids]
            scores = timed("rerank", self.reranker.score, query, texts)
            scored = sorted(zip(ids, scores, strict=True), key=lambda x: -x[1])
            stages["rerank"] = [doc for doc, _ in scored]
            if expand is not None:
                start = time.perf_counter()
                scored = self._expand(query, lang, scored, rows, expand, k, progress)
                timings["expand"] = (time.perf_counter() - start) * 1000
            if max_recitals is not None:
                provision = {doc: rows[doc][0] for doc, _ in scored}
                scored = cap_recitals(scored, provision, k, max_recitals)
            shown = scored[:k]
        else:
            shown = scored[: min(k, candidates)]  # rows were loaded for the top `candidates`
        relevances: list[float | None] = [None] * len(shown)
        if mode == "hybrid_rerank":
            relevances = [float(score) for _, score in shown]
        elif relevance and self.reranker is not None and shown:
            texts = [rows[doc][2] for doc, _ in shown]
            relevances = timed("relevance", self.reranker.score, query, texts)
        cosines: dict[str, float] = {}
        if relevance and shown:
            cosines = timed("cosine", self._cosines, [doc for doc, _ in shown], query, qvec)
        hits = [
            Hit(
                chunk_id=doc,
                provision_id=rows[doc][0],
                heading=rows[doc][1],
                text=rows[doc][3],
                passage=rows[doc][2],
                score=float(score),
                rank=rank,
                relevance=rel,
                cosine=cosines.get(doc),
            )
            for rank, ((doc, score), rel) in enumerate(zip(shown, relevances, strict=True), 1)
        ]
        if parent:
            start = time.perf_counter()
            later = [
                Hit(
                    chunk_id=doc, provision_id=rows[doc][0], heading=rows[doc][1],
                    text=rows[doc][3], passage=rows[doc][2], score=float(score),
                    rank=len(hits) + i, relevance=float(score) if mode == "hybrid_rerank" else None,
                )
                for i, (doc, score) in enumerate(scored[len(shown) :], 1)
                if doc in rows
            ]  # fmt: skip
            hits = merge_parents(hits + later, self.articles, lang, k)
            timings["parent"] = (time.perf_counter() - start) * 1000
        return SearchResult(
            hits=hits,
            timings_ms={key: round(v, 2) for key, v in timings.items()},
            stages=stages if trace else None,
        )

    def _expand(
        self,
        query: str,
        lang: str,
        scored: list[tuple[str, float]],
        rows: dict[str, tuple],
        expand: Expand,
        k: int,
        progress: Callable[[dict], None] | None = None,
    ) -> list[tuple[str, float]]:
        """The reranked list with the chunks the top hits refer to (rows of the added
        chunks are loaded into `rows`)."""
        sources = [(doc, rows[doc][4]) for doc, _ in scored[: expand.top]]
        refs = sorted({r for _, rs in sources for r in rs})
        if progress is not None:
            progress({"stage": "expand", "detail": {"top": len(sources), "references": len(refs)}})
        if not refs:
            return scored
        with borrow(self.conn) as conn:
            found = conn.execute(
                "SELECT id, provision_id FROM chunks WHERE lang = %s"
                " AND (provision_id = ANY(%s) OR provision_id LIKE ANY(%s))",
                (
                    lang,
                    sorted({a for r in refs for a in [r, *ancestors(r)]}),
                    [like_below(r) for r in refs],
                ),
            ).fetchall()
        resolved = {r: pick_for_ref(r, found) for r in refs}
        score = dict(scored)
        exclude = set(score) if expand.placement == "rerank" else set()
        added = added_chunks(sources, resolved.get, exclude, expand.max_added)
        new = sorted({c for _, c in added} - set(score))
        rows.update(self._rows(new))
        if new:
            score.update(
                zip(new, self.reranker.score(query, [rows[c][2] for c in new]), strict=True)
            )
        if expand.placement == "rerank":
            return sorted(score.items(), key=lambda x: -x[1])
        best: dict[str, str] = {}
        for source, chunk in added:
            if source not in best or score[chunk] > score[best[source]]:
                best[source] = chunk
        order = pin([doc for doc, _ in scored], best, expand.top, max(k, len(scored)))
        return [(doc, score[doc]) for doc in order]

    def _cosines(self, ids: list[str], query: str, qvec: np.ndarray | None) -> dict[str, float]:
        if qvec is None:
            qvec = self.embedder.embed_query(query)
        with borrow(self.conn) as conn:
            rows = conn.execute(
                "SELECT chunk_id, 1 - (embedding <=> %s) FROM embeddings"
                " WHERE model = %s AND chunk_id = ANY(%s)",
                (np.asarray(qvec, dtype=np.float32), self.index_model, ids),
            ).fetchall()
        return {r[0]: float(r[1]) for r in rows}

    def _rows(self, ids: list[str]) -> dict[str, tuple[str, str, str, str, list[str]]]:
        """id -> (provision id, heading, embedded text, text, cross-references)."""
        if not ids:
            return {}
        with borrow(self.conn) as conn:
            rows = conn.execute(
                "SELECT id, provision_id, heading, embed_text, text, cross_refs FROM chunks"
                " WHERE id = ANY(%s)",
                (ids,),
            ).fetchall()
        return {r[0]: (r[1], r[2], r[3], r[4], list(r[5])) for r in rows}
