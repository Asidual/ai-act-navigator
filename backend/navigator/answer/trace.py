"""What one answer went through: the LLM calls (model, tokens, speed, cold start) and the
diagnostics — problems and notable events — shown under the answer in the demo.

`diagnose` is pure: it reads a finished `AnswerResult` and the faults that were active, so
the API, `navigator ask` and the tests get the same list.
"""

from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel

if TYPE_CHECKING:
    from navigator.answer.graph import AnswerResult

Fault = Literal["bad_citation", "no_rerank", "cold_model", "model_down"]
FAULTS: tuple[str, ...] = ("bad_citation", "no_rerank", "cold_model", "model_down")
FAULT_TEXT: dict[str, str] = {
    "bad_citation": "Provoked: a citation to a passage that was not shown was added to the "
    "first draft.",
    "no_rerank": "Provoked: the cross-encoder rerank was skipped; passages are in fused order.",
    "cold_model": "Provoked: the answer model was unloaded before the question, so the call "
    "loaded it first.",
    "model_down": "Provoked: the answer model was called on a port where nothing listens.",
}

Severity = Literal["problem", "warning", "info"]
SEVERITY_ORDER = {"problem": 0, "warning": 1, "info": 2}

BOTTLENECK_SHARE = 0.5  # one stage taking at least half of the total time
WEAK_RELEVANCE = 0.5  # the best passage scored below this, yet the model answered

REASON_TEXT = {
    "low_relevance": "no passage reached the relevance threshold, so the model was not asked",
    "no_relevant_source": "the source check found no passage that answers the question",
    "model": "the model found no answer in the passages and said so",
    "citation_check": "both drafts cited passages that were not shown, so neither is shown",
}

STAGE_NAMES = {
    "embed": "embed the question",
    "dense": "dense search",
    "lexical": "lexical search",
    "fuse": "fusion",
    "rerank": "rerank",
    "expand": "cross-reference expansion",
    "relevance": "relevance of the shown passages",
    "cosine": "cosine of the shown passages",
    "parent": "parent articles",
    "grade": "source check",
}


class ModelStart(BaseModel):
    """Sent by a model stream before it sends the request: which model, and whether it was
    already in memory (False: the provider loads it first, which the live view shows)."""

    model: str | None = None
    loaded: bool | None = None  # None = unknown (the provider did not say)


class Usage(BaseModel):
    """Sent by a model stream after its last text delta: what the provider reported."""

    model: str | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    cold: bool | None = None  # the model was not loaded before the call; None = unknown


class LlmCall(BaseModel):
    node: str  # graph node: generate, generate_2
    model: str | None = None
    prompt_tokens: int | None = None  # as reported by the provider, never estimated
    completion_tokens: int | None = None
    ms: float  # the whole call, from the request to the last delta
    first_token_ms: float | None = None  # from the request to the first text delta
    tokens_per_s: float | None = None  # completion tokens over the time after the first delta
    cold: bool | None = None


class Diagnostic(BaseModel):
    kind: str
    severity: Severity
    stage: str | None = None
    message: str


def stage_name(key: str) -> str:
    if key.startswith("generate"):
        n = key.removeprefix("generate").removeprefix("_")
        return "answer" + (f" (draft {n})" if n else "")
    return STAGE_NAMES.get(key, key)


def diagnose(result: "AnswerResult", faults: list[str] | tuple[str, ...] = ()) -> list[Diagnostic]:
    """Problems first, then warnings, then notes; provoked faults always lead."""
    out: list[Diagnostic] = []
    for f in faults:
        if f not in FAULT_TEXT:
            continue
        message = FAULT_TEXT[f]
        if f == "bad_citation" and not result.retried:
            message = (
                "Provoked: an invalid citation was requested, but the first draft abstained, "
                "so nothing was added."
            )
        out.append(Diagnostic(kind="fault", severity="problem", stage=None, message=message))
    if result.retried:
        out.append(
            Diagnostic(
                kind="citation_retry",
                severity="problem",
                stage="check",
                message="The first draft cited a passage that was not shown; the citation "
                "check sent it back and the model rewrote it.",
            )
        )
    if result.abstained:
        out.append(
            Diagnostic(
                kind="abstained",
                severity="warning",
                stage="finalize",
                message="Abstained: " + REASON_TEXT.get(result.reason, result.reason) + ".",
            )
        )
    timings = result.timings_ms
    total = sum(timings.values())
    if total > 0:
        key, ms = max(timings.items(), key=lambda kv: kv[1])
        if ms / total >= BOTTLENECK_SHARE:
            out.append(
                Diagnostic(
                    kind="bottleneck",
                    severity="warning",
                    stage=key,
                    message=f"{stage_name(key).capitalize()} took {ms / 1000:.1f} s, "
                    f"{ms / total:.0%} of the {total / 1000:.1f} s total.",
                )
            )
    for call in result.calls:
        if call.cold:
            wait = (
                f" (first token after {call.first_token_ms / 1000:.1f} s)"
                if (call.first_token_ms is not None)
                else ""
            )
            out.append(
                Diagnostic(
                    kind="cold_model",
                    severity="warning",
                    stage=call.node,
                    message=f"{call.model or 'The model'} was not loaded and had to be "
                    f"loaded first{wait}.",
                )
            )
    if "no_rerank" in faults:
        out.append(
            Diagnostic(
                kind="no_rerank",
                severity="warning",
                stage="rerank",
                message="Passages are in fused order (dense + lexical); the relevance shown "
                "is computed but did not rank them.",
            )
        )
    elif (
        not result.abstained
        and result.top_relevance is not None
        and result.top_relevance < WEAK_RELEVANCE
    ):
        out.append(
            Diagnostic(
                kind="weak_retrieval",
                severity="warning",
                stage="rerank",
                message=f"The best passage scored only {result.top_relevance:.2f} for "
                "relevance, yet the model answered: check the citations.",
            )
        )
    if not result.abstained and result.citations and not any(c.binding for c in result.citations):
        out.append(
            Diagnostic(
                kind="recitals_only",
                severity="warning",
                stage="generate",
                message="Every citation is a recital, which is not binding: the answer rests on "
                "no article or annex. Check whether the right provisions were retrieved.",
            )
        )
    if "expand" in timings:
        out.append(
            Diagnostic(
                kind="expansion",
                severity="info",
                stage="expand",
                message="Cross-reference expansion looked at the references of the top 3 "
                "passages and placed any provision they point to right after them "
                f"({timings['expand'] / 1000:.1f} s).",
            )
        )
    return sorted(out, key=lambda d: (d.kind != "fault", SEVERITY_ORDER[d.severity]))
