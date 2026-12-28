import itertools

import pytest

from navigator.eval.answers import AnswerItemResult, AnswerRun, answer_metrics
from navigator.eval.context_gate import answer_rule, recital_rule, retrieval_rule, test_rule
from navigator.eval.retrieval import EvalRun, ItemResult
from navigator.golden.schema import GoldenItem

META = {"golden_sha256": "g", "manifest_sha256": "m"}
RETRIEVAL_META = {**META, "as_answered": True, "embedder": "e5-base", "candidates": 50}

# The retrieval rule: recall@shown over questions, no item lost


def retrieval_run(values: dict[str, float], **meta) -> EvalRun:
    items = [
        ItemResult(id=i, lang="en", type="factual", expected=["x"], hits=[], first_rank=None,
                   recall={"recall@shown": v}, rr=v, timings_ms={})
        for i, v in values.items()
    ]  # fmt: skip
    mean = sum(values.values()) / len(values)
    return EvalRun(meta={**RETRIEVAL_META, **meta}, metrics={"recall@shown": mean}, items=items)


def golden(ids):
    return [
        GoldenItem(id=i, lang="en", question="q", type="factual", expected_provisions=["x"],
                   origin="generated", status="approved", split="dev")
        for i in ids
    ]  # fmt: skip


IDS = [f"qa-{n}" for n in range(10)]


def test_a_candidate_that_gains_and_loses_nothing_passes():
    base = retrieval_run(dict.fromkeys(IDS, 0.5))
    new = retrieval_run({i: 1.0 if n < 6 else 0.5 for n, i in enumerate(IDS)})
    verdict = retrieval_rule(base, new, golden(IDS))
    assert verdict["passes"] and verdict["gained"] == 6 and verdict["lost"] == 0
    assert verdict["ci"][0] > 0 and verdict["n_groups"] == 10


def test_a_candidate_that_loses_one_item_fails():
    base = retrieval_run(dict.fromkeys(IDS, 0.5))
    new = retrieval_run({i: 1.0 if n < 8 else (0.0 if n == 9 else 0.5) for n, i in enumerate(IDS)})
    verdict = retrieval_rule(base, new, golden(IDS))
    assert verdict["change"] > 0 and verdict["lost"] == 1 and not verdict["passes"]


def test_retrieval_rule_needs_runs_as_answered():
    base = retrieval_run(dict.fromkeys(IDS, 0.5))
    plain = base.model_copy(update={"metrics": {"recall@5": 0.5}})
    with pytest.raises(ValueError, match="as-answered"):
        retrieval_rule(plain, base, golden(IDS))


def test_retrieval_rule_refuses_runs_on_another_golden_set():
    base = retrieval_run(dict.fromkeys(IDS, 0.5))
    new = retrieval_run(dict.fromkeys(IDS, 1.0), golden_sha256="other")
    with pytest.raises(ValueError, match="golden"):
        retrieval_rule(base, new, golden(IDS))


# The answer rule: three runs a side, citation recall over all answerable items


def answer(id, right=True, abstained=False, extra=0, type="factual"):
    if type == "unanswerable":
        return AnswerItemResult(
            id=id, lang="en", type=type, question="q", expected=[], answer="", reason="model",
            abstained=abstained, top_relevance=0.9, cited=[] if abstained else ["aia/art_9"],
            retried=False, timings_ms={"generate": 1.0},
        )  # fmt: skip
    cited = [] if abstained else ["aia/art_1" if right else "aia/art_9"] + ["aia/art_9"] * extra
    return AnswerItemResult(
        id=id, lang="en", type=type, question="q", expected=["aia/art_1"], answer="a",
        reason="model" if abstained else "answered", abstained=abstained, top_relevance=0.9,
        cited=cited, retried=False, timings_ms={"generate": 1.0},
    )  # fmt: skip


RUN_DATES = itertools.count()


def answer_run(right=10, abstained=0, extra=0, refused=4, answerable=20, unanswerable=4, **meta):
    items = [
        answer(f"a{n}", right=n < right, abstained=n >= answerable - abstained, extra=extra)
        for n in range(answerable)
    ]
    items += [
        answer(f"u{n}", type="unanswerable", abstained=n < refused) for n in range(unanswerable)
    ]
    meta = {**META, "originals": True, "model": "m", "created": f"run-{next(RUN_DATES)}", **meta}
    return AnswerRun(meta=meta, metrics=answer_metrics(items, 0.0), items=items)


