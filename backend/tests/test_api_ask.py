import json

import litellm
import pytest
from fastapi.testclient import TestClient

from navigator.api.main import app
from navigator.api.routes_ask import get_complete, get_grading, get_passages, get_threshold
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
    got = [(n, d) for n, d in events(response.text) if n not in ("node", "stage")]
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
    names = [n for n, _ in got if n not in ("stage", "node")]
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
    got = [(n, d) for n, d in got if n != "node"]
    names = [n for n, _ in got]
    assert names[:4] == ["stage", "candidates", "stage", "passages"]
    assert got[0][1]["stage"] == "search"
    assert len(got[1][1]["hits"]) == 8 and got[1][1]["hits"][0]["relevance"] is None
    assert got[2][1]["stage"] == "rerank" and got[2][1]["t_ms"] >= 0
    assert ("stage", "generate") in [(n, d.get("stage")) for n, d in got]
    marks = got[-1][1]["marks_ms"]
    assert marks["first_candidates_ms"] <= marks["first_passages_ms"] <= marks["first_token_ms"]


def test_ask_streams_langgraph_nodes_and_step_details(http):
    """The live view: node starts and ends from LangGraph, steps with what they know."""
    use_model("Deployers must [2].")
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    node_events = [d for n, d in got if n == "node"]
    assert all(set(d) == {"node", "status", "t_ms"} for d in node_events)
    assert [(d["node"], d["status"]) for d in node_events] == [
        ("retrieve", "start"), ("retrieve", "end"), ("generate", "start"), ("generate", "end"),
        ("check", "start"), ("check", "end"), ("finalize", "start"), ("finalize", "end"),
    ]  # fmt: skip
    steps = {d["stage"]: d for n, d in got if n == "stage"}
    assert steps["search"]["detail"] == {"mode": "hybrid_rerank", "candidates": 50, "k": 8}
    assert steps["generate"]["detail"]["attempt"] == 1
    assert steps["generate"]["detail"]["passages"] == 8
    assert steps["write"] == {"stage": "write", "t_ms": steps["write"]["t_ms"]}  # no detail key
    assert steps["check"]["detail"]["problems"] == []
    times = [d["t_ms"] for n, d in got if n in ("node", "stage")]
    assert times == sorted(times)


def test_ask_reports_the_failing_node_before_the_error(http):
    def down(prompt):
        raise litellm.APIConnectionError(
            message="connection refused", llm_provider="ollama", model="gemma4:26b"
        )
        yield  # pragma: no cover

    app.dependency_overrides[get_complete] = lambda: down
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    assert got[-2][0] == "node" and (got[-2][1]["node"], got[-2][1]["status"]) == (
        "generate", "error",
    )  # fmt: skip
    assert got[-1][0] == "error"


def trace_to(tmp_path):
    from navigator.answer.tracelog import TraceLog
    from navigator.api.routes_ask import get_trace_log

    path = tmp_path / "traces.jsonl"
    app.dependency_overrides[get_trace_log] = lambda: TraceLog(path)
    return path


def test_ask_writes_one_trace_line_per_answer(http, tmp_path):
    path = trace_to(tmp_path)
    use_model("Deployers ", "must [2].")
    http.post("/v1/ask", json={"question": "Who?", "lang": "en", "candidates": 20})
    [line] = path.read_text(encoding="utf-8").splitlines()
    trace = json.loads(line)
    assert trace["question"] == "Who?" and trace["lang"] == "en" and trace["id"]
    assert trace["ts"].endswith("Z") and len(trace["prompt_sha"]) == 12
    assert trace["settings"]["candidates"] == 20 and trace["settings"]["mode"] == "hybrid_rerank"
    assert trace["abstained"] is False and trace["citations"] == ["aia/art_2/par_1"]
    assert trace["passages"][0] == {"chunk_id": "aia/art_1/par_1#en", "relevance": 0.9}
    assert trace["timings_ms"]["rerank"] == 1.0  # the retriever's own step timings
    assert trace["calls"] and trace["calls"][0]["node"] == "generate"
    assert "answer" not in trace and "error" not in trace  # the text stays in the response


