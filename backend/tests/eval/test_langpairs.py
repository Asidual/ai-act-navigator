import pytest

from navigator.eval.langpairs import LangPair, adoption_rule, dev_gate, lang_pairs, pair_report
from navigator.eval.retrieval import EvalRun, ItemResult
from navigator.golden.schema import GoldenItem, split_for

A, B = "aia/art_5", "aia/art_6"


def g(gid, lang, status="approved", expected=(A,), translation_of=None):
    return GoldenItem(
        id=gid, lang=lang, question=f"question {gid}", type="factual",
        expected_provisions=list(expected), status=status, split=split_for(gid),
        origin="translated" if translation_of else "generated", translation_of=translation_of,
        reference_answer="answer",
    )  # fmt: skip


def pair(src_id, src_lang, status="approved", tr_status="approved", expected=(A,)):
    other = "it" if src_lang == "en" else "en"
    return [
        g(src_id, src_lang, status, expected),
        g(f"tr-{src_id}", other, tr_status, expected, translation_of=src_id),
    ]


def found(rank, expected=(A,)):
    """Stage ranks with every expected provision at `rank` in every stage."""
    return {s: dict.fromkeys(expected, rank) for s in ("dense", "lexical", "fused", "rerank")}


def final_hits(stages):
    """Final hits in the order of the rerank ranks (a run without expansion); provisions on
    one rank take the next places."""
    hits: list[str] = []
    ranked = sorted((k, p) for p, k in (stages or {}).get("rerank", {}).items() if k)
    for k, pid in ranked:
        hits += [f"aia/other_{i}" for i in range(len(hits), k - 1)]
        hits.append(pid)
    return hits


def r(gid, lang, recall5, rr, stages=None, expected=(A,), type_="factual", hits=None):
    stages = found(1, expected) if stages is None else stages
    return ItemResult(
        id=gid, lang=lang, type=type_, expected=list(expected),
        hits=final_hits(stages) if hits is None else hits, first_rank=None,
        recall={"recall@5": recall5}, rr=rr, timings_ms={}, stages=stages,
    )  # fmt: skip


def run(*items, **meta):
    return EvalRun(items=list(items), meta=meta)


def test_pairs_are_approved_translations_with_approved_sources():
    golden = (
        pair("qa-0001", "en")
        + pair("qa-0002", "it")
        + pair("qa-0003", "en", tr_status="rejected")
        + pair("qa-0004", "en", status="rejected")
    )
    assert lang_pairs(golden) == [
        LangPair(source="qa-0001", translation="tr-qa-0001", direction="en>it"),
        LangPair(source="qa-0002", translation="tr-qa-0002", direction="it>en"),
    ]


def test_group_means_and_difference():
    golden = pair("qa-0001", "en") + pair("qa-0002", "it")
    no_dense = {**found(1), "dense": {A: None}}
    report = pair_report(
        run(
            r("qa-0001", "en", 1.0, 1.0),
            r("tr-qa-0001", "it", 0.0, 0.0, stages=no_dense),
            r("qa-0002", "it", 1.0, 0.5),
            r("tr-qa-0002", "en", 1.0, 0.5),
        ),
        golden,
    )
    every = report["groups"]["all"]
    assert report["n_pairs"] == 2 and every["n"] == 2
    assert every["recall@5"]["en"] == 1.0 and every["recall@5"]["it"] == 0.5
    assert every["recall@5"]["diff"] == -0.5
    lo, hi = every["recall@5"]["ci"]
    assert lo <= -0.5 <= hi
    assert every["mrr"] == {**every["mrr"], "en": 0.75, "it": 0.25, "diff": -0.5}
    assert every["dense@50"]["en"] == 1.0 and every["dense@50"]["it"] == 0.5
    assert every["all5_mcnemar"]["a_only"] == 1  # English alone finds all in the top 5


def test_direction_groups_split_the_pairs():
    golden = pair("qa-0001", "en") + pair("qa-0002", "it")
    report = pair_report(
        run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1),
            r("qa-0002", "it", 0, 0), r("tr-qa-0002", "en", 1, 1)),
        golden,
    )  # fmt: skip
    assert report["groups"]["en>it"]["n"] == 1 and report["groups"]["it>en"]["n"] == 1
    assert report["groups"]["en>it"]["recall@5"]["diff"] == 0.0
    assert report["groups"]["it>en"]["recall@5"]["diff"] == -1.0


def test_pairs_are_also_grouped_by_question_type():
    golden = pair("qa-0001", "en") + pair("qa-0002", "en")
    report = pair_report(
        run(
            r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1),
            r("qa-0002", "en", 1, 1, type_="multi_hop"),
            r("tr-qa-0002", "it", 0.5, 1, type_="multi_hop"),
        ),
        golden,
    )  # fmt: skip
    assert report["groups"]["factual"]["n"] == 1
    assert report["groups"]["multi_hop"]["recall@5"]["it"] == 0.5


