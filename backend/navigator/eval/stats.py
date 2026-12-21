"""How much a number can be trusted: 95 % intervals and paired comparisons.

The golden set is small (63 `dev` items, 158 `test` items), so a one-item difference is
often noise. Proportions get a Wilson interval; per-item scores (recall, reciprocal rank)
get a percentile bootstrap with a fixed seed, so the report is reproducible. Two runs on
the same items are compared item by item: McNemar's exact test for a yes/no outcome, a
paired bootstrap for the difference of a score.
"""

from math import comb, sqrt

import numpy as np

Z95 = 1.959964
BOOTSTRAP = 2000
SEED = 0


def wilson(successes: int, n: int, z: float = Z95) -> tuple[float, float] | None:
    """Wilson score interval for `successes` out of `n`; None when there are no items."""
    if n == 0:
        return None
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def _percentiles(samples: np.ndarray) -> tuple[float, float]:
    lo, hi = np.percentile(samples, [2.5, 97.5])
    return round(float(lo), 4), round(float(hi), 4)


def bootstrap_ci(values: list[float], seed: int = SEED) -> tuple[float, float] | None:
    """95 % percentile-bootstrap interval of the mean of per-item scores."""
    if not values:
        return None
    data = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = data[rng.integers(0, len(data), size=(BOOTSTRAP, len(data)))].mean(axis=1)
    return _percentiles(means)


def paired_bootstrap_diff(
    a: list[float], b: list[float], seed: int = SEED, groups: list[str] | None = None
) -> tuple[float, float]:
    """95 % interval of mean(a - b) over the same items, resampling items in pairs. With
    `groups` (one key per item), whole groups are resampled: the same question asked in
    two languages is one observation, not two."""
    if len(a) != len(b):
        raise ValueError("paired scores need the same items in both runs")
    if groups is not None and len(groups) != len(a):
        raise ValueError("groups need one key per item")
    diff = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    rng = np.random.default_rng(seed)
    if groups is None:
        means = diff[rng.integers(0, len(diff), size=(BOOTSTRAP, len(diff)))].mean(axis=1)
        return _percentiles(means)
    keys = {key: n for n, key in enumerate(dict.fromkeys(groups))}
    sums, counts = np.zeros(len(keys)), np.zeros(len(keys))
    for key, d in zip(groups, diff, strict=True):
        sums[keys[key]] += d
        counts[keys[key]] += 1
    draw = rng.integers(0, len(keys), size=(BOOTSTRAP, len(keys)))
    return _percentiles(sums[draw].sum(axis=1) / counts[draw].sum(axis=1))


def mcnemar(a: list[bool], b: list[bool]) -> dict[str, float]:
    """Exact McNemar test on paired yes/no outcomes: only the items where the runs
    disagree count. `p` is the two-sided binomial probability of a split at least this
    uneven if neither run were better."""
    if len(a) != len(b):
        raise ValueError("paired outcomes need the same items in both runs")
    a_only = sum(1 for x, y in zip(a, b, strict=True) if x and not y)
    b_only = sum(1 for x, y in zip(a, b, strict=True) if y and not x)
    n = a_only + b_only
    if n == 0:
        return {"a_only": 0, "b_only": 0, "p": 1.0}
    tail = sum(comb(n, k) for k in range(min(a_only, b_only) + 1)) / 2**n
    return {"a_only": a_only, "b_only": b_only, "p": round(min(1.0, 2 * tail), 4)}


def cohen_kappa(a: list[bool], b: list[bool]) -> float | None:
    """Agreement of two raters on yes/no labels, corrected for chance; None when it is
    undefined (no items, or both raters always give the same single label)."""
    if len(a) != len(b):
        raise ValueError("kappa needs the same items from both raters")
    n = len(a)
    if n == 0:
        return None
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    pa, pb = sum(a) / n, sum(b) / n
    chance = pa * pb + (1 - pa) * (1 - pb)
    if chance == 1:
        return None
    return round((observed - chance) / (1 - chance), 4)
