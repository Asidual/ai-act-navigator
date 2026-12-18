"""Faults the interview demo can provoke on purpose, through the real code path.

Enabled only with the setting `demo_faults` (off by default). Every answer made with one
carries it in `AnswerResult.faults` and leads its diagnostics with a "provoked" line.
"""

from collections.abc import Iterator

from navigator.answer.trace import FAULTS, ModelStart, Usage

FAKE_PASSAGE = 99  # never shown: the answer graph passes at most 50 passages
DEAD_BASE = "http://127.0.0.1:9"  # the discard port; nothing listens there


def with_bad_citation(complete):
    """`complete` whose first draft gets an extra citation `[99]` at its end, so the
    citation check fails and the graph asks for a rewrite. Later calls are untouched.
    A draft that abstains (`NO_ANSWER`) is left alone: an abstention cites nothing."""
    calls = {"n": 0}

    def wrapped(prompt: str) -> Iterator[str | Usage | ModelStart]:
        calls["n"] += 1
        if calls["n"] > 1:
            yield from complete(prompt)
            return
        text, held = "", []
        for delta in complete(prompt):
            if isinstance(delta, Usage):
                held.append(delta)
                continue
            if not isinstance(delta, str):  # e.g. ModelStart: passed on at once
                yield delta
                continue
            text += delta
            yield delta
        if text.strip() and "NO_ANSWER" not in text[:40]:
            yield f" [{FAKE_PASSAGE}]"
        yield from held

    return wrapped


def check_faults(faults: list[str], enabled: bool) -> None:
    """Raises ValueError for an unknown fault, or for any fault when demo mode is off."""
    unknown = [f for f in faults if f not in FAULTS]
    if unknown:
        raise ValueError(f"unknown fault(s): {', '.join(unknown)}; known: {', '.join(FAULTS)}")
    if faults and not enabled:
        raise ValueError("faults are available only in demo mode (DEMO_FAULTS=true)")
