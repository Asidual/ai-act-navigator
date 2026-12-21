"""`POST /v1/ask`: a cited answer, or an abstention, streamed as Server-Sent Events.

Events: `candidates` (the fused hits, provisional: before the rerank, no relevance),
`stage` (a step starts; `t_ms` since the start), `passages` (the retrieved hits), `graded`
(the source check), `token` (answer text as it is written), `retry` (the citation check
failed once), `final` (the full result, with `marks_ms`, `calls`, `diagnostics`,
`faults`), `error` (`detail`).

Live progress (added for the Ask view; older clients can ignore both):

- `node` `{node, status, t_ms}`: a LangGraph node (`retrieve`, `grade`, `generate`,
  `check`, `finalize`) starts (`status` "start"), ends ("end") or raises ("error"). Taken
  from LangGraph's own task stream (`stream_mode="tasks"`), not emitted by the nodes. A
  rewrite shows as a second `generate` / `check` pair.
- `stage` `{stage, t_ms, detail?}`: `detail` is present when the step knows facts at its
  start, never estimates. Steps, by node:
  retrieve: `search` `{mode, candidates, k}` (dense + lexical, fused), `rerank`
  `{candidates, reranker}`, `expand` `{top, references}`;
  grade: `grade` `{passages}`;
  generate: `generate` `{attempt, passages, prompt_chars}` (prompt built), then `load`
  `{model}` when the model was not in memory (loading and reading the prompt are one
  step: the stream does not show where one ends) or `prefill` `{model, loaded}` (`loaded`
  null: unknown), then `write` at the first text the model writes;
  check: `check` `{cited, shown, abstained, problems}` (instant: sent with its result).

All `t_ms` share one clock (milliseconds since the answer started).

`faults` (demo mode only, setting `DEMO_FAULTS=true`) provoke a problem through the real
code path: see `navigator/answer/faults.py`.
"""

import json
import logging
import threading
from collections.abc import AsyncIterator, Callable, Iterator
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from navigator.answer.graph import Complete, build_answer_graph, stream_answer
from navigator.answer.trace import Fault
from navigator.answer.tracelog import TraceLog, finish_trace, new_trace
from navigator.api.routes_search import get_retriever, get_search_options, missing_index_detail
from navigator.retrieval.search import Retriever

router = APIRouter(prefix="/v1", tags=["ask"])
log = logging.getLogger(__name__)

MODEL_DOWN = "Local model not reachable. Start Ollama (ollama serve) and pull gemma4:26b."


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    lang: Literal["en", "it"] = "en"
    candidates: int = Field(50, ge=5, le=100)
    faults: list[Fault] = Field(default_factory=list, max_length=4)


def get_complete() -> Complete:
    from navigator.answer.llm import ollama_stream
    from navigator.config import get_settings

    settings = get_settings()
    return ollama_stream(settings.answer_model, keep_alive=settings.answer_keep_alive)


def get_demo_faults() -> bool:
    from navigator.config import get_settings

    return get_settings().demo_faults


def get_answer_model() -> str:
    from navigator.config import get_settings

    return get_settings().answer_model


def get_grading() -> dict:
    """The source check's graph options, from the setting `answer_grade`."""
    from navigator.answer.grade import grading_options
    from navigator.config import get_settings

    settings = get_settings()
    return grading_options(settings.answer_grade, settings.answer_model)


def get_trace_log() -> TraceLog | None:
    """The trace log of the setting `trace_log`, or None when it is off."""
    from navigator.config import get_settings

    path = get_settings().trace_log
    return TraceLog(path) if path is not None else None


def _trace(trace_log: TraceLog | None, make: Callable[[], dict]) -> None:
    """Write one trace line. Any failure, in making the line or in writing it, is logged
    and dropped: tracing never costs an answer."""
    if trace_log is None:
        return
    try:
        trace_log.write(make())
    except Exception:
        log.warning("trace not written", exc_info=True)


def _trace_settings(
    mode: str, request: "AskRequest", answer_model: str, threshold: float, grading: dict,
    search_options: Callable[[str], dict], faults: list[str], passages: int = 8,
) -> dict:  # fmt: skip
    """The settings of one answer, as data. A search setting that does not parse is noted,
    not raised: the answer then fails in-band, as it does with tracing off."""
    grade = "off" if grading.get("grader") is None else (
        "partial" if grading.get("partial") else "filter"
    )  # fmt: skip
    try:
        search = {
            key: value.model_dump() if isinstance(value, BaseModel) else value
            for key, value in search_options(request.lang).items()
        }
    except Exception as error:
        search = {"invalid": str(error)}
    return {
        "mode": mode, "candidates": request.candidates, "passages": passages, "model": answer_model,
        "threshold": threshold, "grade": grade, "search": search, "faults": faults,
    }  # fmt: skip


