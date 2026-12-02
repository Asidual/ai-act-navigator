"""Regression gate: a run must not fall below the committed baseline."""

from navigator.eval.retrieval import EvalRun

GATED_METRICS = ("recall@5", "mrr")
SAME_INPUTS = ("golden_sha256", "manifest_sha256")


def check_gate(run: EvalRun, baseline: EvalRun, tolerance: float = 0.02) -> list[str]:
    """Reasons the run fails the gate; an empty list means it passes."""
    failures: list[str] = []
    for key in SAME_INPUTS:
        if run.meta.get(key) != baseline.meta.get(key):
            what = key.removesuffix("_sha256")
            failures.append(
                f"{what} differs from the baseline ({run.meta.get(key)} vs "
                f"{baseline.meta.get(key)}): runs on different inputs are not comparable"
            )
    for metric in GATED_METRICS:
        new, old = run.metrics.get(metric), baseline.metrics.get(metric)
        if new is None or old is None:
            failures.append(f"{metric} missing from the run or the baseline")
        elif new < old - tolerance:
            failures.append(f"{metric} dropped from {old:.4f} to {new:.4f} (tolerance {tolerance})")
    return failures
