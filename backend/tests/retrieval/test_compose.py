import pytest

from navigator.retrieval.compose import cap_recitals, is_recital

PROVISION = {
    "r1": "aia/rct_1",
    "r2": "aia/rct_2",
    "r3": "aiomni/rct_3",
    "a": "aia/art_5/par_1",
    "b": "aia/anx_III/pt_1",
    "c": "aia/art_3/pt_12",
}


def ranked(*ids):
    return [(i, 1.0 / n) for n, i in enumerate(ids, start=1)]


def ids(entries):
    return [i for i, _ in entries]


@pytest.mark.parametrize(
    ("pid", "expected"),
    [("aia/rct_12", True), ("aiomni/rct_5", True), ("aia/art_3/pt_12", False),
     ("aia/anx_III/pt_8", False)],
)  # fmt: skip
def test_is_recital(pid, expected):
    assert is_recital(pid) is expected


def test_cap_moves_recitals_over_the_cap_after_the_kth():
    out = cap_recitals(ranked("r1", "a", "r2", "r3", "b", "c"), PROVISION, k=4, max_recitals=2)
    assert ids(out) == ["r1", "a", "r2", "b", "r3", "c"]


def test_cap_keeps_scores_with_their_chunks():
    entries = ranked("r1", "r2", "a")
    out = cap_recitals(entries, PROVISION, k=2, max_recitals=1)
    assert out == [entries[0], entries[2], entries[1]]


def test_cap_keeps_the_list_when_under_the_cap():
    entries = ranked("r1", "a", "b", "r2", "c")
    assert cap_recitals(entries, PROVISION, k=3, max_recitals=1) == entries


def test_cap_with_fewer_entries_than_k():
    out = cap_recitals(ranked("r1", "r2", "a"), PROVISION, k=8, max_recitals=1)
    assert ids(out) == ["r1", "a", "r2"]


def test_cap_of_zero_shows_no_recital_while_others_remain():
    out = cap_recitals(ranked("r1", "r2", "a", "b"), PROVISION, k=2, max_recitals=0)
    assert ids(out) == ["a", "b", "r1", "r2"]
