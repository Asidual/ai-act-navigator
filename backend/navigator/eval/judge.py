"""An automatic judge of the answers: is the answer right, and is each sentence backed by
the passage it cites.

A local model (qwen3 by default, not gemma4, which wrote the answers) answers the two
questions of the review sheet with two calls per answer: one compares the answer with the
golden set's reference answer and the cited passages; the other takes the answer sentence
by sentence. It is trusted only once it agrees with the labels of a review sheet: a
Cohen's kappa of at least KAPPA on both yes/no outcomes (answer right or incomplete;
every sentence supported), a rule fixed before the first run.
"""

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from navigator.answer.grade import _json_object
from navigator.answer.labels import citation_label
from navigator.eval.answers import AnswerItemResult
from navigator.eval.retrieval import git_sha
from navigator.eval.review import numbered_citations
from navigator.eval.stats import cohen_kappa

KAPPA = 0.6
# The full text of up to 8 cited provisions (<= 4000 characters each) and the answer.
JUDGE_CTX = 16384
Verdict = Literal["correct", "incomplete", "wrong", "should_refuse"]
SentenceVerdict = Literal["yes", "no", "no_claim"]
VERDICTS = ("correct", "incomplete", "wrong", "should_refuse")
SENTENCE_VERDICTS = ("yes", "no", "no_claim")

CORRECTNESS = """You check an answer to a question about the EU AI Act. You get the
question, a reference answer written for the test (or a note that the official texts do
not answer the question), the passages the answer cites, and the answer.

Judge what the answer says against the reference and the passages:
- "correct": it gives what the reference gives (in its own words is fine) and says
  nothing the reference or the passages contradict. Extra correct detail is fine.
- "incomplete": what it says is right, but it misses a point of the reference that the
  question needs.
- "wrong": it states something the reference or the passages contradict, or it answers a
  different question.
- "should_refuse": the reference says the official texts do not answer this question,
  and the answer answers it anyway.

Reply with JSON only: {"verdict": "correct" | "incomplete" | "wrong" | "should_refuse",
"reason": "one sentence"}"""

FAITHFULNESS = """You check whether each sentence of an answer about the EU AI Act is
backed by the passages it cites. The passages are numbered [n]; after each sentence, in
brackets, are the passages it cites.

For each sentence give one verdict:
- "yes": the passages it cites state it (a paraphrase is fine).
- "no": it adds something those passages do not state (another actor, a condition, a
  number, a deadline, a wider scope), or it makes a legal claim and cites nothing, or
  the claim is only in a passage it does not cite.
- "no_claim": it makes no legal claim (an introduction, a heading, a note that recitals
  are not binding).

Reply with JSON only, one entry per sentence:
{"sentences": [{"n": 1, "verdict": "yes" | "no" | "no_claim"}, ...]}"""

# v2, tuned on `dev` after v1 proved lenient on `test`: the same verdicts, with the
# definitions of the review sheet ("wrong" includes a claim the texts do not make), and the
# points and evidence written out before the verdict.
CORRECTNESS_V2 = """You check an answer to a question about the EU AI Act. You get the
question, a reference answer written for the test (or a note that the official texts do
not answer the question), the passages the answer cites, and the answer.

Work in this order before the verdict:
1. "points": the points of the reference answer that the question needs, and for each
   whether the answer gives it.
2. "extra_claims": every claim of the answer that neither the reference nor the
   passages make, or that they contradict: another actor, a condition, a number, a
   deadline, a wider or narrower scope, a duty stated as an option or the reverse.

Then the verdict, as a careful reader of the AI Act would give it:
- "correct": it gives every needed point and has no extra claim that changes what the
  law says. Extra detail a passage states is fine.
- "incomplete": no extra claim that changes what the law says, but it misses a needed
  point.
- "wrong": an extra claim changes what the law says (who must do what, when, under
  which condition), or it misses the main point, or it answers a different question.
- "should_refuse": the reference says the official texts do not answer this question,
  and the answer answers it anyway instead of saying the texts do not settle it.

Reply with JSON only:
{"points": [{"point": "...", "given": true | false}], "extra_claims": ["..."],
"verdict": "correct" | "incomplete" | "wrong" | "should_refuse", "reason": "one sentence"}"""

