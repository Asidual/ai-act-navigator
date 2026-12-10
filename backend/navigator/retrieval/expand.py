"""Cross-reference expansion: add the provisions the top hits refer to.

A multi-hop question needs a provision and one it points to ("the obligations in Article 16
apply to the systems listed in Annex III"). Single-shot search finds the first; the second
is often not topical to the question, so the reranker alone ranks it low. After the rerank
the cross-references of the top hits are resolved to chunks; they are either scored and
merged into the ranking (`rerank`) or placed right after the hit that cites them (`pin`).
Off by default; tuned on `dev` (design:
`docs/superpowers/specs/2026-12-08-phase-c-english-multi-hop-design.md`).
"""

from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel


class Expand(BaseModel):
    top: int = 5  # hits whose references are followed
    max_added: int = 20  # chunks added in all
    placement: Literal["rerank", "pin"] = "rerank"

    @property
    def label(self) -> str:
        return f"x{self.placement}{self.top}"


def parse_expand(value: str | None) -> Expand | None:
    """A setting such as `"pin:3"` (placement, then the number of hits followed); `None`,
    `""` or `"off"` turn the expansion off."""
    if value in (None, "", "off"):
        return None
    placement, _, top = value.partition(":")
    if placement not in ("rerank", "pin") or not top.isdigit() or int(top) < 1:
        raise ValueError(f"expansion {value!r}: expected '<rerank|pin>:<top>' or 'off'")
    return Expand(placement=placement, top=int(top))


def _below(pid: str, ref: str) -> bool:
    return pid == ref or pid.startswith(ref + "/")


def pick_for_ref(ref: str, rows: list[tuple[str, str]]) -> list[str]:
    """Chunks for a referenced provision, from `(chunk id, provision id)` rows of one
    language: the provision's own chunks or those below it; if there are none (a point
    inside a paragraph chunk), the chunks of its nearest ancestor that has any."""
    found = sorted(c for c, pid in rows if _below(pid, ref))
    if found:
        return found
    parts = ref.split("/")
    for i in range(len(parts) - 1, 1, -1):
        ancestor = "/".join(parts[:i])
        found = sorted(c for c, pid in rows if pid == ancestor)
        if found:
            return found
    return []


def ancestors(ref: str) -> list[str]:
    parts = ref.split("/")
    return ["/".join(parts[:i]) for i in range(2, len(parts))]


def like_below(ref: str) -> str:
    """LIKE pattern for the provisions below `ref` (`_` is a LIKE wildcard)."""
    return ref.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "/%"


def added_chunks(
    sources: list[tuple[str, list[str]]],
    resolve: Callable[[str], list[str] | None],
    exclude: set[str],
    max_added: int,
) -> list[tuple[str, str]]:
    """`(source chunk, added chunk)` pairs, sources in rank order and references in order;
    the sources themselves, excluded chunks and repeats are skipped; at most `max_added`."""
    skip = set(exclude) | {s for s, _ in sources}
    out: list[tuple[str, str]] = []
    for source, refs in sources:
        for ref in refs:
            for chunk in resolve(ref) or []:
                if len(out) >= max_added:
                    return out
                if chunk not in skip:
                    out.append((source, chunk))
                    skip.add(chunk)
    return out


def pin(ranked: list[str], best_ref: dict[str, str], top: int, k: int) -> list[str]:
    """`ranked` with, after each of its first `top` chunks, that chunk's best referenced
    chunk; no chunk twice; cut at `k`."""
    out: list[str] = []
    placed: set[str] = set()

    def put(chunk: str) -> None:
        if chunk not in placed:
            out.append(chunk)
            placed.add(chunk)

    for i, chunk in enumerate(ranked):
        if len(out) >= k:
            break
        put(chunk)
        if i < top and chunk in best_ref:
            put(best_ref[chunk])
    return out[:k]
