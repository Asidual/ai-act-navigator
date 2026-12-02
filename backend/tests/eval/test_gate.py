from navigator.eval.gate import check_gate
from navigator.eval.retrieval import EvalRun


def run(recall5: float = 0.80, mrr: float = 0.60, golden: str = "g1", manifest: str = "m1"):
    return EvalRun(
        meta={"golden_sha256": golden, "manifest_sha256": manifest, "mode": "hybrid_rerank"},
        metrics={"n": 40, "recall@5": recall5, "mrr": mrr},
    )


def test_gate_fails_on_drop():
    failures = check_gate(run(recall5=0.75), run(), tolerance=0.02)
    assert len(failures) == 1 and "recall@5" in failures[0]
    assert check_gate(run(mrr=0.55), run(), tolerance=0.02)


def test_gate_passes_within_tolerance():
    assert check_gate(run(recall5=0.79, mrr=0.585), run(), tolerance=0.02) == []
    assert check_gate(run(recall5=0.90, mrr=0.70), run(), tolerance=0.02) == []


def test_gate_fails_on_changed_golden():
    failures = check_gate(run(golden="g2"), run(), tolerance=0.02)
    assert any("golden" in f for f in failures)


def test_gate_fails_on_changed_manifest():
    failures = check_gate(run(manifest="m2"), run(), tolerance=0.02)
    assert any("manifest" in f for f in failures)


def test_gate_tolerates_one_item_flip():
    # 40 items: one item losing its only expected provision moves recall@5 by 1/40 = 0.025
    assert check_gate(run(recall5=0.775), run(), tolerance=0.02) == []
    assert check_gate(run(recall5=0.75), run(), tolerance=0.02)  # two items: a regression
