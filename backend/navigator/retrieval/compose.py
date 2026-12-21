"""Which ranked chunks the answer model is shown: an optional cap on recitals.

Recitals explain the law and are not binding, yet they fill over a third of the passages
shown, because they restate rules in plain prose close to how questions are worded
(`docs/gap-analysis-2026-12-21.md`, G1). With a cap, the recitals over it give their place
among the first `k` to the next chunks of the ranked list."""

from collections.abc import Mapping


def is_recital(provision_id: str) -> bool:
    """`aia/rct_12`, `aiomni/rct_5`: recitals; articles, annexes and their parts are not."""
    return provision_id.rsplit("/", 1)[-1].startswith("rct_")


def cap_recitals(
    ranked: list[tuple[str, float]], provision: Mapping[str, str], k: int, max_recitals: int
) -> list[tuple[str, float]]:
    """`ranked` (chunk id, score) with at most `max_recitals` recital chunks among its first
    `k` entries. A recital over the cap moves, in order, to just after the first `k`
    entries, so it stays in the list for whatever reads further. `provision`: chunk id ->
    provision id."""
    head: list[tuple[str, float]] = []
    later: list[tuple[str, float]] = []
    recitals = 0
    for entry in ranked:
        if len(head) >= k:
            later.append(entry)
        elif not is_recital(provision[entry[0]]):
            head.append(entry)
        elif recitals < max_recitals:
            head.append(entry)
            recitals += 1
        else:
            later.append(entry)
    return head + later