FAITHFULNESS_V2 = """You check whether each sentence of an answer about the EU AI Act is
backed by the passages it cites. The passages are numbered [n]; after each sentence, in
brackets, are the passages it cites.

For each sentence, first copy as "evidence" the words of the passages it cites that state
it (empty if there are none), then give one verdict:
- "yes": the evidence states the whole sentence: the same actor, condition, number,
  deadline and scope (a paraphrase is fine).
- "no": the evidence is empty, or the sentence says more than the evidence (another
  actor, a condition, a number, a deadline, a wider scope, a duty where the passage has
  an option), or the claim is only in a passage it does not cite, or it makes a legal
  claim and cites nothing.
- "no_claim": it makes no legal claim (an introduction, a heading, a note that recitals
  are not binding).

Reply with JSON only, one entry per sentence, in order:
{"sentences": [{"n": 1, "evidence": "...", "verdict": "yes" | "no" | "no_claim"}, ...]}"""

# v3, after v2 on `dev`: v2 called answers wrong for true remarks (that recitals are not
# binding) and for details a passage states; the sentence check went back to v1, which
# agreed with the labels once it saw the passages as the answer model did.
CORRECTNESS_V3 = """You check an answer to a question about the EU AI Act. You get the
question, a reference answer written for the test (or a note that the official texts do
not answer the question), the passages the answer cites, and the answer.

Before the verdict, write two lists:
- "missing": the points of the reference answer that the question needs and the answer
  does not give (empty if none).
- "changed": the claims of the answer that change what the law says, compared with the
  reference and the passages: a different actor, a condition added or dropped, another
  number or deadline, a wider or narrower scope, a duty stated as an option or the
  reverse (empty if none). Not a change: a paraphrase, a detail one of the passages
  states, a remark that recitals are not binding (that is true).

Then the verdict:
- "correct": both lists are empty, or "missing" holds only minor detail.
- "incomplete": "changed" is empty and the answer misses a point the question needs.
- "wrong": "changed" is not empty, or the answer misses the main point of the reference,
  or it answers a different question.
- "should_refuse": the reference says the official texts do not answer this question,
  and the answer answers it anyway instead of saying the texts do not settle it.

Reply with JSON only:
{"missing": ["..."], "changed": ["..."],
"verdict": "correct" | "incomplete" | "wrong" | "should_refuse", "reason": "one sentence"}"""

RUBRICS = {
    "v1": (CORRECTNESS, FAITHFULNESS),
    "v2": (CORRECTNESS_V2, FAITHFULNESS_V2),
    "v3": (CORRECTNESS_V3, FAITHFULNESS),
}
DEFAULT_RUBRIC = "v1"


def _rubric(rubric: str) -> tuple[str, str]:
    if rubric not in RUBRICS:
        raise ValueError(f"unknown judge rubric {rubric!r}; known: {', '.join(RUBRICS)}")
    return RUBRICS[rubric]


NOT_ANSWERED = "(none: the official texts do not answer this question)"
_GROUP = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
_BOUNDARY = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Þ\"«(*\-])")


class JudgedSentence(BaseModel):
    text: str
    cites: list[int]
    verdict: SentenceVerdict | None  # None: the judge's reply could not be read


class JudgeItem(BaseModel):
    id: str
    lang: str
    type: str
    answer: Verdict | None  # None: unreadable reply
    reason: str = ""
    sentences: list[JudgedSentence] = Field(default_factory=list)
    supported: Literal["yes", "no"] | None = None  # None: some sentence unreadable


class JudgeRun(BaseModel):
    meta: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, float | None] = Field(default_factory=dict)
    items: list[JudgeItem] = Field(default_factory=list)


