"""Retrieval metrics over provision ids.

A retrieved chunk and an expected provision match when one contains the other: a chunk for
`aia/art_5/par_1` answers a question about `aia/art_5/par_1/pt_a`, and a chunk for the point
answers a question about the paragraph. Containment follows `/` path segments, so `aia/art_5`
never matches `aia/art_50`.

A chunk covers a provision *below* its own only when it holds its provision's whole text.
"Intro" chunks (the own text of a split article or annex, e.g. Annex III's opening sentence)
and parts of a long leaf (`#en~2`) do not: counting them would inflate recall.
"""

from collections.abc import Sequence

from navigator.corpus.chunk import Chunk


def covers(chunk_provision_id: str, expected: str, whole: bool = True) -> bool:
    a, b = chunk_provision_id, expected
    if a == b or a.startswith(b + "/"):
        return True
    return whole and b.startswith(a + "/")


def _whole(whole: Sequence[bool] | None, n: int) -> Sequence[bool]:
    return whole if whole is not None else [True] * n


def recall_at_k(
    hit_pids: list[str], expected: list[str], k: int, whole: Sequence[bool] | None = None
) -> float:
    """Share of expected provisions covered by at least one of the top k hits."""
    if not expected:
        return 0.0
    flags = _whole(whole, len(hit_pids))
    top = list(zip(hit_pids, flags, strict=True))[:k]
    found = sum(any(covers(h, e, w) for h, w in top) for e in expected)
    return found / len(expected)


def reciprocal_rank(
    hit_pids: list[str], expected: list[str], whole: Sequence[bool] | None = None
) -> float:
    """1 / rank of the first hit covering any expected provision; 0 if none does."""
    flags = _whole(whole, len(hit_pids))
    for rank, (h, w) in enumerate(zip(hit_pids, flags, strict=True), start=1):
        if any(covers(h, e, w) for e in expected):
            return 1.0 / rank
    return 0.0


def stage_ranks(
    chunk_ids: list[str], expected: list[str], partial: set[str]
) -> dict[str, int | None]:
    """For each expected provision, the rank (from 1) of the first chunk in `chunk_ids` that
    covers it, by the recall rule (chunks in `partial` cover only their own provision or its
    ancestors); None when no chunk does. A chunk id is `<provision id>#<lang>[~n]`."""
    pids = [c.split("#", 1)[0] for c in chunk_ids]
    whole = [c not in partial for c in chunk_ids]
    return {
        e: next(
            (
                rank
                for rank, (h, w) in enumerate(zip(pids, whole, strict=True), 1)
                if covers(h, e, w)
            ),
            None,
        )
        for e in expected
    }


def partial_chunk_ids(chunks: list[Chunk]) -> set[str]:
    """Chunks that do not hold their provision's whole text: intro chunks (a chunk of a
    descendant provision exists in the same language) and every part of a split leaf."""
    ancestors: set[tuple[str, str]] = set()
    for c in chunks:
        parts = c.provision_id.split("/")
        ancestors.update((c.lang, "/".join(parts[:i])) for i in range(1, len(parts)))
    split = {(c.lang, c.provision_id) for c in chunks if "~" in c.id}
    return {
        c.id
        for c in chunks
        if (c.lang, c.provision_id) in split or (c.lang, c.provision_id) in ancestors
    }
