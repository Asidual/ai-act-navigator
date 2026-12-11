import pytest

from navigator.eval.answers import AnswerItemResult, answer_metrics, sweep


def item(id, type="factual", expected=("aia/art_27/par_1",), abstained=False,
         reason="answered", top=0.9, cited=("aia/art_27/par_1/pt_f",), total=1000.0):  # fmt: skip
    return AnswerItemResult(
        id=id, lang="en", type=type, question="q", expected=list(expected),
        answer="" if abstained else "a [1]", abstained=abstained, reason=reason,
        top_relevance=top, cited=list(cited), retried=False,
        timings_ms={"rerank": total / 2, "generate": total / 2},
    )  # fmt: skip


ITEMS = [
    item("a1"),  # answered, cites a point of the expected paragraph
    item("a2", cited=("aia/art_27/par_1", "aia/rct_96")),  # one right, one off
    item("a3", top=0.03),  # answered, but weak retrieval
    item("a4", abstained=True, reason="model", cited=()),  # wrongly abstains
    item(
        "u1", type="unanswerable", expected=(), top=0.01, abstained=True, reason="model", cited=()
    ),  # fmt: skip
    item("u2", type="unanswerable", expected=(), top=0.2, cited=("aia/art_5",)),  # answers
    item("c1", abstained=True, reason="citation_check", cited=()),
]


def test_metrics_at_threshold_zero():
    m = answer_metrics(ITEMS, threshold=0.0)
    assert m["n"] == 7
    assert m["abstain_on_unanswerable"] == pytest.approx(0.5)
    assert m["answer_on_answerable"] == pytest.approx(3 / 5)
    assert m["citation_valid_rate"] == pytest.approx(4 / 5)  # a1 a2 a3 u2 vs c1
    # precision per answered answerable item: a1 1, a2 1/2, a3 1 -> mean 5/6
    assert m["citation_precision"] == pytest.approx(5 / 6, abs=1e-4)
    assert m["citation_recall"] == pytest.approx(1.0)
    assert m["latency_p50_ms"] == pytest.approx(1000.0)


def test_threshold_turns_weak_retrieval_into_abstention():
    m = answer_metrics(ITEMS, threshold=0.05)
    assert m["abstain_on_unanswerable"] == pytest.approx(0.5)  # u2 top 0.2 still answers
    assert m["answer_on_answerable"] == pytest.approx(2 / 5)  # a3 now abstains
    assert m["balanced"] == pytest.approx((0.5 + 0.4) / 2)


def test_sweep_abstains_more_as_the_threshold_rises():
    rows = sweep(ITEMS, [0.0, 0.05, 0.3, 1.0])
    answered = [r["answer_on_answerable"] for r in rows]
    assert answered == sorted(answered, reverse=True)
    assert rows[-1]["abstain_on_unanswerable"] == 1.0
    assert [r["threshold"] for r in rows] == [0.0, 0.05, 0.3, 1.0]


def test_best_threshold_maximises_balanced_and_prefers_the_lower_on_ties():
    from navigator.eval.answers import best_threshold

    rows = [
        {"threshold": 0.0, "balanced": 0.70},
        {"threshold": 0.05, "balanced": 0.82},
        {"threshold": 0.1, "balanced": 0.82},
        {"threshold": 0.3, "balanced": 0.60},
    ]
    assert best_threshold(rows) == 0.05


def test_apply_threshold_reports_the_matching_sweep_row():
    from navigator.eval.answers import AnswerRun, apply_threshold

    run = AnswerRun(
        sweep=[{"threshold": 0.0, "balanced": 0.5}, {"threshold": 0.05, "balanced": 0.8}]
    )
    tuned = apply_threshold(run, 0.05)
    assert tuned.threshold == 0.05
    assert tuned.metrics == {"threshold": 0.05, "balanced": 0.8}