def split_sentences(answer: str) -> list[tuple[str, list[int]]]:
    """The answer's sentences (each line, split at sentence ends), with the passage
    numbers each one cites."""
    out = []
    for line in answer.splitlines():
        for sentence in _BOUNDARY.split(line.strip()):
            if sentence.strip():
                cites: list[int] = []
                for group in _GROUP.findall(sentence):
                    cites += [int(x) for x in group.split(",") if int(x) not in cites]
                out.append((sentence.strip(), cites))
    return out


def _passages(item: AnswerItemResult, provision_text: Callable[[str, str], str]) -> str:
    return "\n\n".join(
        f"[{n}] {citation_label(pid, item.lang)}\n{provision_text(pid, item.lang)}"
        for n, pid in numbered_citations(item)
    )


def build_correctness_prompt(
    item: AnswerItemResult,
    reference: str | None,
    provision_text: Callable[[str, str], str],
    rubric: str = DEFAULT_RUBRIC,
) -> str:
    return "\n\n".join(
        [
            _rubric(rubric)[0],
            f"Question: {item.question}",
            f"Reference answer: {reference or NOT_ANSWERED}",
            "Passages the answer cites:\n\n" + _passages(item, provision_text),
            f"Answer:\n{item.answer}",
            "JSON:",
        ]
    )


def build_faithfulness_prompt(
    item: AnswerItemResult, provision_text: Callable[[str, str], str], rubric: str = DEFAULT_RUBRIC
) -> str:
    lines = []
    for k, (text, cites) in enumerate(split_sentences(item.answer), start=1):
        cited = ", ".join(f"[{n}]" for n in cites) if cites else "nothing"
        lines.append(f"{k}. {text} (cites {cited})")
    return "\n\n".join(
        [
            _rubric(rubric)[1],
            "Passages:\n\n" + _passages(item, provision_text),
            "Sentences:\n" + "\n".join(lines),
            "JSON:",
        ]
    )


def parse_correctness(raw: str) -> tuple[str, str] | None:
    data = _json_object(raw)
    if data is None or data.get("verdict") not in VERDICTS:
        return None
    reason = data.get("reason")
    return data["verdict"], reason.strip() if isinstance(reason, str) else ""


def parse_faithfulness(raw: str, n_sentences: int) -> list[str] | None:
    """One verdict per sentence, in order; None unless every sentence has a known one.
    The entries are read in order: models sometimes put the cited passage in "n"."""
    data = _json_object(raw)
    entries = data.get("sentences") if data else None
    if not isinstance(entries, list) or len(entries) != n_sentences:
        return None
    if not all(isinstance(e, dict) and e.get("verdict") in SENTENCE_VERDICTS for e in entries):
        return None
    return [e["verdict"] for e in entries]


def judge_item(
    item: AnswerItemResult,
    reference: str | None,
    provision_text: Callable[[str, str], str],
    complete: Callable[[str], str],
    rubric: str = DEFAULT_RUBRIC,
) -> JudgeItem:
    correctness = parse_correctness(
        complete(build_correctness_prompt(item, reference, provision_text, rubric))
    )
    sentences = split_sentences(item.answer)
    verdicts = parse_faithfulness(
        complete(build_faithfulness_prompt(item, provision_text, rubric)), len(sentences)
    )
    judged = [
        JudgedSentence(text=text, cites=cites, verdict=verdicts[k] if verdicts else None)
        for k, (text, cites) in enumerate(sentences)
    ]
    supported = None if verdicts is None else ("no" if "no" in verdicts else "yes")
    return JudgeItem(
        id=item.id, lang=item.lang, type=item.type,
        answer=correctness[0] if correctness else None,
        reason=correctness[1] if correctness else "", sentences=judged, supported=supported,
    )  # fmt: skip


def _share(hits: int, n: int) -> float | None:
    return round(hits / n, 4) if n else None


