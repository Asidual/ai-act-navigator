"""Grade the retrieved passages against the question before answering.

The reranker scores whether a passage is about the question's topic; the grader, one LLM
call over the question and all passages, says whether they answer it: which passages
help, and whether together they cover the question fully, in part or not at all. It fails
open: a reply that cannot be read means "not graded", and every passage is kept.
"""

import json
import re
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel

from navigator.answer.prompt import passage_blocks
from navigator.corpus.model import Lang
from navigator.retrieval.search import Hit

Coverage = Literal["full", "partial", "none"]
GradeMode = Literal["off", "filter", "partial"]

GRADE_INSTRUCTIONS = """You check whether numbered passages of the EU AI Act answer a question.
Read the question and every passage. Then reply with JSON only, in this form:

{{"relevant": [numbers of the passages that help answer the question],
 "coverage": "full" | "partial" | "none",
 "missing": "what the question asks that the passages do not say, in a few words" or null}}

- "full": the relevant passages answer the whole question.
- "partial": they answer part of it; name the missing part in "missing", in {language}.
- "none": no passage answers the question, even in part (an unrelated question, or a detail
  the passages do not give). Then "relevant" is [].
A passage on the same topic that does not help answer this question is not relevant.
"""


class Grade(BaseModel):
    relevant: list[int]
    coverage: Coverage
    missing: str | None = None


def build_grade_prompt(question: str, lang: Lang, hits: list[Hit]) -> str:
    language = {"en": "English", "it": "Italian"}[lang]
    return "\n\n".join(
        [
            GRADE_INSTRUCTIONS.format(language=language),
            "Passages:\n\n" + "\n\n".join(passage_blocks(hits)),
            f"Question: {question}",
            "JSON:",
        ]
    )


def _json_object(raw: str) -> dict | None:
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(raw[start : end + 1])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def parse_grade(raw: str, n_passages: int) -> Grade | None:
    """The grader's verdict, or None when the reply cannot be used."""
    data = _json_object(raw)
    if data is None or data.get("coverage") not in ("full", "partial", "none"):
        return None
    numbers = data.get("relevant")
    if not isinstance(numbers, list):
        return None
    relevant: list[int] = []
    for value in numbers:
        if isinstance(value, int | str) and re.fullmatch(r"\s*\d+\s*", str(value)):
            n = int(value)
            if 1 <= n <= n_passages and n not in relevant:
                relevant.append(n)
    coverage = data["coverage"]
    if coverage == "none" or not relevant:
        coverage, relevant = "none", []
    missing = data.get("missing")
    missing = missing.strip() if isinstance(missing, str) and missing.strip() else None
    return Grade(relevant=relevant, coverage=coverage, missing=missing)


def grading_options(mode: GradeMode, model: str) -> dict:
    """`build_answer_graph` keyword arguments for a grading mode: `off` (no check),
    `filter` (refuse on "none", drop unhelpful passages), `partial` (also answer as
    explicitly partial)."""
    if mode == "off":
        return {"grader": None, "partial": True}
    return {"grader": ollama_complete(model), "partial": mode == "partial"}


def ollama_complete(model: str, num_ctx: int | None = None) -> Callable[[str], str]:
    """`grade(prompt)` returning the model's reply; thinking off, deterministic. No
    `format="json"`: Ollama's constrained decoding made the call 3-4x slower, and
    `parse_grade` reads JSON inside a ```json fence or prose anyway."""

    from navigator.answer.llm import NUM_CTX, load_litellm

    litellm = load_litellm()

    def grade(prompt: str) -> str:
        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            num_ctx=num_ctx or NUM_CTX,
            think=False,
        )
        return response.choices[0].message.content or ""

    return grade