def runs(n=3, **kwargs):
    return [answer_run(**kwargs) for _ in range(n)]


def test_an_answer_candidate_that_cites_better_passes():
    verdict = answer_rule(runs(), runs(right=18))
    assert verdict["citation_recall_all"]["change"] == pytest.approx(0.4)
    assert verdict["citation_recall_all"]["ci"][0] > 0
    assert verdict["refused_unanswerable"]["b"] == 1.0 and verdict["passes"]


@pytest.mark.parametrize(
    "candidate",
    [
        {"right": 18, "refused": 2},  # refuses 2 of 4 unanswerable: below 9 of 12
        {"right": 18, "abstained": 2},  # answers 18 of 20 answerable: below 70 of 74
        {"right": 18, "extra": 2},  # precision 1/3 on the right answers: below 0.60
        {"right": 10},  # no gain
    ],
)
def test_an_answer_candidate_failing_one_term_fails(candidate):
    assert not answer_rule(runs(), runs(**candidate))["passes"]


def test_answer_rule_refuses_runs_on_different_items_or_inputs():
    short = runs()
    short[0] = short[0].model_copy(update={"items": short[0].items[:-1]})
    with pytest.raises(ValueError, match="items"):
        answer_rule(runs(), short)
    with pytest.raises(ValueError, match="manifest"):
        answer_rule(runs(), runs(manifest_sha256="other"))


# Review fixes: the thresholds hold at their boundary; the runs compared are comparable


def test_answer_rule_passes_at_exactly_70_of_74_answered_and_9_of_12_refused():
    base = runs(right=30, answerable=74, unanswerable=12, refused=10)
    edge = runs(right=60, abstained=4, answerable=74, unanswerable=12, refused=9)
    verdict = answer_rule(base, edge)
    assert verdict["answered_answerable"]["b"] == pytest.approx(70 / 74, abs=1e-4)
    assert verdict["refused_unanswerable"]["b"] == 0.75 and verdict["passes"]
    below = runs(right=60, abstained=5, answerable=74, unanswerable=12, refused=9)
    assert not answer_rule(base, below)["passes"]
    fewer_refused = runs(right=60, abstained=4, answerable=74, unanswerable=12, refused=8)
    assert not answer_rule(base, fewer_refused)["passes"]


def test_answer_rule_needs_three_distinct_runs_a_side():
    with pytest.raises(ValueError, match="three"):
        answer_rule(runs(1), runs(1, right=18))
    same = answer_run(right=18)
    with pytest.raises(ValueError, match="distinct"):
        answer_rule(runs(), [same, same, same])


def test_answer_rule_needs_runs_without_the_translations():
    with pytest.raises(ValueError, match="originals"):
        answer_rule(runs(), runs(right=18, originals=False))


def test_answer_rule_refuses_runs_with_another_setup():
    with pytest.raises(ValueError, match="model"):
        answer_rule(runs(), runs(right=18, model="other"))
    mixed = runs(2, right=18) + runs(1, right=18, passages=12)
    with pytest.raises(ValueError, match="passages"):
        answer_rule(runs(), mixed)
    verdict = answer_rule(runs(passages=8), runs(right=18, passages=12))
    assert verdict["passes"]
    assert verdict["setup"] == {
        "a": {"passages": 8, "search_max_recitals": None},
        "b": {"passages": 12, "search_max_recitals": None},
    }


def test_retrieval_rule_refuses_runs_on_other_items_or_setups():
    base = retrieval_run(dict.fromkeys(IDS, 0.5))
    with pytest.raises(ValueError, match="items"):
        retrieval_rule(base, retrieval_run(dict.fromkeys(IDS[:5], 1.0)), golden(IDS))
    with pytest.raises(ValueError, match="candidates"):
        retrieval_rule(base, retrieval_run(dict.fromkeys(IDS, 1.0), candidates=20), golden(IDS))
    not_answered = retrieval_run(dict.fromkeys(IDS, 1.0), as_answered=None)
    with pytest.raises(ValueError, match="as-answered"):
        retrieval_rule(base, not_answered, golden(IDS))
    new = retrieval_run(dict.fromkeys(IDS, 1.0), passages=12, search_max_recitals=2, shown_k=12)
    verdict = retrieval_rule(base, new, golden(IDS))
    assert verdict["passes"]
    assert verdict["setup"]["b"] == {"passages": 12, "search_max_recitals": 2}


