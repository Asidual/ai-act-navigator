import pytest

from navigator.retrieval.search import rrf_fuse


def test_rrf_exact():
    fused = rrf_fuse([["a", "b", "c"], ["b", "c", "d"]], k=60)
    assert [doc for doc, _ in fused] == ["b", "c", "a", "d"]
    assert dict(fused)["b"] == pytest.approx(1 / 62 + 1 / 61)


def test_rrf_ties_keep_first_appearance():
    fused = rrf_fuse([["a", "b"], ["b", "a"]], k=60)
    assert [doc for doc, _ in fused] == ["a", "b"]


def test_rrf_empty_lists():
    assert rrf_fuse([[], []]) == []
