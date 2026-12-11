import json

import litellm
import pytest
from fastapi.testclient import TestClient

from navigator.api.main import app
from navigator.api.routes_ask import get_complete, get_grading, get_threshold
from navigator.api.routes_search import get_retriever
from navigator.retrieval.search import Hit, SearchResult


class StubRetriever:
    index_model = "e5-base"
    options: list[dict] = []
    progress = False  # report candidates and the rerank step, as the real retriever does

    def has_index(self) -> bool:
        return True

    def search(
        self, query, lang, mode="hybrid_rerank", k=8, candidates=50, relevance=False,
        progress=None, **options,
    ):  # fmt: skip
        StubRetriever.options.append(options)
        hits = [
            Hit(
                chunk_id=f"aia/art_{n}/par_1#{lang}",
                provision_id=f"aia/art_{n}/par_1",
                heading=f"AI Act › Article {n}",
                text=f"text {n}",
                score=0.9,
                rank=n,
                relevance=0.9,
            )  # fmt: skip
            for n in range(1, 9)
        ]
        if progress is not None and self.progress:
            progress({"candidates": [h.model_copy(update={"relevance": None}) for h in hits]})
            progress({"stage": "rerank"})
        return SearchResult(hits=hits[:k], timings_ms={"rerank": 1.0})


def events(body: str) -> list[tuple[str, dict]]:
    out = []
    for block in body.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        out.append((lines["event"], json.loads(lines["data"])))
    return out


@pytest.fixture
def http():
    app.dependency_overrides[get_retriever] = lambda: StubRetriever()
    app.dependency_overrides[get_threshold] = lambda: 0.1
    app.dependency_overrides[get_grading] = lambda: {"grader": None, "partial": True}
    yield TestClient(app)
    app.dependency_overrides.clear()


def use_model(*pieces: str):
    def complete(prompt):
        yield from pieces

    app.dependency_overrides[get_complete] = lambda: complete


def test_ask_streams_passages_tokens_and_final(http):
    use_model("Deployers ", "must [2].")
    response = http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    got = events(response.text)
    names = [name for name, _ in got]
    assert names[0] == "passages" and names[-1] == "final"
    assert len(got[0][1]["hits"]) == 8
    assert "".join(d["text"] for n, d in got if n == "token") == "Deployers must [2]."
    final = got[-1][1]
    assert final["abstained"] is False
    assert final["citations"][0]["label"] == "Art. 2(1)"


def test_ask_rejects_empty_question(http):
    use_model("x")
    assert http.post("/v1/ask", json={"question": "", "lang": "en"}).status_code == 422


def test_ask_reports_ollama_down(http):
    def down(prompt):
        raise litellm.APIConnectionError(
            message="connection refused", llm_provider="ollama", model="gemma4:26b"
        )
        yield  # pragma: no cover

    app.dependency_overrides[get_complete] = lambda: down
    response = http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    name, data = events(response.text)[-1]
    assert name == "error"
    assert "ollama serve" in data["detail"]


def test_closing_the_stream_stops_the_model():
    """A client that disconnects (or asks again) must not keep the model writing."""
    import asyncio
    import time

    from navigator.answer.graph import build_answer_graph
    from navigator.api.routes_ask import AskRequest, event_stream

    consumed = []

    def slow_model(prompt):
        for i in range(30):
            consumed.append(i)
            time.sleep(0.02)
            yield f"w{i} [1] "

    graph = build_answer_graph(StubRetriever(), slow_model, threshold=0.1)

    async def first_token_then_leave():
        stream = event_stream(AskRequest(question="Who?", lang="en"), graph)
        async for chunk in stream:
            if chunk.startswith("event: token"):
                break
        await stream.aclose()
        await asyncio.sleep(0.3)  # the model thread notices at its next delta

    asyncio.run(first_token_then_leave())
    assert len(consumed) < 30


def test_ask_with_grading_streams_the_verdict(http):
    use_model("Deployers [2].")
    app.dependency_overrides[get_grading] = lambda: {
        "grader": lambda prompt: '{"relevant": [2], "coverage": "partial", "missing": "x"}',
        "partial": True,
    }
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    names = [n for n, _ in got if n != "stage"]
    assert names[:2] == ["passages", "graded"]
    assert ("stage", "grade") in [(n, d.get("stage")) for n, d in got]
    graded = next(d for n, d in got if n == "graded")
    assert graded == {"relevant": [2], "coverage": "partial", "missing": "x"}
    final = got[-1][1]
    assert final["coverage"] == "partial" and final["missing"] == "x"


def test_ask_follows_references_by_default_in_english(http):
    from navigator.retrieval.expand import Expand

    StubRetriever.options = []
    use_model("Deployers must [2].")
    http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    http.post("/v1/ask", json={"question": "Chi?", "lang": "it"})
    assert StubRetriever.options == [{"expand": Expand(placement="pin", top=3)}, {}]


def test_ask_streams_candidates_and_stages(http):
    class Reporting(StubRetriever):
        progress = True

    app.dependency_overrides[get_retriever] = lambda: Reporting()
    use_model("Deployers must [2].")
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    names = [n for n, _ in got]
    assert names[:3] == ["candidates", "stage", "passages"]
    assert len(got[0][1]["hits"]) == 8 and got[0][1]["hits"][0]["relevance"] is None
    assert got[1][1]["stage"] == "rerank" and got[1][1]["t_ms"] >= 0
    assert ("stage", "generate") in [(n, d.get("stage")) for n, d in got]
    marks = got[-1][1]["marks_ms"]
    assert marks["first_candidates_ms"] <= marks["first_passages_ms"] <= marks["first_token_ms"]
