from navigator.eval.rerank_bench import (
    FIXED_QUESTIONS,
    agreement,
    bench_order,
    ranked_provisions,
    summarize,
)


def test_bench_order_rotates_so_no_variant_is_always_first():
    order = bench_order(3, ["a", "b", "c"])
    assert order == [["a", "b", "c"], ["b", "c", "a"], ["c", "a", "b"]]


def test_agreement_same_order_and_swapped_tail():
    ref = [float(50 - i) for i in range(50)]
    assert agreement(ref, ref) == {"spearman": 1.0, "same_top8": True, "same_top5_order": True}
    swapped = ref.copy()
    swapped[3], swapped[4] = swapped[4], swapped[3]  # order inside the top 5 changes
    a = agreement(ref, swapped)
    assert a["same_top8"] is True and a["same_top5_order"] is False and a["spearman"] < 1.0
    out = ref.copy()
    out[7], out[8] = out[8], out[7]  # a different chunk enters the top 8
    assert agreement(ref, out)["same_top8"] is False


def test_ranked_provisions_and_summary():
    assert ranked_provisions(["x", "y", "z"], [0.1, 0.9, 0.5]) == ["y", "z", "x"]
    s = summarize(
        "v", ref_scores=[[0.9, 0.1]], scores=[[0.8, 0.2]], ms=[100.0],
        expected=[["x"]], provision_ids=[["x", "y"]], ref_p50=200.0,
    )  # fmt: skip
    assert s["n"] == 1 and s["p50_ms"] == 100.0
    assert s["recall@5"] == 1.0 and s["mrr"] == 1.0
    assert s["speedup_p50"] == 2.0 and s["same_top8_share"] == 1.0


def test_fixed_questions_include_an_unrelated_one():
    assert FIXED_QUESTIONS[0] == ("What is the capital of France?", "en")
    assert {lang for _, lang in FIXED_QUESTIONS} == {"en", "it"}