def test_translated_side_is_compared_with_the_original():
    golden = pair("qa-0001", "en") + pair("qa-0002", "it")
    report = pair_report(
        run(
            r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 0, 0),
            r("qa-0002", "it", 1, 1), r("tr-qa-0002", "en", 0.5, 0.5),
        ),
        golden,
    )  # fmt: skip
    t = report["translation"]
    assert t["n"] == 2
    assert (t["recall@5"]["original"], t["recall@5"]["translated"]) == (1.0, 0.25)
    assert t["recall@5"]["diff"] == -0.75 and len(t["mrr"]["ci"]) == 2


def test_a_stage_beyond_the_window_counts_as_missed():
    golden = pair("qa-0001", "en")
    report = pair_report(
        run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1, stages=found(51))), golden
    )
    assert report["groups"]["all"]["fused@50"]["it"] == 0.0


def test_loss_is_classified_by_stage():
    expected = (A, B)
    golden = pair("qa-0001", "en", expected=expected)
    it_stages = {
        "dense": {A: None, B: 30},
        "lexical": {A: None, B: None},
        "fused": {A: None, B: 7},
        "rerank": {A: None, B: 9},
    }
    report = pair_report(
        run(
            r("qa-0001", "en", 1.0, 1.0, expected=expected, stages=found(1, expected)),
            r("tr-qa-0001", "it", 0.0, 0.0, expected=expected, stages=it_stages),
        ),
        golden,
    )
    [loss] = report["losses"]
    assert (loss["en_id"], loss["it_id"], loss["direction"]) == ("qa-0001", "tr-qa-0001", "en>it")
    assert loss["it_lost_at"] == {A: "candidates", B: "rerank"}
    assert loss["it_question"] == "question tr-qa-0001" and loss["it_stages"] == it_stages


def test_a_provision_english_misses_too_is_not_an_italian_loss():
    expected = (A, B)
    golden = pair("qa-0001", "en", expected=expected)
    en_stages = found(1, expected) | {"rerank": {A: 2, B: 12}}  # English misses B too
    it_stages = found(1, expected) | {"fused": {A: 9, B: None}, "rerank": {A: 8, B: None}}
    report = pair_report(
        run(
            r("qa-0001", "en", 0.5, 0.5, expected=expected, stages=en_stages),
            r("tr-qa-0001", "it", 0.0, 0.0, expected=expected, stages=it_stages),
        ),
        golden,
    )
    [loss] = report["losses"]
    assert loss["it_lost_at"] == {A: "rerank"}


def test_no_loss_when_italian_does_as_well():
    golden = pair("qa-0001", "en")
    report = pair_report(run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 0.5)), golden)
    assert report["losses"] == []


def test_pair_not_scored_on_both_sides_is_skipped():
    golden = pair("qa-0001", "en") + pair("qa-0002", "en")
    report = pair_report(
        run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1), r("qa-0002", "en", 1, 1)),
        golden,
    )
    assert report["n_pairs"] == 1 and report["skipped"] == ["tr-qa-0002"]


def test_run_without_stages_is_refused():
    golden = pair("qa-0001", "en")
    plain = run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1))
    plain.items[1].stages = None
    with pytest.raises(ValueError, match="--stages"):
        pair_report(plain, golden)


def test_a_provision_pinned_into_the_final_top_5_is_not_lost():
    expected = (A, B)
    golden = pair("qa-0001", "en", expected=expected)
    it_stages = found(1, expected) | {"fused": {A: 3, B: 7}, "rerank": {A: 9, B: 12}}
    pinned = ["aia/other", "aia/other", "aia/other", A, "aia/other"]  # expansion pinned A
    report = pair_report(
        run(
            r("qa-0001", "en", 1.0, 1.0, expected=expected),
            r("tr-qa-0001", "it", 0.5, 0.25, expected=expected, stages=it_stages, hits=pinned),
        ),
        golden,
    )
    [loss] = report["losses"]
    assert loss["it_lost_at"] == {B: "rerank"}


def test_run_without_a_rerank_stage_is_refused():
    golden = pair("qa-0001", "en")
    stages = {s: {A: 1} for s in ("dense", "lexical", "fused")}  # a hybrid run, no rerank
    hybrid = run(
        r("qa-0001", "en", 1, 1, stages=stages), r("tr-qa-0001", "it", 1, 1, stages=stages)
    )
    with pytest.raises(ValueError, match="hybrid_rerank"):
        pair_report(hybrid, golden)


def test_pairs_left_out_by_the_audit_are_listed_as_skipped():
    golden = pair("qa-0001", "en") + pair("qa-0002", "en", tr_status="rejected")
    report = pair_report(run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1)), golden)
    assert report["skipped"] == ["tr-qa-0002"]


def test_window_defaults_to_the_runs_candidates():
    golden = pair("qa-0001", "en")
    report = pair_report(
        run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1), candidates=20), golden
    )
    assert report["within"] == 20 and "dense@20" in report["groups"]["all"]


