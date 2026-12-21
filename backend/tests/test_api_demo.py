"""The interview demo: faults on /v1/ask, scenarios, and /v1/system with a stub database."""

import json

import pytest
from fastapi.testclient import TestClient

from navigator.answer import ollama
from navigator.answer.trace import Usage
from navigator.api.main import app
from navigator.api.routes_ask import (
    get_complete,
    get_demo_faults,
    get_grading,
    get_search_options,
    get_threshold,
)
from navigator.api.routes_search import get_retriever
from navigator.api.routes_system import SCENARIOS_FILE, get_conn
from navigator.config import Settings, get_settings
from tests.test_api_ask import StubRetriever, events


class Scripted:
    """One scripted answer per call, then a usage report."""

    def __init__(self, *answers: str):
        self.answers = list(answers)
        self.calls = 0

    def __call__(self, prompt: str):
        text = self.answers[min(self.calls, len(self.answers) - 1)]
        self.calls += 1
        yield text
        yield Usage(model="gemma4:26b", prompt_tokens=2000, completion_tokens=40, cold=False)


@pytest.fixture
def demo():
    def setup(enabled: bool, *answers: str):
        model = Scripted(*answers)
        app.dependency_overrides[get_retriever] = lambda: StubRetriever()
        app.dependency_overrides[get_threshold] = lambda: 0.1
        app.dependency_overrides[get_grading] = lambda: {"grader": None, "partial": True}
        app.dependency_overrides[get_search_options] = lambda: lambda lang: {}
        app.dependency_overrides[get_complete] = lambda: model
        app.dependency_overrides[get_demo_faults] = lambda: enabled
        return TestClient(app), model

    yield setup
    app.dependency_overrides.clear()


def ask(client, **body):
    return client.post("/v1/ask", json={"question": "Who?", "lang": "en", **body})


def test_faults_are_refused_outside_demo_mode(demo):
    client, _ = demo(False, "A [1].")
    response = ask(client, faults=["bad_citation"])
    assert response.status_code == 400
    assert "demo mode" in response.json()["detail"]


def test_unknown_fault_is_a_validation_error(demo):
    client, _ = demo(True, "A [1].")
    assert ask(client, faults=["melt_cpu"]).status_code == 422


def test_bad_citation_is_caught_and_rewritten(demo):
    client, model = demo(True, "A [1].", "B [2].")
    got = events(ask(client, faults=["bad_citation"]).text)
    names = [n for n, _ in got]
    assert "retry" in names
    retry = dict(got)["retry"]
    assert retry["problems"] == ["unknown passage [99]"]
    final = got[-1][1]
    assert final["answer"] == "B [2]." and final["retried"] is True
    assert final["faults"] == ["bad_citation"]
    assert [d["kind"] for d in final["diagnostics"]][:2] == ["fault", "citation_retry"]
    assert [c["node"] for c in final["calls"]] == ["generate", "generate_2"]
    assert final["calls"][0]["prompt_tokens"] == 2000
    assert model.calls == 2


def test_clean_answer_has_calls_and_no_fault(demo):
    client, _ = demo(True, "A [1].")
    final = events(ask(client).text)[-1][1]
    assert final["faults"] == []
    assert final["calls"][0]["completion_tokens"] == 40
    assert final["calls"][0]["cold"] is False
    assert all(d["kind"] != "fault" for d in final["diagnostics"])


def test_no_rerank_searches_in_fused_order(demo, monkeypatch):
    modes = []
    original = StubRetriever.search

    def spy(self, query, lang, mode="hybrid_rerank", **kwargs):
        modes.append(mode)
        return original(self, query, lang, mode=mode, **kwargs)

    monkeypatch.setattr(StubRetriever, "search", spy)
    client, _ = demo(True, "A [1].")
    final = events(ask(client, faults=["no_rerank"]).text)[-1][1]
    assert modes == ["hybrid"]
    assert "no_rerank" in [d["kind"] for d in final["diagnostics"]]


def test_cold_model_refused_when_ollama_does_not_unload(demo, monkeypatch):
    monkeypatch.setattr(ollama, "unload", lambda model, base=None: False)
    client, _ = demo(True, "A [1].")
    assert ask(client, faults=["cold_model"]).status_code == 503


