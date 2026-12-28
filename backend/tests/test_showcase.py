import pytest

from navigator.eval.answers import AnswerItemResult, AnswerRun, answer_metrics
from navigator.eval.retrieval import EvalRun, ItemResult
from navigator.showcase import check_session, results, timed_events

META = {
    "split": "test", "golden_sha256": "g", "manifest_sha256": "m", "embedder": "e5-base",
    "reranker": "bge", "candidates": 50, "search_expand": "pin:3", "search_expand_langs": ["en"],
    "passages": 8, "search_max_recitals": None,
}  # fmt: skip


def runs(**answer_meta):
    recall = {"a": 1.0, "b": 0.5}
    retrieval = EvalRun(meta=META, items=[
        ItemResult(id=i, lang="en", type="factual", expected=["x"], hits=[], first_rank=None,
                   recall={"recall@5": v, "recall@shown": v}, rr=v, timings_ms={})
        for i, v in recall.items()
    ])  # fmt: skip
    kinds = {"a": ("factual", False, ["x"]), "b": ("factual", True, []),
             "u": ("unanswerable", True, [])}  # fmt: skip
    items = [
        AnswerItemResult(id=i, lang="en", type=t, question="q", answer="", abstained=no,
                         expected=[] if t == "unanswerable" else ["x"], reason="answered",
                         top_relevance=0.9, cited=cited, retried=False,
                         timings_ms={"total": 12000.0}, marks_ms={"first_token_ms": 9000.0})
        for i, (t, no, cited) in kinds.items()
    ]  # fmt: skip
    meta = {**META, "model": "ollama_chat/gemma4:26b", **answer_meta}
    return retrieval, AnswerRun(meta=meta, metrics=answer_metrics(items, 0.0), items=items)


def test_timed_events_keep_the_data_and_the_time_each_event_was_complete():
    ticks = iter([10.0, 10.5, 12.0])
    lines = ["event: token", 'data: {"text": "è [1]"}', "", "event: final", 'data: {"a": 1}', ""]
    assert timed_events(lines, lambda: next(ticks)) == [
        {"t": 500.0, "event": "token", "data": {"text": "è [1]"}},
        {"t": 2000.0, "event": "final", "data": {"a": 1}},
    ]


def test_a_session_that_did_not_end_as_expected_is_refused():
    final, error = [{"event": "final"}], [{"event": "error"}]
    check_session({"id": "clean", "faults": []}, final)
    check_session({"id": "down", "faults": ["model_down"]}, error)
    for faults, events in (([], error), ([], []), (["model_down"], final)):
        with pytest.raises(ValueError, match="the stream ended"):
            check_session({"id": "x", "faults": faults}, events)


def test_results_come_from_the_runs():
    data = results(*runs(), ["eval/results/r.json"])
    values = {row["label"]: row["value"] for row in data["rows"]}
    assert values["Right provision among the first 5 passages"] == "75 %"
    assert values["Answerable questions answered"] == "1 of 2"
    assert values["Questions the law does not answer, refused"] == "1 of 1"
    assert values["Expected provisions cited"] == "50 %"
    assert values["Time per answer, median"] == "12.0 s"
    assert data["golden"].startswith("3 questions") and "synthetic" in data["golden"]
    assert data["sources"] == ["eval/results/r.json"]


@pytest.mark.parametrize("change", [{"split": "dev"}, {"limit": 5}, {"passages": 12},
                                    {"golden_sha256": "other"}])  # fmt: skip
def test_results_refuse_runs_that_are_not_one_whole_test_configuration(change):
    with pytest.raises(ValueError):
        results(*runs(**change), [])
