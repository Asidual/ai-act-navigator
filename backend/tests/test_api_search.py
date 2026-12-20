from fastapi.testclient import TestClient

from navigator.api.main import app
from navigator.api.routes_search import get_retriever
from navigator.retrieval.search import Hit, SearchResult


class StubRetriever:
    def __init__(self, contextual: bool = False, has_index: bool = True):
        self.contextual = contextual
        self.index_model = "e5-base+ctx" if contextual else "e5-base"
        self._has_index = has_index
        self.calls: list[dict] = []

    def has_index(self) -> bool:
        return self._has_index

    def search(
        self, query, lang, mode="hybrid_rerank", k=8, candidates=50, relevance=False, **options
    ):
        self.calls.append(
            dict(mode=mode, k=k, candidates=candidates, relevance=relevance, options=options)
        )
        hit = Hit(chunk_id="aia/art_5/par_1/pt_a#en", provision_id="aia/art_5/par_1/pt_a",
                  heading="AI Act › Article 5", text="text", score=1.0, rank=1)  # fmt: skip
        return SearchResult(hits=[hit][:k], timings_ms={"lexical": 1.0})


def client(has_index: bool = True) -> tuple[TestClient, list[StubRetriever]]:
    built: list[StubRetriever] = []

    def override(contextual: bool = False) -> StubRetriever:
        stub = StubRetriever(contextual, has_index)
        built.append(stub)
        return stub

    app.dependency_overrides[get_retriever] = override
    return TestClient(app), built


def test_search_returns_hits():
    response = client()[0].get("/v1/search", params={"q": "subliminal", "lang": "en"})
    assert response.status_code == 200
    body = response.json()
    assert body["hits"][0]["provision_id"] == "aia/art_5/par_1/pt_a"
    assert body["hits"][0]["relevance"] is None
    assert body["timings_ms"] == {"lexical": 1.0}


def test_search_rejects_bad_mode():
    response = client()[0].get("/v1/search", params={"q": "x", "lang": "en", "mode": "semantic"})
    assert response.status_code == 422


def test_search_rejects_bad_lang():
    response = client()[0].get("/v1/search", params={"q": "x", "lang": "fr"})
    assert response.status_code == 422


def test_search_passes_candidates():
    http, built = client()
    response = http.get("/v1/search", params={"q": "x", "candidates": 20})
    assert response.status_code == 200
    assert built[0].calls[0]["candidates"] == 20


def test_search_contextual_uses_ctx_retriever():
    http, built = client()
    assert http.get("/v1/search", params={"q": "x", "contextual": "true"}).status_code == 200
    assert built[0].contextual is True


def test_search_rejects_bad_candidates():
    http, _ = client()
    for value in (4, 101):
        assert http.get("/v1/search", params={"q": "x", "candidates": value}).status_code == 422


def test_search_409_when_index_missing():
    http, _ = client(has_index=False)
    response = http.get("/v1/search", params={"q": "x", "mode": "dense", "contextual": "true"})
    assert response.status_code == 409
    detail = response.json()["detail"]
    assert "index build" in detail
    assert "--contexts" in detail


def test_lexical_ignores_missing_index():
    http, _ = client(has_index=False)
    assert http.get("/v1/search", params={"q": "x", "mode": "lexical"}).status_code == 200


def test_search_passes_relevance():
    http, built = client()
    http.get("/v1/search", params={"q": "x"})
    http.get("/v1/search", params={"q": "x", "relevance": "false"})
    assert [b.calls[0]["relevance"] for b in built] == [True, False]


def test_concurrent_first_requests_load_models_once(monkeypatch):
    import threading
    import time

    from navigator.api import routes_search

    loads = []

    class Settings:
        embedder = "e5-base"
        search_parent = False

    def slow_load():
        loads.append(1)
        time.sleep(0.2)
        return Settings(), object(), object(), None

    monkeypatch.setattr(routes_search, "_load_shared", slow_load)
    routes_search._shared.cache_clear()
    routes_search._retriever.cache_clear()
    try:
        found = {}
        threads = [
            threading.Thread(target=lambda c=c: found.update({c: routes_search.get_retriever(c)}))
            for c in (False, True)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert len(loads) == 1
        assert found[False].index_model == "e5-base"
        assert found[True].index_model == "e5-base+ctx"
    finally:
        routes_search._shared.cache_clear()
        routes_search._retriever.cache_clear()


def test_search_follows_references_by_default_in_english_rerank():
    from navigator.retrieval.expand import Expand

    http, built = client()
    http.get("/v1/search", params={"q": "x", "lang": "en"})
    assert built[0].calls[0]["options"] == {"expand": Expand(placement="pin", top=3)}


def test_search_without_expansion_when_off_lexical_or_italian():
    http, built = client()
    http.get("/v1/search", params={"q": "x", "lang": "en", "expand": "false"})
    http.get("/v1/search", params={"q": "x", "lang": "en", "mode": "lexical"})
    http.get("/v1/search", params={"q": "x", "lang": "it"})
    assert [b.calls[0]["options"] for b in built] == [{}, {}, {}]


def test_search_response_leaves_out_the_eval_trace():
    body = client()[0].get("/v1/search", params={"q": "subliminal", "lang": "en"}).json()
    assert "stages" not in body  # only `eval retrieval --stages` records it
