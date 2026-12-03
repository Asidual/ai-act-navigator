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
