"""The gate for the answer context (design `docs/superpowers/specs/2026-12-21-answer-context-
design.md`), fixed in code before the runs it judges.

The candidate (more passages, a recital cap) must first show more of the expected
provisions to the model without losing any (retrieval rule, no model), then make the model
cite more of them over three runs a side without answering what it should refuse (answer
rule). The thresholds come from the committed `dev` runs of today's configuration: they
refuse 10 of 12 unanswerable questions and answer 70-72 of 74 answerable ones."""

import json
from typing import Any

import numpy as np

from navigator.eval.answers import AnswerRun, answer_outcomes
from navigator.eval.gate import SAME_INPUTS
from navigator.eval.retrieval import EvalRun, paired_change, question_groups
from navigator.eval.stats import paired_bootstrap_diff
from navigator.golden.schema import GoldenItem

REFUSED_MIN = 9 / 12  # unanswerable questions refused, mean over the runs
ANSWERED_MIN = 70 / 74  # answerable questions answered, mean over the runs
PRECISION_MIN = 0.60  # citation precision, mean over the runs
RUNS = 3  # answer runs a side: runs of one configuration differ by 1-3 items
TEST_REFUSED_DROP = 1  # `test`, one run a side: unanswerable questions it may stop refusing
TEST_ANSWERED_DROP = 2  # and answerable ones it may stop answering
EPS = 1e-9  # the shares are compared unrounded: 70 of 74 is exactly ANSWERED_MIN

# What the candidate changes; everything else in the runs' meta must match
CANDIDATE = {"passages", "search_max_recitals"}
# Meta that differs between two runs of one setup
RETRIEVAL_RUN = {"ks", "shown_k", "date", "git_sha", "rescored_from_golden", "not_retrieved"}
ANSWER_RUN = {"created", "git_sha"}


def _same_inputs(runs: list[dict[str, Any]]) -> None:
    for key in SAME_INPUTS:
        values = {meta.get(key) for meta in runs}
        if len(values) > 1:
            raise ValueError(
                f"{key.removesuffix('_sha256')} differs between the runs "
                f"({sorted(map(str, values))}): runs on different inputs are not comparable"
            )


def _same_setup(metas: list[dict[str, Any]], free: set[str]) -> None:
    """Every meta key outside `free` has one value across the runs."""
    for key in sorted({k for meta in metas for k in meta} - free):
        values = {json.dumps(meta.get(key), sort_keys=True) for meta in metas}
        if len(values) > 1:
            raise ValueError(f"{key} differs between the runs ({sorted(values)}): not one setup")


def _setup(meta: dict[str, Any]) -> dict[str, Any]:
    return {key: meta.get(key) for key in sorted(CANDIDATE)}


def retrieval_rule(base: EvalRun, new: EvalRun, golden: list[GoldenItem]) -> dict[str, Any]:
    """`recall@shown` of `new` against `base`, paired over questions: passes if it rises,
    its 95 % interval lies above 0 and no item loses. The two runs must score the same
    items with the same setup but for the passages and the recital cap."""
    if any(
        not run.meta.get("as_answered") or "recall@shown" not in run.metrics for run in (base, new)
    ):
        raise ValueError("both runs need recall@shown: make them with eval retrieval --as-answered")
    _same_inputs([base.meta, new.meta])
    if {r.id for r in base.items} != {r.id for r in new.items}:
        raise ValueError("the runs scored different items: use the same split, language, subset")
    _same_setup([base.meta, new.meta], RETRIEVAL_RUN | CANDIDATE)
    change = paired_change(base, new, key="recall@shown", groups=question_groups(golden))
    passes = change["change"] > 0 and change["ci"][0] > 0 and change["lost"] == 0
    setup = {"a": _setup(base.meta), "b": _setup(new.meta)}
    return {**change, "setup": setup, "passes": bool(passes)}


def recital_rule(base: EvalRun, new: EvalRun, golden: list[GoldenItem]) -> dict[str, Any]:
    """Golden v5 (design `docs/superpowers/specs/2026-12-21-golden-v5-design.md`), fixed
    before its runs: on the recital questions the mean `recall@shown` must not fall, and
    the retrieval rule must still pass on every item. The retrieval rule already forbids
    any item to lose, so the recital clause adds a separate view of those items: their
    numbers and the ids that lose."""
    retrieval = retrieval_rule(base, new, golden)  # refuses runs that are not comparable
    recitals = paired_change(
        base, new, key="recall@shown", type="recital", groups=question_groups(golden)
    )
    if not recitals.get("n"):
        raise ValueError("the runs hold no recital item: score them on golden v5 or later")
    before = {r.id: r.recall["recall@shown"] for r in base.items if r.type == "recital"}
    lost_ids = sorted(
        r.id for r in new.items
        if r.type == "recital" and r.recall["recall@shown"] < before[r.id] - EPS
    )  # fmt: skip
    passes = recitals["change"] >= -EPS and retrieval["passes"]
    return {
        "recitals": {**recitals, "lost_ids": lost_ids},
        "retrieval": retrieval,
        "passes": bool(passes),
    }


def _per_item(runs: list[AnswerRun], outcome: str) -> dict[str, float]:
    """Mean over the runs of one per-item outcome."""
    values = [answer_outcomes(run.items, run.threshold)[outcome] for run in runs]
    return {i: float(np.mean([float(v[i]) for v in values])) for i in values[0]}


def _mean_metric(runs: list[AnswerRun], key: str) -> float | None:
    values = [run.metrics.get(key) for run in runs]
    return None if any(v is None for v in values) else round(float(np.mean(values)), 4)