def test_empty_groups_are_none_not_zero():
    answerable_only = [i for i in ITEMS if i.type != "unanswerable"]
    m = answer_metrics(answerable_only, threshold=0.0)
    assert m["abstain_on_unanswerable"] is None
    assert m["balanced"] is None
    assert m["n_unanswerable"] == 0 and m["n_answerable"] == 5
    nothing_answered = answer_metrics(ITEMS, threshold=1.0)
    assert nothing_answered["n_answered"] == 0
    assert nothing_answered["citation_precision"] is None
    assert nothing_answered["citation_recall"] is None
    assert nothing_answered["citation_valid_rate"] is None


def test_best_threshold_skips_rows_without_a_balanced_score():
    from navigator.eval.answers import best_threshold

    rows = [{"threshold": 0.0, "balanced": None}, {"threshold": 0.05, "balanced": 0.6}]
    assert best_threshold(rows) == 0.05
    with pytest.raises(ValueError):
        best_threshold([{"threshold": 0.0, "balanced": None}])


def test_partial_answers_are_counted_apart():
    u_partial = item("u3", type="unanswerable", expected=(), top=0.9).model_copy(
        update={"coverage": "partial"}
    )
    a_partial = item("a5").model_copy(update={"coverage": "partial"})
    items = [*ITEMS, u_partial, a_partial]
    m = answer_metrics(items, threshold=0.0)
    # unanswerable: u1 abstains, u2 answers, u3 answers as partial -> 2 of 3 flagged
    assert m["abstain_or_partial_on_unanswerable"] == pytest.approx(2 / 3, abs=1e-4)
    assert m["abstain_on_unanswerable"] == pytest.approx(1 / 3, abs=1e-4)
    # answered answerable: a1 a2 a3 a5 -> one partial
    assert m["partial_on_answerable"] == pytest.approx(1 / 4)


def _golden(n):
    from navigator.golden.schema import GoldenItem

    return [
        GoldenItem(
            id=f"qa-{i}",
            lang="en",
            question=f"q{i}",
            type="factual",
            expected_provisions=["aia/art_1"],
            origin="generated",
            status="approved",
            split="test",
        )  # fmt: skip
        for i in range(1, n + 1)
    ]


def _fake_answer(calls, fail_on=None):
    from navigator.answer.graph import AnswerResult

    def answer(question, lang, graph):
        if question == fail_on:
            raise RuntimeError("model down")
        calls.append(question)
        return AnswerResult(question=question, lang=lang, answer="ok [1]", abstained=False,
                            reason="answered", citations=[], passages=[], retried=False,
                            timings_ms={"generate": 1.0}, top_relevance=0.9)  # fmt: skip

    return answer


def test_an_interrupted_run_resumes_from_its_checkpoint(tmp_path, monkeypatch):
    import navigator.answer.graph as graph_module
    from navigator.eval.answers import run_answer_eval

    checkpoint = tmp_path / "run.partial.jsonl"
    calls = []
    monkeypatch.setattr(graph_module, "answer", _fake_answer(calls, fail_on="q3"))
    with pytest.raises(RuntimeError):
        run_answer_eval(_golden(4), None, {"split": "test"}, checkpoint=checkpoint)
    assert calls == ["q1", "q2"]  # q1 and q2 were saved before the failure

    calls.clear()
    monkeypatch.setattr(graph_module, "answer", _fake_answer(calls))
    run = run_answer_eval(_golden(4), None, {"split": "test"}, checkpoint=checkpoint)
    assert calls == ["q3", "q4"]  # only the missing items are answered again
    assert [i.id for i in run.items] == ["qa-1", "qa-2", "qa-3", "qa-4"]
    assert checkpoint.exists()  # the CLI removes it after writing the run file


