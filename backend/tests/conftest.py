import os
import uuid

import pytest

from navigator.corpus.chunk import Chunk


def make_chunk(pid: str, text: str, lang: str = "en", **extra) -> Chunk:
    heading = f"AI Act › {pid}"
    fields = dict(
        id=f"{pid}#{lang}",
        provision_id=pid,
        lang=lang,
        version="2026-07-27",
        kind="article",
        binding=True,
        sources=["32024R1689"],
        heading=heading,
        text=text,
        embed_text=f"{heading}\n{text}",
        cross_refs=[],
    )
    fields.update(extra)
    return Chunk(**fields)


@pytest.fixture(scope="session")
def database_url() -> str:
    return os.environ.get("DATABASE_URL", "embedded")


@pytest.fixture
def db_conn(database_url):
    """A connection whose search_path is a fresh, throw-away schema with the app schema applied."""
    import psycopg

    from navigator.index.db import apply_schema, connect

    try:
        conn = connect(database_url)
    except psycopg.OperationalError as exc:
        pytest.skip(f"Postgres not reachable: {exc}")
    schema = f"test_{uuid.uuid4().hex[:8]}"
    conn.execute(f"CREATE SCHEMA {schema}")
    conn.execute(f"SET search_path TO {schema}, public")
    apply_schema(conn)
    try:
        yield conn
    finally:
        conn.rollback()
        conn.execute(f"DROP SCHEMA {schema} CASCADE")
        conn.commit()
        conn.close()


@pytest.fixture(autouse=True)
def _no_trace_log_from_the_shell(monkeypatch):
    """A `TRACE_LOG` left in the shell (docs/SETUP.md) must not send test answers to it."""
    monkeypatch.delenv("TRACE_LOG", raising=False)
    # nor the answer-context settings a dev run sets in the same shell
    monkeypatch.delenv("ANSWER_PASSAGES", raising=False)
    monkeypatch.delenv("SEARCH_MAX_RECITALS", raising=False)
