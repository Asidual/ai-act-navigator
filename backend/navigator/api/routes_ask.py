"""`POST /v1/ask`: a cited answer, or an abstention, streamed as Server-Sent Events.

Events: `candidates` (the fused hits, provisional: before the rerank, no relevance),
`stage` (a step starts: `rerank`, `expand`, `grade`, `generate`; `t_ms` since the start),
`passages` (the retrieved hits), `graded` (the source check), `token` (answer text as it is
written), `retry` (the citation check failed once), `final` (the full result, with
`marks_ms`), `error` (`detail`).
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
from navigator.api.routes_search import get_retriever, get_search_options, missing_index_detail
from navigator.retrieval.search import Retriever

router = APIRouter(prefix="/v1", tags=["ask"])
log = logging.getLogger(__name__)

MODEL_DOWN = "Local model not reachable. Start Ollama (ollama serve) and pull gemma4:26b."


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    lang: Literal["en", "it"] = "en"
    candidates: int = Field(50, ge=5, le=100)


def get_complete() -> Complete:
    from navigator.answer.llm import ollama_stream
    from navigator.config import get_settings

    return ollama_stream(get_settings().answer_model)


def get_grading() -> dict:
    """The source check's graph options, from the setting `answer_grade`."""
    from navigator.answer.grade import grading_options
    from navigator.config import get_settings

    settings = get_settings()
    return grading_options(settings.answer_grade, settings.answer_model)


def get_threshold() -> float:
    from navigator.config import get_settings

    return get_settings().answer_threshold


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _model_down(error: Exception) -> bool:
    import litellm

    if isinstance(error, litellm.APIConnectionError | ConnectionError):
        return True
    return "connection refused" in str(error).lower()


def _events(request: AskRequest, graph, cancel: threading.Event) -> Iterator[str]:
    try:
        for event in stream_answer(request.question, request.lang, graph, cancel):
            name = event["event"]
            if name in ("candidates", "passages"):
                yield _sse(name, {"hits": [h.model_dump() for h in event["hits"]]})
            elif name == "stage":
                yield _sse(name, {"stage": event["stage"], "t_ms": event["t_ms"]})
            elif name == "token":
                yield _sse(name, {"text": event["text"]})
            elif name == "retry":
                yield _sse(name, {"problems": event["problems"]})
            elif name == "graded":
                yield _sse(name, event["grade"] or {"relevant": None, "coverage": None})
            else:
                yield _sse(name, event["result"].model_dump())
    except Exception as error:  # the stream has started: report in-band, not as a 500
        log.exception("answer failed")
        detail = MODEL_DOWN if _model_down(error) else f"Answer failed: {error}"
        yield _sse("error", {"detail": detail})


async def event_stream(request: AskRequest, graph) -> AsyncIterator[str]:
    """The SSE stream. The answer runs in a worker thread, one event at a time; when the
    client disconnects or asks again, Starlette cancels this generator and `cancel` stops
    the model at its next delta, so an abandoned answer does not hold the local model."""
    cancel = threading.Event()
    events = _events(request, graph, cancel)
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
) -> StreamingResponse:
    if not retriever.has_index():
        raise HTTPException(409, missing_index_detail(retriever.index_model))
    graph = build_answer_graph(
        retriever, complete, threshold=threshold, candidates=request.candidates,
        search_options=search_options, **grading,
    )  # fmt: skip
    return StreamingResponse(
        event_stream(request, graph),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
