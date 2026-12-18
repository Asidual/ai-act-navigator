"""The answer path as a LangGraph graph: retrieve -> relevance gate -> generate -> citation
check -> (one retry) -> final answer, or abstention.

The model call is injected (`complete(prompt)` yields text deltas), so tests run without
Ollama. Deltas are forwarded with LangGraph's stream writer; `stream_answer` turns the graph's
custom stream into `candidates`, `stage`, `passages`, `token`, `retry` and `final` events
for the API, and LangGraph's own task stream into `node` events (a node starts or ends).

Latency marks (`AnswerResult.marks_ms`) and `stage` times are milliseconds since the run
started: since `stream_answer` started the graph when streamed (the clock of its `node`
events too), since the retrieve step started otherwise (`answer`). Marks:
`first_candidates_ms` (the provisional fused list), `first_passages_ms` (the reranked
passages), `first_token_ms` (the first answer text shown). They are not in `timings_ms`,
whose values are summed into the total latency.
"""

import re
import threading
import time
from collections.abc import Callable, Iterator
from typing import Literal, TypedDict

from langchain_core.runnables import RunnableConfig
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from navigator.answer.grade import Coverage, Grade, build_grade_prompt, parse_grade
from navigator.answer.labels import citation_label, is_binding
from navigator.answer.parse import NO_ANSWER, check_citations, parse_answer
from navigator.answer.prompt import build_prompt
from navigator.answer.trace import Diagnostic, LlmCall, ModelStart, Usage, diagnose
from navigator.corpus.model import Lang
from navigator.retrieval.search import Hit

ABSTAIN_TEXT = {
    "en": "The provisions retrieved do not answer this question.",
    "it": "Le disposizioni recuperate non rispondono a questa domanda.",
}
MAX_ATTEMPTS = 2
Reason = Literal["answered", "low_relevance", "no_relevant_source", "model", "citation_check"]
# optionally one ModelStart, then text deltas, then optionally one Usage
Complete = Callable[[str], Iterator[str | Usage | ModelStart]]
Grader = Callable[[str], str]  # prompt -> JSON verdict


class Citation(BaseModel):
    n: int
    chunk_id: str
    provision_id: str
    label: str
    heading: str
    text: str
    binding: bool
    relevance: float | None


class AnswerResult(BaseModel):
    question: str
    lang: Lang
    answer: str
    abstained: bool
    reason: Reason
    citations: list[Citation]
    passages: list[Hit]
    retried: bool
    timings_ms: dict[str, float]
    top_relevance: float | None
    graded: bool = False  # the source grader ran and its verdict could be read
    relevant: list[int] | None = None  # passages the grader kept; None = not graded
    coverage: Coverage | None = None
    missing: str | None = None  # what the provisions do not say, for a partial answer
    marks_ms: dict[str, float] = {}  # first candidates / passages / token, ms from the start
    calls: list[LlmCall] = []  # one per answer-model call (generate, generate_2)
    diagnostics: list[Diagnostic] = []  # problems and notable events, see answer/trace.py
    faults: list[str] = []  # demo faults provoked for this answer


class State(TypedDict, total=False):
    question: str
    lang: Lang
    hits: list[Hit]
    timings: dict[str, float]
    top_relevance: float | None
    raw: str
    problems: list[str]
    attempts: int
    grade: Grade | None
    t0: float  # time.perf_counter() when the retrieve step started
    marks: dict[str, float]
    calls: list[LlmCall]
    result: AnswerResult


def _since(t0: float) -> float:
    return round((time.perf_counter() - t0) * 1000, 2)


def _stage(t0: float, name: str, detail: dict | None = None) -> None:
    """A step inside a node starts (for the instant citation check: its result). `detail`
    holds only facts the code knows at that moment."""
    event: dict = {"stage": name, "t_ms": _since(t0)}
    if detail is not None:
        event["detail"] = detail
    get_stream_writer()(event)


class AnswerCancelled(Exception):
    """The client went away (or asked again): stop generating."""


# Leading characters the model may wrap the marker in ("**NO_ANSWER**", "`NO_ANSWER`");
# `parse_answer` reads the marker through the same wrapping.
_LEAD = re.compile(r"^[^A-Za-z0-9\[]+")


