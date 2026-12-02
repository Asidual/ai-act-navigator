import pytest

from navigator.eval.metrics import covers, recall_at_k, reciprocal_rank


@pytest.mark.parametrize(
    ("hit", "expected", "result"),
    [
        ("aia/art_5/par_1", "aia/art_5/par_1", True),
        ("aia/art_5/par_1", "aia/art_5/par_1/pt_a", True),  # chunk holds the point
        ("aia/art_5/par_1/pt_a", "aia/art_5/par_1", True),  # point inside the expected paragraph
        ("aia/art_5", "aia/art_50", False),
        ("aia/art_50/par_1", "aia/art_5", False),
        ("aia/art_5/par_1", "aia/art_5/par_2", False),
        ("aia/rct_4", "aia/rct_42", False),
        ("aiomni/rct_3", "aia/rct_3", False),
    ],
)
def test_covers_prefix_rules(hit, expected, result):
    assert covers(hit, expected) is result


def test_recall_and_rr_exact():
    hits = ["x", "aia/art_6/par_2", "y"]
    expected = ["aia/art_6/par_2", "aia/anx_III"]
    assert recall_at_k(hits, expected, 3) == 0.5
    assert reciprocal_rank(hits, expected) == 0.5


def test_recall_counts_each_expected_once_and_cuts_at_k():
    hits = ["aia/anx_III/pt_1", "aia/anx_III/pt_2", "aia/art_6/par_2"]
    expected = ["aia/art_6/par_2", "aia/anx_III"]
    assert recall_at_k(hits, expected, 2) == 0.5
    assert recall_at_k(hits, expected, 3) == 1.0


def test_no_covering_hit_scores_zero():
    assert recall_at_k(["a", "b"], ["c"], 2) == 0.0
    assert reciprocal_rank(["a", "b"], ["c"]) == 0.0
