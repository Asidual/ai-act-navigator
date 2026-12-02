"""Retrieval metrics over provision ids.

A retrieved chunk and an expected provision match when one contains the other: a chunk for
`aia/art_5/par_1` answers a question about `aia/art_5/par_1/pt_a`, and a chunk for the point
answers a question about the paragraph. Containment follows `/` path segments, so `aia/art_5`
never matches `aia/art_50`.
"""


def covers(chunk_provision_id: str, expected: str) -> bool:
    a, b = chunk_provision_id, expected
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def recall_at_k(hit_pids: list[str], expected: list[str], k: int) -> float:
    """Share of expected provisions covered by at least one of the top k hits."""
    if not expected:
        return 0.0
    top = hit_pids[:k]
    found = sum(any(covers(h, e) for h in top) for e in expected)
    return found / len(expected)


def reciprocal_rank(hit_pids: list[str], expected: list[str]) -> float:
    """1 / rank of the first hit covering any expected provision; 0 if none does."""
    for rank, h in enumerate(hit_pids, start=1):
        if any(covers(h, e) for e in expected):
            return 1.0 / rank
    return 0.0
