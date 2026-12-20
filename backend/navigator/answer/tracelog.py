"""One JSON line per `/v1/ask` answer, for looking back at what the assistant did.

A stand-in for Langfuse, which needs Docker (not on this machine): off by default, on with
the setting `TRACE_LOG` (a file path). Each line holds what the answer went through: the
search settings, the answer-prompt version (`prompt_sha`), the provisions shown and cited,
the step timings, the LLM calls with the tokens Ollama reported (never estimated), the
diagnostics and any error. The question is kept (the log is local and git-ignored); the
answer text is not, since it is in the response. A trace that cannot be written is
logged and dropped: it never breaks the answer.
"""

import hashlib
import json
import logging
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from navigator.answer.graph import AnswerResult

log = logging.getLogger(__name__)


def prompt_sha() -> str:
    """First 12 hex digits of the sha256 of the answer prompt's fixed text: changes when the
    instructions change, so traces made with different prompts can be told apart."""
    from navigator.answer.prompt import INSTRUCTIONS, PARTIAL

    return hashlib.sha256((INSTRUCTIONS + PARTIAL).encode("utf-8")).hexdigest()[:12]


def new_trace(question: str, lang: str, settings: dict[str, Any]) -> dict[str, Any]:
    """The part of a trace known before the answer starts."""
    return {
        "id": uuid.uuid4().hex,
        "ts": datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "question": question,
        "lang": lang,
        "settings": settings,
        "prompt_sha": prompt_sha(),
    }


def finish_trace(trace: dict[str, Any], result: "AnswerResult") -> dict[str, Any]:
    """The trace of a finished answer (or abstention)."""
    return {
        **trace,
        "abstained": result.abstained,
        "reason": result.reason,
        "retried": result.retried,
        "top_relevance": result.top_relevance,
        "passages": [{"chunk_id": h.chunk_id, "relevance": h.relevance} for h in result.passages],
        "citations": [c.provision_id for c in result.citations],
        "coverage": result.coverage,
        "timings_ms": result.timings_ms,
        "marks_ms": result.marks_ms,
        "calls": [c.model_dump() for c in result.calls],
        "diagnostics": [{"kind": d.kind, "severity": d.severity} for d in result.diagnostics],
        "faults": result.faults,
    }


class TraceLog:
    """Appends one JSON line per trace; safe across the API's worker threads (one lock for
    every instance, so two logs on one file never interleave)."""

    _lock = threading.Lock()

    def __init__(self, path: Path):
        self.path = Path(path)

    def write(self, record: dict[str, Any]) -> None:
        line = json.dumps(record, ensure_ascii=False, default=str) + "\n"
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(line)

    def safe_write(self, record: dict[str, Any]) -> None:
        """`write`, but a failure is logged instead of raised."""
        try:
            self.write(record)
        except OSError:
            log.warning("trace not written to %s", self.path, exc_info=True)
