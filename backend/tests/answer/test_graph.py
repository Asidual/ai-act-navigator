from navigator.answer.graph import answer, build_answer_graph, stream_answer
from navigator.retrieval.search import Hit, SearchResult


def hits(relevance: float) -> list[Hit]:
    return [
        Hit(
            chunk_id=f"aia/art_{n}/par_1#en",
            provision_id=f"aia/art_{n}/par_1",
            heading=f"AI Act › Article {n}",
            text=f"text {n}",
            score=relevance,
            rank=n,
            relevance=relevance,
        )  # fmt: skip
        for n in range(1, 9)
    ]


class StubRetriever:
    def __init__(self, relevance: float):
        self.relevance = relevance
        self.options: list[dict] = []

    def search(
        self, query, lang, mode="hybrid_rerank", k=8, candidates=50, relevance=False,
        progress=None, **options,
    ):  # fmt: skip
        self.options.append(options)
        if progress is not None:
            fused = [h.model_copy(update={"relevance": None}) for h in hits(self.relevance)]
            progress({"candidates": fused[:k]})
            progress({"stage": "rerank"})
        return SearchResult(hits=hits(self.relevance)[:k], timings_ms={"rerank": 5.0})


class StubModel:
    """Yields each scripted answer in small pieces, one answer per call."""

    def __init__(self, *answers: str):
        self.answers = list(answers)
        self.calls = 0

    def __call__(self, prompt: str):
        text = self.answers[self.calls]
        self.calls += 1
        for i in range(0, len(text), 4):
            yield text[i : i + 4]


def run(relevance: float, *answers: str, threshold: float = 0.1):
    model = StubModel(*answers)
    graph = build_answer_graph(StubRetriever(relevance), model, threshold=threshold)
    return answer("Who must do a FRIA?", "en", graph), model


def test_low_relevance_abstains_without_calling_the_model():
    result, model = run(0.01, "never")
    assert result.abstained is True
    assert result.reason == "low_relevance"
    assert model.calls == 0
    assert result.answer == "The provisions retrieved do not answer this question."


def test_cited_answer_maps_citations_to_provisions():
    result, _ = run(0.9, "Deployers must do it [2].")
    assert result.abstained is False
    assert result.reason == "answered"
    assert result.answer == "Deployers must do it [2]."
    (cite,) = result.citations
    assert (cite.n, cite.provision_id, cite.label) == (2, "aia/art_2/par_1", "Art. 2(1)")
    assert result.top_relevance == 0.9
    assert "generate" in result.timings_ms and "rerank" in result.timings_ms


def test_model_abstention():
    result, _ = run(0.9, "NO_ANSWER")
    assert result.abstained is True
    assert result.reason == "model"


def test_bad_citation_is_retried_once():
    result, model = run(0.9, "X [9].", "Y [1].")
    assert model.calls == 2
    assert result.retried is True
    assert result.answer == "Y [1]."
    assert "generate_2" in result.timings_ms


def test_bad_citation_twice_abstains():
    result, _ = run(0.9, "X [9].", "Z [0].")
    assert result.abstained is True
    assert result.reason == "citation_check"


def test_stream_events_in_order():
    model = StubModel("Deployers must do it [2].")
    graph = build_answer_graph(StubRetriever(0.9), model, threshold=0.1)
    events = [e for e in stream_answer("Who?", "en", graph)
              if e["event"] not in ("candidates", "stage")]  # fmt: skip
    assert events[0]["event"] == "passages"
    assert len(events[0]["hits"]) == 8
    tokens = [e["text"] for e in events if e["event"] == "token"]
    assert "".join(tokens) == "Deployers must do it [2]."
    assert events[-1]["event"] == "final"
    assert events[-1]["result"].answer == "Deployers must do it [2]."


def test_abstention_marker_is_not_streamed():
    model = StubModel("NO_ANSWER")
    graph = build_answer_graph(StubRetriever(0.9), model, threshold=0.1)
    events = list(stream_answer("Who?", "en", graph))
    assert [e for e in events if e["event"] == "token"] == []
    assert events[-1]["result"].abstained is True