def test_ask_traces_a_failed_answer(http, tmp_path):
    path = trace_to(tmp_path)

    def down(prompt):
        raise litellm.APIConnectionError(
            message="connection refused", llm_provider="ollama", model="gemma4:26b"
        )
        yield  # pragma: no cover

    app.dependency_overrides[get_complete] = lambda: down
    http.post("/v1/ask", json={"question": "Who?", "lang": "it"})
    trace = json.loads(path.read_text(encoding="utf-8"))
    assert trace["lang"] == "it" and "ollama serve" in trace["error"]


def test_a_trace_that_cannot_be_written_does_not_break_the_answer(http, tmp_path):
    from navigator.answer.tracelog import TraceLog
    from navigator.api.routes_ask import get_trace_log

    (tmp_path / "taken").mkdir()  # a folder where the file should be
    app.dependency_overrides[get_trace_log] = lambda: TraceLog(tmp_path / "taken")
    use_model("Deployers [2].")
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    assert got[-1][0] == "final"


def test_no_trace_log_by_default():
    from navigator.api.routes_ask import get_trace_log

    assert get_trace_log() is None


def test_a_failing_trace_never_costs_the_answer(http, tmp_path, monkeypatch):
    import navigator.api.routes_ask as routes
    from navigator.answer.tracelog import TraceLog
    from navigator.api.routes_ask import get_trace_log

    def broken(trace, result):
        raise RuntimeError("a field was renamed")

    monkeypatch.setattr(routes, "finish_trace", broken)
    trace_to(tmp_path)
    use_model("Deployers [2].")
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    assert got[-1][0] == "final"

    class Refusing(TraceLog):  # a write failure that is not an OSError
        def write(self, record):
            raise ValueError("not serialisable")

    monkeypatch.undo()
    app.dependency_overrides[get_trace_log] = lambda: Refusing(tmp_path / "t.jsonl")
    got = events(http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text)
    assert got[-1][0] == "final"


@pytest.mark.parametrize("value", ["", "off", "OFF", "none", "false", "0"])
def test_trace_log_values_that_mean_off(monkeypatch, value):
    from navigator.api.routes_ask import get_trace_log

    monkeypatch.setenv("TRACE_LOG", value)
    assert get_trace_log() is None


def test_trace_log_path_from_the_setting(monkeypatch):
    from pathlib import Path

    from navigator.api.routes_ask import get_trace_log

    monkeypatch.setenv("TRACE_LOG", "logs/traces.jsonl")
    assert get_trace_log().path == Path("logs/traces.jsonl")


def test_tracing_does_not_change_how_a_bad_search_setting_fails(http, tmp_path):
    from navigator.api.routes_search import get_search_options

    def bad(lang):
        raise ValueError("expansion 'bogus'")

    app.dependency_overrides[get_search_options] = lambda: bad
    use_model("x")
    plain = http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    trace_to(tmp_path)
    traced = http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    assert plain.status_code == traced.status_code == 200
    assert events(plain.text)[-1][0] == events(traced.text)[-1][0] == "error"


def test_trace_settings_are_data(http, tmp_path):
    from navigator.api.routes_search import get_search_options
    from navigator.retrieval.expand import Expand

    path = trace_to(tmp_path)
    expand = Expand(placement="pin", top=3)
    app.dependency_overrides[get_search_options] = lambda: lambda lang: {"expand": expand}
    app.dependency_overrides[get_grading] = lambda: {
        "grader": lambda prompt: '{"relevant": [2], "coverage": "full"}',
        "partial": True,
    }
    use_model("Deployers [2].")
    http.post("/v1/ask", json={"question": "Who?", "lang": "en"})
    trace = json.loads(path.read_text(encoding="utf-8"))
    assert trace["settings"]["search"]["expand"] == expand.model_dump()
    assert trace["settings"]["grade"] == "partial" and trace["settings"]["faults"] == []
    assert trace["graded"] is True and trace["relevant"] == [2]
    assert all("stage" in d for d in trace["diagnostics"])


def test_ask_shows_the_model_as_many_passages_as_set(http, tmp_path):
    path = trace_to(tmp_path)
    app.dependency_overrides[get_passages] = lambda: 3
    use_model("Deployers ", "must [2].")
    body = http.post("/v1/ask", json={"question": "Who?", "lang": "en"}).text
    [hits] = [data["hits"] for name, data in events(body) if name == "passages"]
    assert len(hits) == 3
    [line] = path.read_text(encoding="utf-8").splitlines()
    assert json.loads(line)["settings"]["passages"] == 3