def _stream_deltas(
    deltas: Iterator[str | Usage | ModelStart],
    emit: Callable[[str], None],
    cancel: threading.Event | None = None,
    sink: dict | None = None,
    on_model: Callable[[ModelStart], None] | None = None,
    on_first: Callable[[], None] | None = None,
) -> str:
    """Forward deltas, holding back the start until it cannot be the abstention marker.

    Once the marker is seen nothing more is emitted (the model sometimes explains why it has
    no answer; that explanation is not an answer). Raises `AnswerCancelled` when `cancel` is
    set, closing the model's stream. `sink` receives the stream's `Usage` and the
    `time.perf_counter()` of its first and last text deltas. `on_model` is called with the
    stream's `ModelStart` (before the request), `on_first` at the first text delta, even one
    held back.
    """
    text, held, state = "", "", "undecided"  # -> "answer" or "marker"
    started = False
    for delta in deltas:
        if cancel is not None and cancel.is_set():
            close = getattr(deltas, "close", None)
            if close is not None:
                close()
            raise AnswerCancelled
        if isinstance(delta, Usage):
            if sink is not None:
                sink["usage"] = delta
            continue
        if isinstance(delta, ModelStart):
            if on_model is not None:
                on_model(delta)
            continue
        if not started:
            started = True
            if on_first is not None:
                on_first()
        if sink is not None:
            sink.setdefault("first", time.perf_counter())
            sink["last"] = time.perf_counter()
        text += delta
        if state == "answer":
            emit(delta)
            continue
        if state == "marker":
            continue
        held += delta
        probe = _LEAD.sub("", held)
        if probe.startswith(NO_ANSWER):
            state = "marker"
        elif probe and not NO_ANSWER.startswith(probe):
            state = "answer"
            emit(held)
    if state == "undecided" and held:
        emit(held)  # e.g. "NO": it ended before it could be the marker
    return text