def get_threshold() -> float:
    from navigator.config import get_settings

    return get_settings().answer_threshold


def get_passages() -> int:
    """Passages the answer model is shown (`answer_passages`)."""
    from navigator.config import get_settings

    return get_settings().answer_passages


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _model_down(error: Exception) -> bool:
    import litellm

    if isinstance(error, litellm.APIConnectionError | ConnectionError):
        return True
    return "connection refused" in str(error).lower()


def _events(
    request: AskRequest,
    graph,
    cancel: threading.Event,
    trace_log: TraceLog | None = None,
    trace: dict | None = None,
) -> Iterator[str]:
    try:
        for event in stream_answer(request.question, request.lang, graph, cancel):
            name = event["event"]
            if name in ("candidates", "passages"):
                yield _sse(name, {"hits": [h.model_dump() for h in event["hits"]]})
            elif name == "stage":
                data = {"stage": event["stage"], "t_ms": event["t_ms"]}
                if event.get("detail") is not None:
                    data["detail"] = event["detail"]
                yield _sse(name, data)
            elif name == "node":
                yield _sse(name, {k: event[k] for k in ("node", "status", "t_ms")})
            elif name == "token":
                yield _sse(name, {"text": event["text"]})
            elif name == "retry":
                yield _sse(name, {"problems": event["problems"]})
            elif name == "graded":
                yield _sse(name, event["grade"] or {"relevant": None, "coverage": None})
            else:
                result = event["result"]
                chunk = _sse(name, result.model_dump())
                if trace is not None:
                    _trace(trace_log, lambda result=result: finish_trace(trace, result))
                yield chunk
    except Exception as error:  # the stream has started: report in-band, not as a 500
        log.exception("answer failed")
        detail = MODEL_DOWN if _model_down(error) else f"Answer failed: {error}"
        if trace is not None:
            _trace(trace_log, lambda: {**trace, "error": detail})
        yield _sse("error", {"detail": detail})


async def event_stream(
    request: AskRequest, graph, trace_log: TraceLog | None = None, trace: dict | None = None
) -> AsyncIterator[str]:
    """The SSE stream. The answer runs in a worker thread, one event at a time; when the
    client disconnects or asks again, Starlette cancels this generator and `cancel` stops
    the model at its next delta, so an abandoned answer does not hold the local model."""
    cancel = threading.Event()
    events = _events(request, graph, cancel, trace_log, trace)
    try:
        while (chunk := await run_in_threadpool(next, events, None)) is not None:
            yield chunk
    finally:
        cancel.set()


@router.post("/ask")
def ask(
    request: AskRequest,
    retriever: Retriever = Depends(get_retriever),
    complete: Complete = Depends(get_complete),
    threshold: float = Depends(get_threshold),
    grading: dict = Depends(get_grading),
    search_options: Callable[[str], dict] = Depends(get_search_options),
    demo_faults: bool = Depends(get_demo_faults),
    answer_model: str = Depends(get_answer_model),
    trace_log: TraceLog | None = Depends(get_trace_log),
    passages: int = Depends(get_passages),
) -> StreamingResponse:
    from navigator.answer.faults import DEAD_BASE, check_faults, with_bad_citation

    faults = list(dict.fromkeys(request.faults))
    try:
        check_faults(faults, demo_faults)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    if not retriever.has_index():
        raise HTTPException(409, missing_index_detail(retriever.index_model))
    mode = "hybrid_rerank"
    if "no_rerank" in faults:
        mode, search_options = "hybrid", (lambda lang: {})  # expansion needs the rerank
    if "model_down" in faults:
        from navigator.answer.llm import ollama_stream

        complete = ollama_stream(answer_model, api_base=DEAD_BASE)
    if "cold_model" in faults:
        from navigator.answer.ollama import unload

        if not unload(answer_model):
            raise HTTPException(503, "Ollama did not unload the model: cold_model not applied.")
    if "bad_citation" in faults:
        complete = with_bad_citation(complete)
    graph = build_answer_graph(
        retriever, complete, threshold=threshold, k=passages, candidates=request.candidates,
        search_options=search_options, mode=mode, faults=faults, **grading,
    )  # fmt: skip
    trace = None
    if trace_log is not None:
        settings = _trace_settings(
            mode, request, answer_model, threshold, grading, search_options, faults, passages
        )
        trace = new_trace(request.question, request.lang, settings)
    return StreamingResponse(
        event_stream(request, graph, trace_log, trace),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