def test_a_run_scored_on_another_golden_set_is_refused():
    golden = pair("qa-0001", "en")
    old = run(r("qa-0001", "en", 1, 1), r("tr-qa-0001", "it", 1, 1), golden_sha256="old")
    with pytest.raises(ValueError, match="rescore"):
        pair_report(old, golden, golden_sha="new")


# The dev gate and the test adoption rule (design, "Calls made after the builder check")


def runs(changes, golden_extra=()):
    """Two runs over the given items: (id, lang, origin, recall@5 before, after)."""
    base, new, golden = [], [], list(golden_extra)
    for gid, lang, origin, before, after in changes:
        base.append(r(gid, lang, before, before))
        new.append(r(gid, lang, after, after))
        golden.append(
            g(gid, lang, translation_of=gid.removeprefix("tr-") if origin == "translated" else None)
        )
    return EvalRun(items=base), EvalRun(items=new), golden


def test_gate_passes_at_exactly_two_italian_items():
    base, new, golden = runs([
        ("qa-0001", "it", "generated", 0, 1), ("tr-qa-0002", "it", "translated", 0, 1),
        ("qa-0003", "en", "generated", 1, 1),
    ])  # fmt: skip
    gate = dev_gate(base, new, golden)
    assert gate == {"it_net": 2.0, "it_originals_net": 1.0, "en_gross_loss": 0.0, "passes": True}


def test_gate_fails_below_two_italian_items():
    base, new, golden = runs([
        ("qa-0001", "it", "generated", 0, 1), ("tr-qa-0002", "it", "translated", 0, 0.5),
    ])  # fmt: skip
    gate = dev_gate(base, new, golden)
    assert gate["it_net"] == 1.5 and gate["passes"] is False


def test_gate_counts_a_half_multi_hop_gain_as_half():
    base, new, golden = runs([
        ("qa-0001", "it", "generated", 0, 1), ("tr-qa-0002", "it", "translated", 0, 0.5),
        ("tr-qa-0003", "it", "translated", 0.5, 1),
    ])  # fmt: skip
    assert dev_gate(base, new, golden)["it_net"] == 2.0


def test_gate_fails_when_italian_originals_lose():
    base, new, golden = runs([
        ("tr-qa-0001", "it", "translated", 0, 1), ("tr-qa-0002", "it", "translated", 0, 1),
        ("tr-qa-0003", "it", "translated", 0, 1), ("qa-0004", "it", "generated", 1, 0.5),
    ])  # fmt: skip
    gate = dev_gate(base, new, golden)
    assert gate["it_net"] == 2.5 and gate["it_originals_net"] == -0.5
    assert gate["passes"] is False


def test_gate_counts_english_losses_gross():
    italian = [("qa-0001", "it", "generated", 0, 1), ("qa-0002", "it", "generated", 0, 1)]
    base, new, golden = runs(italian + [
        ("qa-0003", "en", "generated", 1, 0), ("qa-0004", "en", "generated", 0, 1),
    ])  # fmt: skip
    gate = dev_gate(base, new, golden)
    assert gate["en_gross_loss"] == 1.0 and gate["passes"] is True  # a gain does not offset
    base, new, golden = runs(italian + [
        ("qa-0003", "en", "generated", 1, 0), ("qa-0004", "en", "generated", 1, 0.5),
    ])  # fmt: skip
    assert dev_gate(base, new, golden)["en_gross_loss"] == 1.5
    assert dev_gate(base, new, golden)["passes"] is False


def test_adoption_needs_the_interval_above_zero():
    up = [(f"qa-{n:04d}", "it", "generated", 0, 1) for n in range(1, 11)]
    base, new, _ = runs(up)
    rule = adoption_rule(base, new, "it")
    assert rule["n"] == 10 and rule["change"] == 1.0 and rule["ci"][0] > 0
    assert rule["adopted"] is True
    mixed = [(f"qa-{n:04d}", "it", "generated", n % 2, (n + 1) % 2) for n in range(1, 11)]
    base, new, _ = runs(mixed)
    rule = adoption_rule(base, new, "it")
    assert rule["ci"][0] <= 0 and rule["adopted"] is False


def test_adoption_fails_when_the_other_language_loses_more_than_one_item():
    up = [(f"qa-{n:04d}", "it", "generated", 0, 1) for n in range(1, 11)]
    down = [("qa-0101", "en", "generated", 1, 0), ("qa-0102", "en", "generated", 1, 0.5)]
    base, new, _ = runs(up + down)
    rule = adoption_rule(base, new, "it")
    assert rule["other_gross_loss"] == 1.5 and rule["adopted"] is False


def test_gate_and_rule_refuse_runs_on_different_inputs():
    base, new, golden = runs([("qa-0001", "it", "generated", 0, 1)])
    base.meta, new.meta = {"golden_sha256": "a"}, {"golden_sha256": "b"}
    with pytest.raises(ValueError, match="golden"):
        dev_gate(base, new, golden)
    with pytest.raises(ValueError, match="golden"):
        adoption_rule(base, new, "it")
