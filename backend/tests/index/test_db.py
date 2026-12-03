import numpy as np
import pytest

from navigator.index.build import build_index
from navigator.index.db import (
    as_array,
    export_embeddings,
    has_embeddings,
    import_embeddings,
    missing_embeddings,
    store_embeddings,
    upsert_chunks,
)
from navigator.index.embed import HashEmbedder
from tests.conftest import make_chunk

pytestmark = pytest.mark.db


def count(conn, table: str) -> int:
    return conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def test_upsert_is_idempotent(db_conn):
    chunks = [make_chunk("aia/art_1", "one"), make_chunk("aia/art_2", "two")]
    assert upsert_chunks(db_conn, chunks) == 2
    upsert_chunks(db_conn, chunks)
    assert count(db_conn, "chunks") == 2


def test_tsv_uses_language_config(db_conn):
    upsert_chunks(db_conn, [make_chunk("aia/art_16", "obblighi dei fornitori", lang="it")])
    row = db_conn.execute(
        "SELECT id FROM chunks WHERE tsv @@ to_tsquery('italian', 'obbligo')"
    ).fetchone()
    assert row == ("aia/art_16#it",)


def test_missing_embeddings_after_text_change(db_conn):
    e = HashEmbedder()
    chunk = make_chunk("aia/art_1", "one")
    upsert_chunks(db_conn, [chunk])
    (row,) = missing_embeddings(db_conn, e.name)
    store_embeddings(db_conn, e.name, [(row[0], row[1], e.embed_documents([row[2]])[0])])
    assert missing_embeddings(db_conn, e.name) == []
    upsert_chunks(db_conn, [make_chunk("aia/art_1", "changed")])
    assert [r[0] for r in missing_embeddings(db_conn, e.name)] == ["aia/art_1#en"]


def test_export_import_roundtrip(db_conn, tmp_path):
    e = HashEmbedder()
    upsert_chunks(db_conn, [make_chunk("aia/art_1", "one"), make_chunk("aia/art_2", "two")])
    build_index(db_conn, [], e, upsert=False)
    path = tmp_path / "emb.npz"
    assert export_embeddings(db_conn, e.name, path) == 2
    before = db_conn.execute("SELECT embedding FROM embeddings ORDER BY chunk_id").fetchall()
    db_conn.execute("DELETE FROM embeddings")
    assert import_embeddings(db_conn, e.name, path) == 2
    after = db_conn.execute("SELECT embedding FROM embeddings ORDER BY chunk_id").fetchall()
    assert all(
        np.allclose(as_array(a[0]), as_array(b[0])) for a, b in zip(before, after, strict=True)
    )
    assert missing_embeddings(db_conn, e.name) == []


def test_build_index_embeds_only_missing_and_drops_stale(db_conn):
    e = HashEmbedder()
    first = build_index(
        db_conn, [make_chunk("aia/art_1", "one"), make_chunk("aia/art_2", "two")], e
    )
    assert first == {"chunks": 2, "embedded": 2, "removed": 0}
    second = build_index(db_conn, [make_chunk("aia/art_1", "one")], e)
    assert second == {"chunks": 1, "embedded": 0, "removed": 1}


def test_contextual_embeddings_leave_base_index_fresh(db_conn):
    from navigator.corpus.chunk import with_contexts
    from navigator.index.build import build_contextual_index

    e = HashEmbedder()
    chunks = [make_chunk("aia/art_1", "one"), make_chunk("aia/art_2", "two")]
    build_index(db_conn, chunks, e)
    ctx = with_contexts(chunks, {"aia/art_1#en": "About scope."})
    assert build_contextual_index(db_conn, ctx, e) == {"chunks": 2, "embedded": 2}
    assert missing_embeddings(db_conn, e.name) == []  # base index untouched
    stored = db_conn.execute("SELECT embed_text FROM chunks ORDER BY id").fetchall()
    assert [r[0] for r in stored] == [c.embed_text for c in chunks]
    models = db_conn.execute("SELECT DISTINCT model FROM embeddings ORDER BY 1").fetchall()
    assert [r[0] for r in models] == ["hash-64", "hash-64+ctx"]
    assert build_contextual_index(db_conn, ctx, e)["embedded"] == 0
    changed = with_contexts(chunks, {"aia/art_1#en": "About the scope, revised."})
    assert build_contextual_index(db_conn, changed, e)["embedded"] == 1


def test_has_embeddings(db_conn):
    e = HashEmbedder()
    chunk = make_chunk("aia/art_1", "one")
    upsert_chunks(db_conn, [chunk])
    (row,) = missing_embeddings(db_conn, e.name)
    store_embeddings(db_conn, e.name, [(row[0], row[1], e.embed_documents([row[2]])[0])])
    assert has_embeddings(db_conn, "hash-64") is True
    assert has_embeddings(db_conn, "hash-64+ctx") is False


def test_autocommit_connection_survives_sql_error(database_url):
    import psycopg

    from navigator.index.db import connect

    try:
        conn = connect(database_url, autocommit=True)
    except psycopg.OperationalError as exc:
        pytest.skip(f"Postgres not reachable: {exc}")
    try:
        with pytest.raises(psycopg.errors.UndefinedTable):
            conn.execute("SELECT * FROM table_that_does_not_exist")
        assert conn.execute("SELECT 1").fetchone() == (1,)
    finally:
        conn.close()
