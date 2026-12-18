"""What the running system is made of, for the Architecture tab of the demo.

`GET /v1/system`: corpus, index, models and settings, read live (database counts, the
manifest, Ollama's loaded models), never typed by hand. `GET /v1/provision/{id}`: one
provision as it is stored, chunk by chunk. `GET /v1/demo/scenarios`: the curated demo
questions (`demo/scenarios.json`).
"""

import json
import re
from typing import Literal

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query

from navigator.answer.trace import FAULTS
from navigator.config import REPO_ROOT, Settings, get_settings
from navigator.index.db import as_array

router = APIRouter(prefix="/v1", tags=["system"])

SCENARIOS_FILE = REPO_ROOT / "demo" / "scenarios.json"
PASSAGES = 8  # passages the answer graph gives the model (`build_answer_graph(k=8)`)
CANDIDATES = 50  # fused candidates reranked (`AskRequest.candidates` default)
_LEXEME = re.compile(r"'((?:[^']|'')+)'")


def get_conn():
    """A connection borrowed from the API's pool for the length of the request."""
    from navigator.api.routes_search import _LOAD_LOCK, _shared
    from navigator.index.db import borrow

    with _LOAD_LOCK:
        pool = _shared()[1]
    with borrow(pool) as conn:
        yield conn


def corpus_counts(conn) -> list[dict]:
    rows = conn.execute(
        """
        SELECT lang, kind, count(*), count(DISTINCT provision_id)
        FROM chunks GROUP BY lang, kind ORDER BY lang, kind
        """
    ).fetchall()
    return [{"lang": r[0], "kind": r[1], "chunks": r[2], "provisions": r[3]} for r in rows]


def index_facts(conn) -> dict:
    models = conn.execute(
        """
        SELECT model, count(*), max(vector_dims(embedding))
        FROM embeddings GROUP BY model ORDER BY model
        """
    ).fetchall()
    sizes = conn.execute(
        "SELECT pg_total_relation_size('chunks'), pg_total_relation_size('embeddings')"
    ).fetchone()
    return {
        "embeddings": [{"model": m, "vectors": n, "dimensions": d} for m, n, d in models],
        "table_bytes": {"chunks": sizes[0], "embeddings": sizes[1]},
        "vector_search": "exact (sequential scan, cosine distance)",
        "lexical_search": "Postgres full text, ts_rank normalised by length",
    }


def manifest_acts(settings: Settings) -> list[dict]:
    path = settings.corpus_dir / "manifest.json"
    if not path.exists():
        return []
    return [
        {
            "key": e.get("key"),
            "celex": e.get("celex"),
            "lang": e.get("lang"),
            "sha256": str(e.get("sha256", ""))[:12],
            "fetched_at": e.get("fetched_at"),
        }
        for e in json.loads(path.read_text(encoding="utf-8"))
    ]


def model_facts(settings: Settings) -> dict:
    from navigator.answer.ollama import loaded_models, ollama_name

    loaded = loaded_models()

    def state(model: str) -> bool | None:
        return None if loaded is None else ollama_name(model) in loaded

    return {
        "embedder": settings.embedder,
        "reranker": settings.reranker,
        "answer_model": settings.answer_model,
        "judge_model": settings.judge_model,
        "ollama": None if loaded is None else {"loaded": loaded},
        "answer_model_loaded": state(settings.answer_model),
    }


def system_facts(conn, settings: Settings) -> dict:
    return {
        "corpus": {"acts": manifest_acts(settings), "counts": corpus_counts(conn)},
        "index": {
            **index_facts(conn),
            "database": "embedded" if settings.database_url == "embedded" else "postgres",
        },
        "models": model_facts(settings),
        "settings": {
            "candidates": CANDIDATES,
            "passages": PASSAGES,
            "search_expand": settings.search_expand,
            "search_expand_langs": settings.search_expand_langs,
            "answer_grade": settings.answer_grade,
            "answer_threshold": settings.answer_threshold,
        },
        "demo": {
            "faults": settings.demo_faults,
            "keys": list(FAULTS) if settings.demo_faults else [],
        },
    }


@router.get("/system")
def system(conn=Depends(get_conn), settings: Settings = Depends(get_settings)) -> dict:
    return system_facts(conn, settings)


def _natural(chunk_id: str) -> list:
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", chunk_id)]


def provision_chunks(conn, provision_id: str, lang: str, model: str) -> list[dict]:
    rows = conn.execute(
        """
        SELECT c.id, c.provision_id, c.kind, c.version, c.binding, c.sources, c.heading,
               c.text, c.embed_text, c.embed_sha256, c.cross_refs, c.tsv::text, e.embedding
        FROM chunks c LEFT JOIN embeddings e ON e.chunk_id = c.id AND e.model = %s
        WHERE c.lang = %s AND (c.provision_id = %s OR starts_with(c.provision_id, %s))
        """,
        (model, lang, provision_id, provision_id.rstrip("/") + "/"),
    ).fetchall()
    out = []
    for r in sorted(rows, key=lambda r: _natural(r[0]))[:40]:
        vec = None if r[12] is None else as_array(r[12])
        out.append(
            {
                "chunk_id": r[0],
                "provision_id": r[1],
                "kind": r[2],
                "version": r[3],
                "binding": r[4],
                "sources": r[5],
                "heading": r[6],
                "text": r[7],
                "embed_text": r[8],
                "embed_sha256": r[9][:12],
                "cross_refs": r[10],
                "lexemes": [m.replace("''", "'") for m in _LEXEME.findall(r[11])][:30],
                "embedding": None
                if vec is None
                else {
                    "model": model,
                    "dimensions": int(vec.shape[0]),
                    "first": [round(float(x), 4) for x in vec[:8]],
                    "norm": round(float(np.linalg.norm(vec)), 4),
                },
            }
        )
    return out


@router.get("/provision/{provision_id:path}")
def provision(
    provision_id: str,
    lang: Literal["en", "it"] = Query("en"),
    conn=Depends(get_conn),
    settings: Settings = Depends(get_settings),
) -> dict:
    chunks = provision_chunks(conn, provision_id, lang, settings.embedder)
    if not chunks:
        raise HTTPException(404, f"No provision '{provision_id}' in {lang}.")
    return {"provision_id": provision_id, "lang": lang, "chunks": chunks}


@router.get("/demo/scenarios")
def scenarios() -> list[dict]:
    if not SCENARIOS_FILE.exists():
        return []
    return json.loads(SCENARIOS_FILE.read_text(encoding="utf-8"))
