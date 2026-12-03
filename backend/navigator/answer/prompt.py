"""The answer prompt: numbered passages, citation rules and the abstention marker."""

from navigator.answer.labels import is_binding
from navigator.answer.parse import NO_ANSWER
from navigator.corpus.model import Lang
from navigator.retrieval.search import Hit

LANGUAGE = {"en": "English", "it": "Italian"}

INSTRUCTIONS = """You answer questions about the EU AI Act (Regulation (EU) 2024/1689, as amended).
Use ONLY the numbered passages below. Do not use outside knowledge.

Rules:
- Answer in {language}, in 2 to 6 sentences, plainly, for a non-lawyer.
- After every sentence that states something from a passage, cite it as [n], e.g. [2] or [1][3].
- Cite only passage numbers that exist below. Never invent provisions or numbers.
- Base the answer on the binding provisions (articles, annexes) when they cover the point;
  use recitals only to explain them. If a point rests only on a recital, say once that
  recitals are not binding.
- If the passages do not answer the question, reply with exactly {marker} and nothing else.
"""

PARTIAL = (
    "The passages answer this question only in part. Not covered: {missing}. Answer what "
    "the passages do say, and state plainly that the provisions do not say the rest."
)


def passage_blocks(hits: list[Hit], numbers: list[int] | None = None) -> list[str]:
    """`[n] heading` + text for each passage, keeping each passage's original number.

    The indexed passage carries the parent's lead-in ("Deployers shall ... consisting of:"),
    without which a point such as "(f) the measures ..." cannot be understood.
    """
    chosen = numbers if numbers is not None else list(range(1, len(hits) + 1))
    blocks = []
    for n in chosen:
        hit = hits[n - 1]
        note = "" if is_binding(hit.provision_id) else " (recital, not binding)"
        body = hit.passage.split("\n", 1)[1] if "\n" in hit.passage else hit.text
        blocks.append(f"[{n}] {hit.heading}{note}\n{body}")
    return blocks


def build_prompt(
    question: str,
    lang: Lang,
    hits: list[Hit],
    problems: list[str] | None = None,
    numbers: list[int] | None = None,
    missing: str | None = None,
) -> str:
    """`numbers`: the passages to show (all by default); `missing`: what the grader found
    the passages do not cover, for a partial answer."""
    parts = [
        INSTRUCTIONS.format(language=LANGUAGE[lang], marker=NO_ANSWER),
        "Passages:\n\n" + "\n\n".join(passage_blocks(hits, numbers)),
        f"Question: {question}",
    ]
    if missing:
        parts.append(PARTIAL.format(missing=missing))
    if problems:
        parts.append(
            "Your previous answer was rejected: "
            + "; ".join(problems)
            + f". Answer again following the rules, or reply {NO_ANSWER}."
        )
    parts.append("Answer:")
    return "\n\n".join(parts)
