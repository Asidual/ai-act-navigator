"""Load chunks into Postgres and embed the ones whose text changed."""

import psycopg

from navigator.corpus.chunk import Chunk
from navigator.index.db import (
    delete_chunks_except,
    missing_embeddings,
    store_embeddings,
    upsert_chunks,
)
from navigator.index.embed import Embedder


def build_index(
    conn: psycopg.Connection,
    chunks: list[Chunk],
    embedder: Embedder,
    batch_size: int = 64,
    upsert: bool = True,
    index_model: str | None = None,
) -> dict[str, int]:
    """Upsert `chunks` (removing chunks no longer present) and embed what is missing.

    With `upsert=False` the chunk table is left as it is and only missing embeddings are
    computed. Embeddings are stored under `index_model` (default: the embedder's name).
    """
    removed = 0
    if upsert:
        upsert_chunks(conn, chunks)
        removed = delete_chunks_except(conn, [c.id for c in chunks])
    model = index_model or embedder.name
    todo = missing_embeddings(conn, model)
    for start in range(0, len(todo), batch_size):
        batch = todo[start : start + batch_size]
        vectors = embedder.embed_documents([text for _, _, text in batch])
        store_embeddings(
            conn,
            model,
            [(cid, sha, vec) for (cid, sha, _), vec in zip(batch, vectors, strict=True)],
        )
    total = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    return {"chunks": total, "embedded": len(todo), "removed": removed}
