"""The answer path as a LangGraph graph: retrieve -> relevance gate -> generate -> citation
check -> (one retry) -> final answer, or abstention.

The model call is injected (`complete(prompt)` yields text deltas), so tests run without
Ollama. Deltas are forwarded with LangGraph's stream writer; `stream_answer` turns the graph's
custom stream into `passages`, `token`, `retry` and `final` events for the API.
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

from navigator.answer.labels import citation_label, is_binding
from navigator.answer.parse import NO_ANSWER, check_citations, parse_answer
from navigator.answer.prompt import build_prompt
from navigator.corpus.model import Lang
from navigator.retrieval.search import Hit

ABSTAIN_TEXT = {
    "en": "The provisions retrieved do not answer this question.",
    "it": "Le disposizioni recuperate non rispondono a questa domanda.",
}
MAX_ATTEMPTS = 2
Reason = Literal["answered", "low_relevance", "model", "citation_check"]
Complete = Callable[[str], Iterator[str]]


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


class State(TypedDict, total=False):
    question: str
    lang: Lang
    hits: list[Hit]
    timings: dict[str, float]
    top_relevance: float | None
    raw: str
    problems: list[str]
    attempts: int
    result: AnswerResult


class AnswerCancelled(Exception):
    """The client went away (or asked again): stop generating."""


# Leading characters the model may wrap the marker in ("**NO_ANSWER**", "`NO_ANSWER`");
# `parse_answer` reads the marker through the same wrapping.
_LEAD = re.compile(r"^[^A-Za-z0-9\[]+")


def _stream_deltas(
    deltas: Iterator[str], emit: Callable[[str], None], cancel: threading.Event | None = None
) -> str:
    """Forward deltas, holding back the start until it cannot be the abstention marker.

    Once the marker is seen nothing more is emitted (the model sometimes explains why it has
    no answer; that explanation is not an answer). Raises `AnswerCancelled` when `cancel` is
    set, closing the model's stream.
    """
    text, held, state = "", "", "undecided"  # -> "answer" or "marker"
    for delta in deltas:
        if cancel is not None and cancel.is_set():
            close = getattr(deltas, "close", None)
            if close is not None:
                close()
            raise AnswerCancelled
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
    retriever, complete: Complete, threshold: float, k: int = 8, candidates: int = 50
):
    def retrieve(state: State) -> State:
        found = retriever.search(
            state["question"], state["lang"], mode="hybrid_rerank", k=k,
            candidates=candidates, relevance=True,
        )  # fmt: skip
        relevances = [h.relevance for h in found.hits if h.relevance is not None]
        get_stream_writer()({"passages": found.hits})
        return {
            "hits": found.hits,
            "timings": dict(found.timings_ms),
            "top_relevance": max(relevances) if relevances else None,
            "attempts": 0,
            "problems": [],
        }

    def gate(state: State) -> str:
        top = state.get("top_relevance")
        return "generate" if top is not None and top >= threshold else "finalize"

    def generate(state: State, config: RunnableConfig) -> State:
        cancel = config.get("configurable", {}).get("cancel")
        if cancel is not None and cancel.is_set():
            raise AnswerCancelled
        attempts = state["attempts"]
        writer = get_stream_writer()
        if attempts:
            writer({"retry": state["problems"]})
        prompt = build_prompt(
            state["question"], state["lang"], state["hits"], state["problems"] or None
        )
        start = time.perf_counter()
        raw = _stream_deltas(complete(prompt), lambda d: writer({"token": d}), cancel)
        key = "generate" if attempts == 0 else f"generate_{attempts + 1}"
        timings = {**state["timings"], key: round((time.perf_counter() - start) * 1000, 2)}
        return {"raw": raw, "attempts": attempts + 1, "timings": timings}

    def check(state: State) -> State:
        problems = check_citations(parse_answer(state["raw"]), len(state["hits"]))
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
        if attempts == 0:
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
            top_relevance=state.get("top_relevance"),
        )  # fmt: skip
        return {"result": result}

    graph = StateGraph(State)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate", generate)
    graph.add_node("check", check)
    graph.add_node("finalize", finalize)
    graph.add_edge(START, "retrieve")
    graph.add_conditional_edges("retrieve", gate, ["generate", "finalize"])
    graph.add_edge("generate", "check")
    graph.add_conditional_edges("check", after_check, ["generate", "finalize"])
    graph.add_edge("finalize", END)
    return graph.compile()


def answer(question: str, lang: Lang, graph) -> AnswerResult:
    return graph.invoke({"question": question, "lang": lang})["result"]


def stream_answer(
    question: str, lang: Lang, graph, cancel: threading.Event | None = None
) -> Iterator[dict]:
    """Events: `passages` (hits), `token` (text delta), `retry` (problems), `final` (result).

    Setting `cancel` stops the model at its next delta; the stream then ends without `final`.
    """
    final: AnswerResult | None = None
    stream = graph.stream(
        {"question": question, "lang": lang},
        config={"configurable": {"cancel": cancel}},
        stream_mode=["custom", "values"],
    )
    try:
        for mode, chunk in stream:
            if cancel is not None and cancel.is_set():
                return
            if mode == "values":
                final = chunk.get("result", final)
            elif "passages" in chunk:
                yield {"event": "passages", "hits": chunk["passages"]}
            elif "token" in chunk:
                yield {"event": "token", "text": chunk["token"]}
            elif "retry" in chunk:
                yield {"event": "retry", "problems": chunk["retry"]}
    except AnswerCancelled:
        return
    yield {"event": "final", "result": final}
