"""Start-up preload: what it loads, that it never raises, and that it can be turned off."""

import threading

import httpx
from fastapi.testclient import TestClient

from navigator.answer import ollama
from navigator.answer.llm import NUM_CTX
from navigator.api import preload, routes_search
from navigator.api.main import app
from navigator.config import Settings


class Embedder:
    def __init__(self, calls):
        self.calls = calls

    def embed_query(self, text):
        self.calls.append("embed")


class Reranker:
    def __init__(self, calls):
        self.calls = calls

    def score(self, query, texts):
        self.calls.append("rerank")
        return [0.0]


class Retriever:
    def __init__(self, calls):
        self.embedder, self.reranker = Embedder(calls), Reranker(calls)


def settings(**values):
    return lambda: Settings(answer_model="ollama_chat/gemma4:26b", **values)


def test_preload_warms_the_search_then_loads_the_answer_model(monkeypatch):
    calls = []
    monkeypatch.setattr(routes_search, "get_retriever", lambda contextual: Retriever(calls))
    monkeypatch.setattr("navigator.config.get_settings", settings(answer_keep_alive="30m"))
    monkeypatch.setattr(
        ollama,
        "load",
        lambda model, keep, options: calls.append(("load", model, keep, options)) or True,
    )
    done = preload.preload()
    loaded = ("load", "ollama_chat/gemma4:26b", "30m", {"num_ctx": NUM_CTX})
    assert calls == ["embed", "rerank", loaded]
    assert done["answer_model"] is True and "search_s" in done


def test_preload_never_raises(monkeypatch):
    calls = []

    def broken(contextual):
        raise RuntimeError("no database")

    monkeypatch.setattr(routes_search, "get_retriever", broken)
    monkeypatch.setattr("navigator.config.get_settings", settings())
    monkeypatch.setattr(ollama, "load", lambda model, keep, options: calls.append("load") or False)
    done = preload.preload()
    assert calls == ["load"] and done == {"answer_model": False}


def run_app(monkeypatch, enabled: bool) -> bool:
    started = threading.Event()
    monkeypatch.setattr("navigator.config.get_settings", settings(api_preload=enabled))
    monkeypatch.setattr(preload, "preload", lambda: started.set())
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
    return started.wait(timeout=2 if enabled else 0.2)


def test_the_api_starts_the_preload_unless_turned_off(monkeypatch):
    assert run_app(monkeypatch, enabled=True) is True
    assert run_app(monkeypatch, enabled=False) is False


def test_load_asks_ollama_with_the_keep_alive(monkeypatch):
    seen = {}

    class Client:
        def post(self, url, json, timeout):
            seen.update(url=url, json=json, timeout=timeout)
            return httpx.Response(200)

    monkeypatch.setattr(ollama, "_http", lambda: Client())
    assert ollama.load("ollama_chat/gemma4:26b", "30m", options={"num_ctx": 8192}) is True
    assert seen["json"] == {
        "model": "gemma4:26b",
        "keep_alive": "30m",
        "options": {"num_ctx": 8192},
    }
    assert seen["url"].endswith("/api/generate") and seen["timeout"] >= 60


def test_load_reports_ollama_down(monkeypatch):
    class Client:
        def post(self, url, json, timeout):
            raise httpx.ConnectError("refused")

    monkeypatch.setattr(ollama, "_http", lambda: Client())
    assert ollama.load("ollama_chat/gemma4:26b") is False
