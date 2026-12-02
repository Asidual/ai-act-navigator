from fastapi.testclient import TestClient

from navigator.api.main import app
from navigator.api.routes_search import get_retriever
from navigator.retrieval.search import Hit, SearchResult


class StubRetriever:
    def search(self, query, lang, mode="hybrid_rerank", k=8, candidates=50):
        hit = Hit(chunk_id="aia/art_5/par_1/pt_a#en", provision_id="aia/art_5/par_1/pt_a",
                  heading="AI Act › Article 5", text="text", score=1.0, rank=1)  # fmt: skip
        return SearchResult(hits=[hit][:k], timings_ms={"lexical": 1.0})


def client() -> TestClient:
    app.dependency_overrides[get_retriever] = StubRetriever
    return TestClient(app)


def test_search_returns_hits():
    response = client().get("/v1/search", params={"q": "subliminal", "lang": "en"})
    assert response.status_code == 200
    body = response.json()
    assert body["hits"][0]["provision_id"] == "aia/art_5/par_1/pt_a"
    assert body["timings_ms"] == {"lexical": 1.0}


def test_search_rejects_bad_mode():
    response = client().get("/v1/search", params={"q": "x", "lang": "en", "mode": "semantic"})
    assert response.status_code == 422


def test_search_rejects_bad_lang():
    response = client().get("/v1/search", params={"q": "x", "lang": "fr"})
    assert response.status_code == 422
