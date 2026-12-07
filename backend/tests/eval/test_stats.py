import pytest

from navigator.eval.stats import bootstrap_ci, mcnemar, paired_bootstrap_diff, wilson


def test_wilson_interval_for_a_proportion():
    lo, hi = wilson(26, 32)
    assert lo == pytest.approx(0.647, abs=0.001) and hi == pytest.approx(0.911, abs=0.001)
    assert wilson(0, 0) is None
    lo, hi = wilson(32, 32)
    assert hi == 1.0 and lo < 1.0  # never a zero-width interval at the edge


def test_bootstrap_interval_is_reproducible_and_brackets_the_mean():
    values = [0.0, 0.5, 1.0, 1.0, 0.5, 1.0, 0.0, 1.0]
    lo, hi = bootstrap_ci(values)
    assert lo < sum(values) / len(values) < hi
    assert bootstrap_ci(values) == (lo, hi)  # fixed seed
    assert bootstrap_ci([0.7] * 5) == (0.7, 0.7)
    assert bootstrap_ci([]) is None


def test_mcnemar_counts_only_the_items_where_the_runs_disagree():
    a = [True] * 5 + [True, False]
    b = [False] * 5 + [True, False]
    result = mcnemar(a, b)
    assert (result["a_only"], result["b_only"]) == (5, 0)
    assert result["p"] == pytest.approx(0.0625)  # exact two-sided binomial, 2 * 0.5**5
    assert mcnemar([True, False], [False, True])["p"] == 1.0
    assert mcnemar([True], [True])["p"] == 1.0  # no disagreement at all


def test_paired_bootstrap_difference():
    assert paired_bootstrap_diff([1.0, 0.5, 1.0], [0.5, 0.0, 0.5]) == (0.5, 0.5)
    lo, hi = paired_bootstrap_diff([1, 0, 1, 1, 0, 1], [1, 1, 0, 1, 0, 0])
    assert lo < 1 / 6 < hi
    with pytest.raises(ValueError):
        paired_bootstrap_diff([1.0], [1.0, 0.0])


def test_cohen_kappa_corrects_agreement_for_chance():
    from navigator.eval.stats import cohen_kappa

    assert cohen_kappa([True, True, False, False], [True, False, False, False]) == 0.5
    assert cohen_kappa([True, False], [True, False]) == 1.0
    assert cohen_kappa([True, True], [True, True]) is None  # one class only: undefined
    assert cohen_kappa([], []) is None