def test_retry_is_announced_in_the_stream():
    model = StubModel("X [9].", "Y [1].")
    graph = build_answer_graph(StubRetriever(0.9), model, threshold=0.1)
    names = [e["event"] for e in stream_answer("Who?", "en", graph)]
    assert "retry" in names
    assert names.index("retry") < names.index("final")


def streamed(*pieces: str) -> str:
    from navigator.answer.graph import _stream_deltas

    out: list[str] = []
    raw = _stream_deltas(iter(pieces), out.append)
    assert raw == "".join(pieces)
    return "".join(out)


def test_abstention_marker_and_its_explanation_are_not_streamed():
    assert streamed("NO_ANSWER", "\nbecause x") == ""
    assert streamed("NO", "_ANSWER", " — none of the passages") == ""
    assert streamed("`NO_ANSWER`") == ""
    assert streamed("\tNO_ANSWER") == ""
    assert streamed("**NO_", "ANSWER**") == ""


def test_normal_answers_stream_whole():
    assert streamed("No", "ne of the ", "deployers [1].") == "None of the deployers [1]."
    assert streamed("Deployers [1].") == "Deployers [1]."
    assert streamed("NO") == "NO"  # a short answer that only looks like the marker's start


def test_cancel_stops_the_model_and_the_graph():
    import threading
    import time

    consumed = []

    def slow_model(prompt):
        for i in range(20):
            consumed.append(i)
            time.sleep(0.02)
            yield f"w{i} [1] "

    cancel = threading.Event()
    graph = build_answer_graph(StubRetriever(0.9), slow_model, threshold=0.1)
    events = []
    for e in stream_answer("Who?", "en", graph, cancel=cancel):
        events.append(e["event"])
        if e["event"] == "token":
            cancel.set()
    assert len(consumed) < 20
    assert "final" not in events and "retry" not in events


def test_search_options_reach_the_retriever_per_language():
    retriever = StubRetriever(0.9)
    graph = build_answer_graph(
        retriever, StubModel("A [1].", "B [1]."), threshold=0.1,
        search_options=lambda lang: {"parent": True} if lang == "en" else {},
    )  # fmt: skip
    answer("Who?", "en", graph)
    answer("Chi?", "it", graph)
    assert retriever.options == [{"parent": True}, {}]


def test_no_search_options_by_default():
    retriever = StubRetriever(0.9)
    answer("Who?", "en", build_answer_graph(retriever, StubModel("A [1]."), threshold=0.1))
    assert retriever.options == [{}]


def test_stream_shows_candidates_and_stages_before_passages():
    graph = build_answer_graph(
        StubRetriever(0.9), StubModel("Deployers must do it [2]."), threshold=0.1
    )
    events = list(stream_answer("Who?", "en", graph))
    names = [e["event"] for e in events]
    assert names[:4] == ["candidates", "stage", "passages", "stage"]
    assert all(h.relevance is None for h in events[0]["hits"]) and len(events[0]["hits"]) == 8
    stages = [e for e in events if e["event"] == "stage"]
    assert [s["stage"] for s in stages] == ["rerank", "generate"]
    assert all(s["t_ms"] >= 0 for s in stages)
    assert stages[0]["t_ms"] <= stages[1]["t_ms"]


def test_answer_records_marks_in_order():
    result, _ = run(0.9, "Deployers must do it [2].")
    m = result.marks_ms
    assert m["first_candidates_ms"] <= m["first_passages_ms"] <= m["first_token_ms"]
    assert set(result.timings_ms) == {"rerank", "generate"}  # marks are not timings


def test_no_first_token_when_the_model_abstains():
    result, _ = run(0.9, "NO_ANSWER")
    assert "first_token_ms" not in result.marks_ms
    assert "first_passages_ms" in result.marks_ms


def test_low_relevance_abstention_still_marks_the_passages():
    result, model = run(0.01, "unused")
    assert model.calls == 0
    assert set(result.marks_ms) == {"first_candidates_ms", "first_passages_ms"}