def test_a_checkpoint_from_another_setup_is_refused(tmp_path, monkeypatch):
    import navigator.answer.graph as graph_module
    from navigator.eval.answers import run_answer_eval

    checkpoint = tmp_path / "run.partial.jsonl"
    monkeypatch.setattr(graph_module, "answer", _fake_answer([], fail_on="q2"))
    with pytest.raises(RuntimeError):
        run_answer_eval(_golden(3), None, {"grade": "filter"}, checkpoint=checkpoint)
    with pytest.raises(ValueError, match="checkpoint"):
        run_answer_eval(_golden(3), None, {"grade": "off"}, checkpoint=checkpoint)


def test_citing_an_acceptable_provision_counts_for_precision_not_recall():
    a = item("a", cited=("aia/art_27/par_1", "aia/art_26"))
    b = a.model_copy(update={"acceptable": ["aia/art_26"]})
    assert answer_metrics([a], 0.0)["citation_precision"] == pytest.approx(0.5)
    assert answer_metrics([b], 0.0)["citation_precision"] == pytest.approx(1.0)
    assert answer_metrics([b], 0.0)["citation_recall"] == pytest.approx(1.0)


def test_rescore_takes_the_labels_of_a_new_golden_set_and_keeps_the_answers():
    from navigator.eval.answers import AnswerRun, rescore
    from navigator.golden.schema import GoldenItem

    def golden(id, type="factual", expected=("aia/art_27/par_1",), status="approved", acc=()):
        return GoldenItem(id=id, lang="en", question="q", type=type,
                          expected_provisions=list(expected), acceptable_provisions=list(acc),
                          origin="generated", status=status, split="test",
                          reference_answer="r")  # fmt: skip

    run = AnswerRun(meta={"golden_sha256": "old"}, items=ITEMS)
    v2 = [golden("a1"), golden("a2", acc=("aia/rct_96",)), golden("a3", status="rejected"),
          golden("a4"), golden("u1", type="unanswerable", expected=()),
          golden("u2", expected=("aia/art_5",)), golden("c1")]  # fmt: skip
    new = rescore(run, v2, "new")
    assert [i.id for i in new.items] == ["a1", "a2", "a4", "u1", "u2", "c1"]  # a3 rejected
    u2 = next(i for i in new.items if i.id == "u2")
    assert u2.type == "factual" and u2.expected == ["aia/art_5"]
    assert u2.answer == "a [1]"  # the model's answer is untouched
    assert new.metrics["citation_precision"] == pytest.approx(1.0)  # a2's recital acceptable
    assert new.meta["golden_sha256"] == "new" and new.meta["rescored_from_golden"] == "old"


def test_first_token_metrics_skip_items_without_a_token():
    a = item("a1").model_copy(
        update={"marks_ms": {"first_passages_ms": 100.0, "first_token_ms": 300.0}}
    )
    b = item("a2").model_copy(update={"marks_ms": {"first_passages_ms": 200.0}})
    m = answer_metrics([a, b], 0.0)
    assert m["first_token_p50_ms"] == 300.0
    assert m["first_passages_p50_ms"] == 150.0
    assert m["first_candidates_p50_ms"] is None


def test_runs_without_marks_load_and_report_none():
    from navigator.eval.answers import AnswerItemResult

    old = AnswerItemResult.model_validate_json(item("x").model_dump_json(exclude={"marks_ms"}))
    assert old.marks_ms == {}
    m = answer_metrics(ITEMS, 0.0)
    assert m["first_token_p50_ms"] is None and m["first_candidates_p95_ms"] is None


def test_answer_runs_keep_the_latency_marks(monkeypatch):
    import navigator.answer.graph as graph_module
    from navigator.eval.answers import run_answer_eval

    def answer(question, lang, graph):
        result = _fake_answer([])(question, lang, graph)
        return result.model_copy(update={"marks_ms": {"first_passages_ms": 42.0}})

    monkeypatch.setattr(graph_module, "answer", answer)
    run = run_answer_eval(_golden(2), None, {"split": "test"})
    assert [i.marks_ms for i in run.items] == [{"first_passages_ms": 42.0}] * 2
    assert run.metrics["first_passages_p50_ms"] == 42.0
