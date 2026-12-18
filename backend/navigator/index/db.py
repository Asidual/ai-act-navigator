"""Postgres access: schema, chunk upserts, embeddings and their export/import."""

import hashlib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

from navigator.corpus.chunk import Chunk

SCHEMA = Path(__file__).with_name("schema.sql")
TS_CONFIG = {"en": "english", "it": "italian"}


def as_array(value) -> np.ndarray:
    """pgvector values come back as numpy arrays or `Vector` objects depending on the driver."""
    if hasattr(value, "to_numpy"):
        value = value.to_numpy()
    return np.asarray(value, dtype=np.float32)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


EMBEDDED = "embedded"
_embedded_server = None  # kept referenced so the embedded server lives as long as the process


def resolve_database_url(url: str) -> str:
    """`embedded` starts (or reuses) a local Postgres 17 + pgvector from the `pgembed` wheel,
    stored in `.pgdata/` at the repository root: no Docker and no system install needed.
    Any other value is a normal Postgres URL (CI service container, docker compose, ...)."""
    global _embedded_server
    if url != EMBEDDED:
        return url
    if _embedded_server is None:
        import pgembed

        from navigator.config import REPO_ROOT

        data_dir = REPO_ROOT / ".pgdata"
        data_dir.mkdir(exist_ok=True)
        _embedded_server = pgembed.get_server(str(data_dir), cleanup_mode="stop")
    return _embedded_server.get_uri()


def connect(url: str, autocommit: bool = False) -> psycopg.Connection:
    conn = psycopg.connect(resolve_database_url(url), connect_timeout=5, autocommit=autocommit)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector SCHEMA public")
    if not autocommit:
        conn.commit()
    register_vector(conn)
    return conn


POOL_APP_NAME = "navigator-api"


def open_pool(url: str, max_size: int = 4, options: str | None = None):
    """A connection pool for the API: every query borrows a connection and gives it back,
    so concurrent requests do not queue behind one connection (and none is held during the
    seconds of reranking), and a connection that broke is replaced instead of failing every
    later request. Autocommit, as the API only reads. `options`: libpq options, such as a
    `-c search_path=...` (the tests use one)."""
    from psycopg_pool import ConnectionPool

    connect(url, autocommit=True).close()  # creates the extension once, before register_vector
    kwargs = {"autocommit": True, "connect_timeout": 5, "application_name": POOL_APP_NAME}
    if options:
        kwargs["options"] = options
    pool = ConnectionPool(
        resolve_database_url(url),
        min_size=1,
        max_size=max_size,
        kwargs=kwargs,
        configure=register_vector,
        check=ConnectionPool.check_connection,
        name="navigator",
        open=False,
    )
    pool.open(wait=True, timeout=30)
    return pool


@contextmanager
def borrow(db) -> Iterator[psycopg.Connection]:
    """A connection from `db`: a pool lends one until the block ends, a connection is itself."""
    if hasattr(db, "getconn"):  # a psycopg_pool pool
        with db.connection() as conn:
            yield conn
    else:
        yield db


def apply_schema(conn: psycopg.Connection) -> None:
    conn.execute(SCHEMA.read_text(encoding="utf-8"))
    conn.commit()


def upsert_chunks(conn: psycopg.Connection, chunks: list[Chunk]) -> int:
    rows = [
        (
            c.id, c.provision_id, c.lang, c.version, c.kind, c.binding, c.sources, c.heading,
            c.text, c.embed_text, sha256(c.embed_text), c.cross_refs, TS_CONFIG[c.lang],
            c.embed_text,
        )
        for c in chunks
    ]  # fmt: skip
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO chunks (id, provision_id, lang, version, kind, binding, sources, heading,
                                text, embed_text, embed_sha256, cross_refs, tsv)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    to_tsvector(%s::regconfig, %s))
            ON CONFLICT (id) DO UPDATE SET
                provision_id = EXCLUDED.provision_id, lang = EXCLUDED.lang,
                version = EXCLUDED.version, kind = EXCLUDED.kind, binding = EXCLUDED.binding,
                sources = EXCLUDED.sources, heading = EXCLUDED.heading, text = EXCLUDED.text,
                embed_text = EXCLUDED.embed_text, embed_sha256 = EXCLUDED.embed_sha256,
                cross_refs = EXCLUDED.cross_refs, tsv = EXCLUDED.tsv
            """,
            rows,
        )
    conn.commit()
    return len(rows)


def delete_chunks_except(conn: psycopg.Connection, keep_ids: list[str]) -> int:
    cur = conn.execute("DELETE FROM chunks WHERE NOT (id = ANY(%s))", (keep_ids,))
    conn.commit()
    return cur.rowcount


def missing_embeddings(conn: psycopg.Connection, model: str) -> list[tuple[str, str, str]]:
    """(chunk id, embed_text sha256, embed_text) for chunks with no up-to-date embedding."""
    return conn.execute(
        """
        SELECT c.id, c.embed_sha256, c.embed_text
        FROM chunks c
        LEFT JOIN embeddings e ON e.chunk_id = c.id AND e.model = %s
        WHERE e.chunk_id IS NULL OR e.text_sha256 <> c.embed_sha256
        ORDER BY c.id
        """,
        (model,),
    ).fetchall()


def has_embeddings(conn: psycopg.Connection, model: str) -> bool:
    """True if the index `model` (e.g. `e5-base+ctx`) holds at least one embedding."""
    row = conn.execute("SELECT EXISTS (SELECT 1 FROM embeddings WHERE model = %s)", (model,))
    return bool(row.fetchone()[0])


def store_embeddings(
    conn: psycopg.Connection, model: str, rows: list[tuple[str, str, np.ndarray]]
) -> None:
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO embeddings (chunk_id, model, text_sha256, embedding)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (chunk_id, model) DO UPDATE SET
                text_sha256 = EXCLUDED.text_sha256, embedding = EXCLUDED.embedding
            """,
            [(cid, model, sha, np.asarray(vec, dtype=np.float32)) for cid, sha, vec in rows],
        )
    conn.commit()


def export_embeddings(conn: psycopg.Connection, model: str, path: Path) -> int:
    rows = conn.execute(
        "SELECT chunk_id, text_sha256, embedding FROM embeddings WHERE model = %s "
        "ORDER BY chunk_id",
        (model,),
    ).fetchall()
    if not rows:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        ids=np.array([r[0] for r in rows]),
        shas=np.array([r[1] for r in rows]),
        vectors=np.stack([as_array(r[2]) for r in rows]),
    )
    return len(rows)


def import_embeddings(conn: psycopg.Connection, model: str, path: Path) -> int:
    """Load embeddings exported by `export_embeddings`; rows for unknown chunks are skipped."""
    data = np.load(path)
    known = {r[0] for r in conn.execute("SELECT id FROM chunks").fetchall()}
    rows = [
        (str(cid), str(sha), vec)
        for cid, sha, vec in zip(data["ids"], data["shas"], data["vectors"], strict=True)
        if str(cid) in known
    ]
    store_embeddings(conn, model, rows)
    return len(rows)