def test_cold_model_unloads_before_answering(demo, monkeypatch):
    unloaded = []
    monkeypatch.setattr(ollama, "unload", lambda model, base=None: unloaded.append(model) or True)
    client, _ = demo(True, "A [1].")
    ask(client, faults=["cold_model"])
    assert unloaded == ["ollama_chat/gemma4:26b"]


def test_model_down_ends_with_the_error_event(demo, monkeypatch):
    import litellm

    def refuse(**kwargs):
        raise litellm.APIConnectionError(
            message="connection refused", llm_provider="ollama", model="gemma4:26b"
        )

    monkeypatch.setattr(litellm, "completion", refuse)
    client, _ = demo(True, "A [1].")
    name, data = events(ask(client, faults=["model_down"]).text)[-1]
    assert name == "error"
    assert "ollama serve" in data["detail"]


def test_scenarios_file_is_valid_and_uses_known_faults():
    from navigator.answer.trace import FAULTS

    scenarios = json.loads(SCENARIOS_FILE.read_text(encoding="utf-8"))
    assert len({s["id"] for s in scenarios}) == len(scenarios) >= 6
    for s in scenarios:
        assert s["lang"] in ("en", "it") and s["question"] and s["watch"] and s["source"]
        assert set(s["faults"]) <= set(FAULTS)
        assert "test" not in s["source"].split("(")[0]  # never from the test split
    client = TestClient(app)
    assert client.get("/v1/demo/scenarios").json() == scenarios


class StubConn:
    """Answers the three SQL queries of /v1/system."""

    def execute(self, sql, params=None):
        if "FROM chunks GROUP BY" in sql:
            rows = [("en", "article", 833, 700), ("it", "article", 835, 700)]
        elif "FROM embeddings GROUP BY" in sql:
            rows = [("e5-base", 2583, 768)]
        else:
            rows = [(1_000_000, 9_000_000)]
        return type("R", (), {"fetchall": lambda self: rows, "fetchone": lambda self: rows[0]})()


def test_system_reports_live_facts(monkeypatch):
    monkeypatch.setattr(ollama, "loaded_models", lambda base=None: ["gemma4:26b"])
    app.dependency_overrides[get_conn] = lambda: StubConn()
    app.dependency_overrides[get_settings] = lambda: Settings(demo_faults=True)
    try:
        facts = TestClient(app).get("/v1/system").json()
    finally:
        app.dependency_overrides.clear()
    assert facts["index"]["embeddings"] == [
        {"model": "e5-base", "vectors": 2583, "dimensions": 768}
    ]
    assert facts["corpus"]["counts"][0] == {
        "lang": "en", "kind": "article", "chunks": 833, "provisions": 700
    }  # fmt: skip
    assert facts["corpus"]["acts"]  # from corpus/manifest.json
    assert facts["models"]["answer_model_loaded"] is True
    assert facts["demo"] == {"faults": True, "keys": list(facts["demo"]["keys"])}
    assert "bad_citation" in facts["demo"]["keys"]


def test_system_reports_the_answer_context_settings(monkeypatch):
    monkeypatch.setattr(ollama, "loaded_models", lambda base=None: [])
    app.dependency_overrides[get_conn] = lambda: StubConn()
    app.dependency_overrides[get_settings] = lambda: Settings(
        answer_passages=12, search_max_recitals=2
    )
    try:
        settings = TestClient(app).get("/v1/system").json()["settings"]
    finally:
        app.dependency_overrides.clear()
    assert (settings["passages"], settings["search_max_recitals"]) == (12, 2)


def test_provision_shows_stored_chunks_with_a_pgvector_value():
    from pgvector import Vector

    row = (
        "aia/art_50/par_1#en", "aia/art_50/par_1", "article", "2026-07-27", True,
        ["32024R1689"], "AI Act › Article 50", "Providers shall ensure…", "heading\ntext",
        "abcdef0123456789", ["aia/art_3/pt_1"], "'provid':1 'ensur':3", Vector([0.6, 0.8]),
    )  # fmt: skip

    class Conn:
        def execute(self, sql, params=None):
            return type("R", (), {"fetchall": lambda self: [row]})()

    app.dependency_overrides[get_conn] = lambda: Conn()
    try:
        response = TestClient(app).get("/v1/provision/aia/art_50?lang=en")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    chunk = response.json()["chunks"][0]
    assert chunk["embedding"] == {"model": "e5-base", "dimensions": 2, "first": [0.6, 0.8],
                                  "norm": 1.0}  # fmt: skip
    assert chunk["lexemes"] == ["provid", "ensur"]