# The confirmation on `test`: one run a side, against the baseline run


def on_test(**candidate):
    shown = (
        retrieval_run(dict.fromkeys(IDS, 0.5), split="test", passages=8),
        retrieval_run(
            dict.fromkeys(IDS, candidate.pop("shown", 1.0)), split="test", passages=12, shown_k=12
        ),
    )
    base = answer_run(right=14, split="test", originals=False, passages=8)
    new = answer_run(**{"split": "test", "originals": False, "passages": 12, **candidate})
    return test_rule(shown, base, new, golden(IDS))


@pytest.mark.parametrize(
    "candidate",
    [{"right": 18}, {"right": 14}, {"right": 18, "refused": 3}, {"right": 18, "abstained": 2}],
)
def test_a_candidate_confirmed_on_test_passes(candidate):
    assert on_test(**candidate)["passes"]


@pytest.mark.parametrize(
    "candidate",
    [
        {"right": 13},  # cites less
        {"right": 18, "refused": 2},  # answers two more unanswerable questions
        {"right": 18, "abstained": 3},  # refuses three more answerable ones
        {"right": 18, "extra": 2},  # precision below 0.60
        {"right": 18, "shown": 0.5},  # search does not show more
    ],
)
def test_a_candidate_failing_one_term_on_test_fails(candidate):
    assert not on_test(**candidate)["passes"]


def test_the_test_rule_refuses_dev_and_mixed_setups():
    with pytest.raises(ValueError, match="test split"):
        on_test(split="dev")
    with pytest.raises(ValueError, match="different setups"):
        on_test(right=18, passages=10)


# Golden v5: the candidate on the recital questions (design 2026-12-21-golden-v5)

RC = [f"rc-{n}" for n in range(4)]


def with_recitals(values, **meta):
    run = retrieval_run(values, **meta)
    items = [i.model_copy(update={"type": "recital"}) if i.id in RC else i for i in run.items]
    return run.model_copy(update={"items": items})


def gains_on_factual(recital_values):
    factual = {i: 1.0 if n < 6 else 0.5 for n, i in enumerate(IDS)}
    return with_recitals({**factual, **recital_values}, passages=12, search_max_recitals=2)


BASE = {**dict.fromkeys(IDS, 0.5), **dict.fromkeys(RC, 1.0)}


def test_recital_rule_passes_when_the_recitals_hold_and_retrieval_passes():
    verdict = recital_rule(with_recitals(BASE), gains_on_factual(dict.fromkeys(RC, 1.0)),
                           golden(IDS + RC))  # fmt: skip
    assert verdict["passes"] and verdict["retrieval"]["passes"]
    assert verdict["recitals"]["n"] == 4 and verdict["recitals"]["change"] == 0
    assert verdict["recitals"]["lost_ids"] == []


def test_recital_rule_fails_and_names_the_recital_items_that_lose():
    new = gains_on_factual({**dict.fromkeys(RC, 1.0), "rc-2": 0.0})
    verdict = recital_rule(with_recitals(BASE), new, golden(IDS + RC))
    assert not verdict["passes"] and verdict["recitals"]["change"] < 0
    assert verdict["recitals"]["lost_ids"] == ["rc-2"]


def test_recital_rule_fails_when_retrieval_fails_elsewhere():
    new = with_recitals({**dict.fromkeys(IDS, 0.5), "qa-0": 0.0, **dict.fromkeys(RC, 1.0)})
    verdict = recital_rule(with_recitals(BASE), new, golden(IDS + RC))
    assert verdict["recitals"]["change"] == 0 and not verdict["passes"]


def test_recital_rule_refuses_runs_without_recital_items():
    with pytest.raises(ValueError, match="recital"):
        recital_rule(retrieval_run(dict.fromkeys(IDS, 0.5)),
                     retrieval_run(dict.fromkeys(IDS, 1.0)), golden(IDS))  # fmt: skip
