import pytest

from navigator.eval.metrics import covers, recall_at_k, reciprocal_rank, stage_ranks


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


def test_partial_chunk_does_not_cover_descendants():
    # "aia/anx_III#en" as an intro chunk holds only the annex's opening sentence
    assert covers("aia/anx_III", "aia/anx_III/pt_4", whole=False) is False
    assert covers("aia/anx_III", "aia/anx_III", whole=False) is True
    assert covers("aia/anx_III/pt_4", "aia/anx_III", whole=False) is True


def test_recall_and_rr_respect_partial_hits():
    hits = ["aia/anx_III", "aia/anx_III/pt_4"]
    expected = ["aia/anx_III/pt_4"]
    assert recall_at_k(hits, expected, 1, whole=[False, True]) == 0.0
    assert reciprocal_rank(hits, expected, whole=[False, True]) == 0.5
    assert reciprocal_rank(hits, expected) == 1.0  # whole by default


def test_partial_chunk_ids():
    from navigator.eval.metrics import partial_chunk_ids
    from tests.conftest import make_chunk

    chunks = [
        make_chunk("aia/anx_III", "intro only"),
        make_chunk("aia/anx_III/pt_1", "biometrics"),
        make_chunk("aia/art_5/par_1", "whole paragraph"),
        make_chunk("aia/art_6/par_1", "part one"),
        make_chunk("aia/art_6/par_1", "part two", id="aia/art_6/par_1#en~2"),
        make_chunk("aia/anx_III", "intro solo", lang="it"),
    ]
    assert partial_chunk_ids(chunks) == {
        "aia/anx_III#en",
        "aia/art_6/par_1#en",
        "aia/art_6/par_1#en~2",
    }


def test_stage_ranks_follow_the_recall_rule():
    ids = ["aia/art_9#it", "aia/art_5/par_1#it~2", "aia/art_5#it", "aia/art_5/par_1/pt_a#it"]
    partial = {"aia/art_5/par_1#it~2", "aia/art_5#it"}  # a split-leaf part, an intro chunk
    expected = ["aia/art_5/par_1/pt_a", "aia/art_5/par_1", "aia/art_10"]
    assert stage_ranks(ids, expected, partial) == {
        "aia/art_5/par_1/pt_a": 4,  # the part and the intro chunk do not hold the point
        "aia/art_5/par_1": 2,  # a part of the paragraph's own chunk covers the paragraph
        "aia/art_10": None,
    }


def test_stage_ranks_of_an_empty_stage():
    assert stage_ranks([], ["aia/art_5"], set()) == {"aia/art_5": None}
