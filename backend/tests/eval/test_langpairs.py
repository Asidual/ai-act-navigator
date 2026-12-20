import pytest

from navigator.eval.langpairs import LangPair, lang_pairs, pair_report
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


def r(gid, lang, recall5, rr, stages=None, expected=(A,)):
    return ItemResult(
        id=gid, lang=lang, type="factual", expected=list(expected), hits=[], first_rank=None,
        recall={"recall@5": recall5}, rr=rr, timings_ms={},
        stages=found(1, expected) if stages is None else stages,
    )  # fmt: skip


def run(*items):
    return EvalRun(items=list(items))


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