def judge_metrics(items: list[JudgeItem]) -> dict[str, float | None]:
    """Shares over the answers the judge could read: answerable questions answered
    right; answers and sentences supported by their citations (sentences with no legal
    claim left out)."""
    answerable = [i for i in items if i.type != "unanswerable" and i.answer]
    supported = [i for i in items if i.supported]
    sentences = [s.verdict for i in items for s in i.sentences if s.verdict in ("yes", "no")]
    return {
        "n": len(items),
        "unreadable": sum(1 for i in items if i.answer is None or i.supported is None),
        "correct": _share(sum(i.answer == "correct" for i in answerable), len(answerable)),
        "correct_or_incomplete": _share(
            sum(i.answer in ("correct", "incomplete") for i in answerable), len(answerable)
        ),
        "faithful_answers": _share(sum(i.supported == "yes" for i in supported), len(supported)),
        "faithful_sentences": _share(sentences.count("yes"), len(sentences)),
    }


def judge_agreement(
    items: list[JudgeItem], labels: dict[str, dict[str, str] | None]
) -> dict[str, Any]:
    """Agreement with a review sheet on its labelled items, as yes/no outcomes: the
    answer right or incomplete; every sentence supported."""
    both = [i for i in items if labels.get(i.id) and i.answer and i.supported]
    ok = ("correct", "incomplete")
    out: dict[str, Any] = {"n": len(both)}
    for key, judge_yes, label_yes in (
        ("answer", lambda i: i.answer in ok, lambda lab: lab["answer"] in ok),
        ("supported", lambda i: i.supported == "yes", lambda lab: lab["supported"] == "yes"),
    ):
        a = [judge_yes(i) for i in both]
        b = [label_yes(labels[i.id]) for i in both]
        out[f"{key}_agree"] = _share(sum(x == y for x, y in zip(a, b, strict=True)), len(both))
        out[f"{key}_kappa"] = cohen_kappa(a, b)
    out["validated"] = all(
        out[f"{k}_kappa"] is not None and out[f"{k}_kappa"] >= KAPPA
        for k in ("answer", "supported")
    )
    return out


def prompt_sha(rubric: str = DEFAULT_RUBRIC) -> str:
    """Identifies the judge's instructions, so agreement is tied to the prompts measured."""
    import hashlib

    correctness, faithfulness = _rubric(rubric)
    return hashlib.sha256((correctness + faithfulness).encode()).hexdigest()[:12]


def run_judge(
    items: list[AnswerItemResult],
    references: dict[str, str | None],
    provision_text: Callable[[str, str], str],
    complete: Callable[[str], str],
    meta: dict[str, Any],
    checkpoint: Path | None = None,
    progress=None,
    rubric: str = DEFAULT_RUBRIC,
) -> JudgeRun:
    """Judge every answered item (abstentions have nothing to judge). With `checkpoint`,
    each result is appended as soon as it is ready and an interrupted run resumes."""
    key = {**meta, "rubric": rubric, "prompt_sha": prompt_sha(rubric), "git_sha": git_sha()}
    done: dict[str, JudgeItem] = {}
    if checkpoint and checkpoint.exists():
        lines = [x for x in checkpoint.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not lines or json.loads(lines[0]) != {"checkpoint_of": key}:
            raise ValueError(
                f"{checkpoint} is the checkpoint of another setup or commit; delete it"
            )
        done = {j.id: j for j in (JudgeItem.model_validate_json(x) for x in lines[1:])}
    elif checkpoint:
        checkpoint.parent.mkdir(parents=True, exist_ok=True)
        checkpoint.write_text(
            json.dumps({"checkpoint_of": key}) + "\n", encoding="utf-8", newline="\n"
        )
    answered = [i for i in items if not i.abstained]
    results = []
    for n, item in enumerate(answered, start=1):
        if item.id in done:
            results.append(done[item.id])
            continue
        results.append(judge_item(item, references.get(item.id), provision_text, complete, rubric))
        if checkpoint:
            with checkpoint.open("a", encoding="utf-8", newline="\n") as f:
                f.write(results[-1].model_dump_json() + "\n")
        if progress:
            progress(n, len(answered), results[-1])
    meta = {**key, "created": datetime.now(UTC).isoformat()}
    return JudgeRun(meta=meta, metrics=judge_metrics(results), items=results)