def build_answer_graph(
    retriever,
    complete: Complete,
    threshold: float,
    k: int = 8,
    candidates: int = 50,
    grader: Grader | None = None,
    partial: bool = True,
    search_options: Callable[[str], dict] | None = None,
    mode: str = "hybrid_rerank",
    faults: tuple[str, ...] | list[str] = (),
):
    """`grader`: optional source grader (one LLM call returning JSON) run before the answer;
    without it every retrieved passage goes to the answer prompt. `partial=False` ("filter"
    mode) uses the verdict only to refuse and to drop passages: no partial-answer
    instruction, no partial note on the answer. `search_options(lang)`: extra keyword
    options of `Retriever.search` (expansion, parent articles), usually
    `Settings.search_options`. `mode`: the search mode (`hybrid` for the demo's `no_rerank`
    fault). `faults`: the demo faults in force, recorded in the result and its diagnostics
    (the faults themselves are applied by the caller)."""

    def retrieve(state: State, config: RunnableConfig) -> State:
        clock = config.get("configurable", {}).get("clock")  # set by `stream_answer`
        t0 = time.perf_counter() if clock is None else clock
        writer = get_stream_writer()
        marks: dict[str, float] = {}

        def progress(event: dict) -> None:
            if "candidates" in event:
                marks["first_candidates_ms"] = _since(t0)
                writer({"candidates": event["candidates"]})
            elif "stage" in event:
                _stage(t0, event["stage"], event.get("detail"))

        _stage(t0, "search", {"mode": mode, "candidates": candidates, "k": k})
        options = search_options(state["lang"]) if search_options else {}
        found = retriever.search(
            state["question"], state["lang"], mode=mode, k=k,
            candidates=candidates, relevance=True, progress=progress, **options,
        )  # fmt: skip
        relevances = [h.relevance for h in found.hits if h.relevance is not None]
        writer({"passages": found.hits})
        marks["first_passages_ms"] = _since(t0)
        return {
            "hits": found.hits,
            "timings": dict(found.timings_ms),
            "top_relevance": max(relevances) if relevances else None,
            "attempts": 0,
            "problems": [],
            "t0": t0,
            "marks": marks,
            "calls": [],
        }

    def gate(state: State) -> str:
        top = state.get("top_relevance")
        if top is None or top < threshold:
            return "finalize"
        return "grade" if grader is not None else "generate"

    def grade(state: State) -> State:
        _stage(state["t0"], "grade", {"passages": len(state["hits"])})
        start = time.perf_counter()
        raw = grader(build_grade_prompt(state["question"], state["lang"], state["hits"]))
        verdict = parse_grade(raw, len(state["hits"]))
        timings = {**state["timings"], "grade": round((time.perf_counter() - start) * 1000, 2)}
        get_stream_writer()({"graded": None if verdict is None else verdict.model_dump()})
        return {"grade": verdict, "timings": timings}

    def after_grade(state: State) -> str:
        verdict = state.get("grade")
        return "finalize" if verdict is not None and verdict.coverage == "none" else "generate"

    def generate(state: State, config: RunnableConfig) -> State:
        cancel = config.get("configurable", {}).get("cancel")
        if cancel is not None and cancel.is_set():
            raise AnswerCancelled
        attempts, t0 = state["attempts"], state["t0"]
        writer = get_stream_writer()
        if attempts:
            writer({"retry": state["problems"]})
        marks = dict(state.get("marks", {}))

        def emit(delta: str) -> None:
            marks.setdefault("first_token_ms", _since(t0))
            writer({"token": delta})

        verdict = state.get("grade")
        prompt = build_prompt(
            state["question"], state["lang"], state["hits"], state["problems"] or None,
            numbers=verdict.relevant if verdict else None,
            missing=verdict.missing
            if partial and verdict and verdict.coverage == "partial"
            else None,
        )  # fmt: skip
        shown = len(verdict.relevant) if verdict else len(state["hits"])
        detail = {"attempt": attempts + 1, "passages": shown, "prompt_chars": len(prompt)}
        _stage(t0, "generate", detail)

        def on_model(info: ModelStart) -> None:
            # Loading and reading the prompt cannot be told apart from the stream: a cold
            # model gets one `load` step, which ends at the first token like `prefill`.
            if info.loaded is False:
                _stage(t0, "load", {"model": info.model})
            else:
                _stage(t0, "prefill", {"model": info.model, "loaded": info.loaded})

        deltas = complete(prompt)  # may check the model's state first: not timed
        start = time.perf_counter()
        sink: dict = {}
        raw = _stream_deltas(
            deltas, emit, cancel, sink, on_model=on_model, on_first=lambda: _stage(t0, "write")
        )
        end = time.perf_counter()
        key = "generate" if attempts == 0 else f"generate_{attempts + 1}"
        timings = {**state["timings"], key: round((end - start) * 1000, 2)}
        calls = [*state.get("calls", []), _llm_call(key, sink, start, end)]
        return {
            "raw": raw, "attempts": attempts + 1, "timings": timings, "marks": marks,
            "calls": calls,
        }  # fmt: skip

    def check(state: State) -> State:
        verdict = state.get("grade")
        allowed = set(verdict.relevant) if verdict else len(state["hits"])
        parsed = parse_answer(state["raw"])
        problems = check_citations(parsed, allowed)
        _stage(state["t0"], "check", {
            "cited": parsed.cited, "shown": allowed if isinstance(allowed, int) else len(allowed),
            "abstained": parsed.abstained, "problems": problems,
        })  # fmt: skip
        return {"problems": problems}

    def after_check(state: State) -> str:
        if state["problems"] and state["attempts"] < MAX_ATTEMPTS:
            return "generate"
        return "finalize"

    def finalize(state: State) -> State:
        lang, hits = state["lang"], state.get("hits", [])
        attempts = state.get("attempts", 0)
        reason: Reason
        citations: list[Citation] = []
        verdict = state.get("grade")
        if attempts == 0 and verdict is not None:  # graded "none": nothing to answer from
            reason, text = "no_relevant_source", ABSTAIN_TEXT[lang]
        elif attempts == 0:
            reason, text = "low_relevance", ABSTAIN_TEXT[lang]
        elif state["problems"]:
            reason, text = "citation_check", ABSTAIN_TEXT[lang]
        else:
            parsed = parse_answer(state["raw"])
            if parsed.abstained:
                reason, text = "model", ABSTAIN_TEXT[lang]
            else:
                reason, text = "answered", parsed.text
                for n in parsed.cited:
                    hit = hits[n - 1]
                    citations.append(
                        Citation(
                            n=n,
                            chunk_id=hit.chunk_id,
                            provision_id=hit.provision_id,
                            label=citation_label(hit.provision_id, lang),
                            heading=hit.heading,
                            text=hit.text,
                            binding=is_binding(hit.provision_id),
                            relevance=hit.relevance,
                        )  # fmt: skip
                    )
        result = AnswerResult(
            question=state["question"], lang=lang, answer=text,
            abstained=reason != "answered", reason=reason, citations=citations,
            passages=hits, retried=attempts > 1, timings_ms=state.get("timings", {}),
            top_relevance=state.get("top_relevance"), graded=verdict is not None,
            relevant=verdict.relevant if verdict else None,
            coverage=verdict.coverage if verdict else None,
            missing=verdict.missing
            if verdict and (verdict.coverage == "none" or partial and verdict.coverage == "partial")
            else None,
            marks_ms=state.get("marks", {}),
            calls=state.get("calls", []),
            faults=list(faults),
        )  # fmt: skip
        result.diagnostics = diagnose(result, list(faults))
        return {"result": result}

    graph = StateGraph(State)
    graph.add_node("retrieve", retrieve)
    graph.add_node("grade", grade)
    graph.add_node("generate", generate)
    graph.add_node("check", check)
    graph.add_node("finalize", finalize)
    graph.add_edge(START, "retrieve")
    graph.add_conditional_edges("retrieve", gate, ["grade", "generate", "finalize"])
    graph.add_conditional_edges("grade", after_grade, ["generate", "finalize"])
    graph.add_edge("generate", "check")
    graph.add_conditional_edges("check", after_check, ["generate", "finalize"])
    graph.add_edge("finalize", END)
    return graph.compile()