def answer_rule(base: list[AnswerRun], new: list[AnswerRun]) -> dict[str, Any]:
    """Three answer runs a side on the same items: passes if the mean citation recall over
    all answerable items rises with a paired 95 % interval above 0, and the candidate's
    runs refuse at least 9 of 12 unanswerable questions, answer at least 70 of 74
    answerable ones and keep citation precision at 0.60 or more, on average."""
    runs = base + new
    if len(base) < RUNS or len(new) < RUNS:
        raise ValueError(
            f"the answer rule needs {RUNS} runs a side (three), not {len(base)} and {len(new)}"
        )
    if any(not run.meta.get("originals") for run in runs):
        raise ValueError("the answer rule takes runs made with eval answers --originals")
    for side in (base, new):
        if len({run.meta.get("created") for run in side}) < len(side):
            raise ValueError("the runs of a side must be distinct runs, not one file twice")
    out = _compare_answers(base, new)
    recall, precision = out["citation_recall_all"], out["citation_precision"]
    passes = (
        recall["change"] > 0
        and recall["ci"][0] > 0
        and _share(new, "refused_unanswerable") >= REFUSED_MIN - EPS
        and _share(new, "answered_answerable") >= ANSWERED_MIN - EPS
        and (precision["b"] or 0.0) >= PRECISION_MIN - EPS
    )
    return {**out, "passes": bool(passes)}


def test_rule(
    retrieval: tuple[EvalRun, EvalRun], base: AnswerRun, new: AnswerRun, golden: list[GoldenItem]
) -> dict[str, Any]:
    """Confirmation on `test`, one answer run a side, for a candidate that passed on `dev`:
    the retrieval rule holds on `test`; citation recall over all answerable items does not
    fall (its interval is reported, not required: one run a side); at most one more
    unanswerable question is answered and at most two more answerable ones are refused than
    in the baseline run; citation precision stays at 0.60 or more."""
    runs = [*retrieval, base, new]
    if any(run.meta.get("split") != "test" for run in runs):
        raise ValueError("the test rule takes runs on the test split")
    if any(run.meta.get("limit") for run in (base, new)):
        raise ValueError("a --limit run is a smoke check, not a confirmation")
    shown = retrieval_rule(*retrieval, golden)
    _same_inputs([run.meta for run in runs])
    out = _compare_answers([base], [new])
    if shown["setup"] != out["setup"]:
        raise ValueError("the retrieval runs and the answer runs have different setups")

    def count(run: AnswerRun, outcome: str) -> int:
        return sum(answer_outcomes(run.items, run.threshold)[outcome].values())

    drops = {key: count(base, key) - count(new, key)
             for key in ("refused_unanswerable", "answered_answerable")}  # fmt: skip
    passes = (
        shown["passes"]
        and out["citation_recall_all"]["change"] >= -EPS
        and drops["refused_unanswerable"] <= TEST_REFUSED_DROP
        and drops["answered_answerable"] <= TEST_ANSWERED_DROP
        and (out["citation_precision"]["b"] or 0.0) >= PRECISION_MIN - EPS
    )
    return {"retrieval": shown, **out, "drops": drops, "passes": bool(passes)}


test_rule.__test__ = False  # a rule, not a pytest test


def _share(runs: list[AnswerRun], outcome: str) -> float:
    return float(np.mean(list(_per_item(runs, outcome).values())))


def _compare_answers(base: list[AnswerRun], new: list[AnswerRun]) -> dict[str, Any]:
    """The numbers of two sides of answer runs, after checking that they are comparable."""
    runs = base + new
    _same_inputs([run.meta for run in runs])
    for side in (base, new):
        _same_setup([run.meta for run in side], ANSWER_RUN)
    _same_setup([run.meta for run in runs], ANSWER_RUN | CANDIDATE)
    if len({run.threshold for run in runs}) > 1:
        raise ValueError("the runs are reported at different thresholds")
    if (
        any(not run.items for run in runs)
        or len({tuple(sorted(i.id for i in run.items)) for run in runs}) > 1
    ):
        raise ValueError("the runs answered different items: use the same split and options")
    a, b = _per_item(base, "citation_recall_all"), _per_item(new, "citation_recall_all")
    shared = sorted(a)
    xs, ys = [a[i] for i in shared], [b[i] for i in shared]
    recall = {
        "n": len(shared),
        "a": round(float(np.mean(xs)), 4),
        "b": round(float(np.mean(ys)), 4),
        "change": round(float(np.mean(ys) - np.mean(xs)), 4),
        "ci": paired_bootstrap_diff(ys, xs),
        "lost": sum(y < x for x, y in zip(xs, ys, strict=True)),
        "gained": sum(y > x for x, y in zip(xs, ys, strict=True)),
    }
    shares = {
        key: {side: round(_share(runs_, key), 4) for side, runs_ in (("a", base), ("b", new))}
        for key in ("refused_unanswerable", "answered_answerable")
    }
    precision = {side: _mean_metric(runs_, "citation_precision")
                 for side, runs_ in (("a", base), ("b", new))}  # fmt: skip
    first_token = {side: _mean_metric(runs_, "first_token_p50_ms")
                   for side, runs_ in (("a", base), ("b", new))}  # fmt: skip
    return {
        "runs": {"a": len(base), "b": len(new)},
        "setup": {"a": _setup(base[0].meta), "b": _setup(new[0].meta)},
        "citation_recall_all": recall,
        **shares,
        "citation_precision": precision,
        "first_token_p50_ms": first_token,
    }