def _llm_call(node: str, sink: dict, start: float, end: float) -> LlmCall:
    usage: Usage = sink.get("usage") or Usage()
    first, last = sink.get("first"), sink.get("last")
    decode_s = (last - first) if first is not None and last is not None else 0.0
    speed = None
    # Below half a second the window is too short to trust (a cold first call once gave
    # 136 tokens in 0.13 s): no speed rather than a wrong one.
    if usage.completion_tokens and decode_s >= 0.5:
        speed = round(usage.completion_tokens / decode_s, 1)
    return LlmCall(
        node=node,
        model=usage.model,
        prompt_tokens=usage.prompt_tokens,
        completion_tokens=usage.completion_tokens,
        ms=round((end - start) * 1000, 2),
        first_token_ms=None if first is None else round((first - start) * 1000, 2),
        tokens_per_s=speed,
        cold=usage.cold,
    )


def answer(question: str, lang: Lang, graph) -> AnswerResult:
    return graph.invoke({"question": question, "lang": lang})["result"]


def _node_event(task: dict, t0: float) -> dict:
    """A LangGraph `tasks` stream item -> a `node` event. Start items have no `result`; a
    node that raised has an `error`."""
    if "result" not in task:
        status = "start"
    else:
        status = "error" if task.get("error") is not None else "end"
    return {"event": "node", "node": task["name"], "status": status, "t_ms": _since(t0)}


def stream_answer(
    question: str, lang: Lang, graph, cancel: threading.Event | None = None
) -> Iterator[dict]:
    """Events: `node` (a LangGraph node starts, ends or fails: from LangGraph's own task
    stream, with `t_ms`), `candidates` (provisional fused hits, before the rerank), `stage`
    (a step inside a node starts: search, rerank, expand, grade, generate, load, prefill,
    write, check; with `t_ms` and, for most, a `detail` dict of facts known then),
    `passages` (hits), `graded` (the grader's verdict or None), `token` (text delta),
    `retry` (problems), `final` (result). Every `t_ms` is on one clock, started here.

    Setting `cancel` stops the model at its next delta; the stream then ends without `final`.
    """
    final: AnswerResult | None = None
    t0 = time.perf_counter()
    stream = graph.stream(
        {"question": question, "lang": lang},
        config={"configurable": {"cancel": cancel, "clock": t0}},
        stream_mode=["tasks", "custom", "values"],
    )
    try:
        for mode, chunk in stream:
            if cancel is not None and cancel.is_set():
                return
            if mode == "values":
                final = chunk.get("result", final)
            elif mode == "tasks":
                yield _node_event(chunk, t0)
            elif "candidates" in chunk:
                yield {"event": "candidates", "hits": chunk["candidates"]}
            elif "stage" in chunk:
                yield {
                    "event": "stage", "stage": chunk["stage"], "t_ms": chunk["t_ms"],
                    "detail": chunk.get("detail"),
                }  # fmt: skip
            elif "passages" in chunk:
                yield {"event": "passages", "hits": chunk["passages"]}
            elif "token" in chunk:
                yield {"event": "token", "text": chunk["token"]}
            elif "retry" in chunk:
                yield {"event": "retry", "problems": chunk["retry"]}
            elif "graded" in chunk:
                yield {"event": "graded", "grade": chunk["graded"]}
    except AnswerCancelled:
        return
    yield {"event": "final", "result": final}
