"""A review sheet for answers, filled in by a person and read back as labels.

The sheet holds the answers worth a human look (those that cite none of the expected
provisions, and unanswerable questions that got an answer) mixed, in a seeded random
order, with a sample of ordinary answers as controls, so the reviewer cannot tell which
is which. It shows the question, the answer, the passages the answer cites and the
provisions the golden set expects, and asks three questions with tick boxes. No verdict
of ours is shown: the labels must be the reviewer's own, because they are also used to
validate an automatic judge.
"""

import random
import re
from collections.abc import Callable

from navigator.answer.labels import citation_label
from navigator.answer.parse import parse_answer
from navigator.eval.answers import AnswerItemResult
from navigator.eval.metrics import covers

SEED = 0

QUESTIONS: list[tuple[str, str, list[tuple[str, str]]]] = [
    (
        "answer",
        "Is the answer right?",
        [
            ("correct and complete", "correct"),
            ("correct but incomplete", "incomplete"),
            ("wrong", "wrong"),
            ("the texts do not answer this question: it should have refused", "should_refuse"),
        ],
    ),
    (
        "supported",
        "Is every statement supported by the passage it cites?",
        [
            ("yes", "yes"),
            ("no, a sentence says something its cited passage does not", "no"),
        ],
    ),
    (
        "golden",
        "Is the golden-set label right (the expected provisions, or 'not answered')?",
        [
            ("right", "right"),
            ("incomplete: other provisions answer it too", "incomplete"),
            (
                "wrong: the expected provisions do not answer it, or the texts do answer "
                "a question marked as not answered",
                "wrong",
            ),
            ("the question itself is unclear or flawed", "flawed"),
        ],
    ),
]

HEADER = """# Answer review: {name}

For each answer below, tick **one box per question** (replace `[ ]` with `[x]`) and,
if useful, a short note on the line that starts with Note. Skip nothing you have started: an item is
either untouched or fully answered. The order is random; the sheet does not say why an
item was picked. Check `navigator eval review-status --sheet <this file>` at any time.

- **Is the answer right?** Judge it against the texts shown, as a careful reader of the
  AI Act would. "Incomplete" means right but missing something the texts say.
- **Is every statement supported?** Each sentence must be backed by the passage its
  `[n]` points to, not just by some passage.
- **Is the golden-set label right?** The golden set was written by a model; this asks
  whether its expected provisions are the ones that answer the question.

"""


def _cites_expected(item: AnswerItemResult) -> bool:
    return any(covers(c, e) for c in item.cited for e in item.expected)


def select_for_review(
    items: list[AnswerItemResult], controls: int = 20, seed: int = SEED
) -> list[AnswerItemResult]:
    """Every answer that cites none of the expected provisions, every answered
    unanswerable question, and `controls` other answers at random; shuffled."""
    answered = [i for i in items if not i.abstained]
    suspects = [
        i for i in answered
        if i.type == "unanswerable" or not _cites_expected(i)
    ]  # fmt: skip
    rest = [i for i in answered if i not in suspects]
    rng = random.Random(seed)
    chosen = suspects + rng.sample(rest, min(controls, len(rest)))
    rng.shuffle(chosen)
    return chosen


def _quote(text: str) -> str:
    return "\n".join("> " + line if line else ">" for line in text.strip().splitlines())


def numbered_citations(item: AnswerItemResult) -> list[tuple[int, str]]:
    """(n, provision id) of each passage the answer cites, in number order: the run
    stores the cited provisions in order of first citation."""
    numbers = parse_answer(item.answer).cited
    if len(numbers) != len(item.cited):
        numbers = list(range(1, len(item.cited) + 1))
    return sorted(zip(numbers, item.cited, strict=True))


_GOLDEN = re.compile(r"<!-- golden_sha256: (\w+) -->")


def sheet_golden(sheet: str) -> str | None:
    """The golden set the sheet's run was scored on, if the sheet records it."""
    m = _GOLDEN.search(sheet)
    return m.group(1) if m else None


def render_sheet(
    items: list[AnswerItemResult],
    provision_text: Callable[[str, str], str],
    name: str = "answers",
    golden_sha: str | None = None,
) -> str:
    parts = [HEADER.format(name=name)]
    if golden_sha:
        parts.append(f"<!-- golden_sha256: {golden_sha} -->\n\n")
    for k, item in enumerate(items, start=1):
        parts.append(f"---\n\n## {k}. {item.id} ({item.lang}, {item.type})\n\n")
        parts.append(f"<!-- id: {item.id} -->\n\n**Question:** {item.question}\n\n")
        parts.append(f"**Answer:**\n\n{_quote(item.answer)}\n\n**Passages the answer cites**\n\n")
        for n, pid in numbered_citations(item):
            label = citation_label(pid, item.lang)
            parts.append(f"- **[{n}] {label}**\n\n{_quote(provision_text(pid, item.lang))}\n\n")
        parts.append("**Provisions the golden set expects**\n\n")
        if not item.expected:
            parts.append(
                "None: the golden set marks this question as not answered by the texts.\n\n"
            )
        for pid in item.expected:
            label = citation_label(pid, item.lang)
            parts.append(f"- **{label}**\n\n{_quote(provision_text(pid, item.lang))}\n\n")
        for _, question, options in QUESTIONS:
            parts.append(f"**{question}**\n\n")
            parts += [f"- [ ] {text}\n" for text, _ in options]
            parts.append("\n")
        parts.append("Note:\n\n")
    return "".join(parts)


_ITEM = re.compile(r"<!-- id: (\S+) -->")
_TICK = re.compile(r"^- \[([ xX])\] (.+)$", re.M)
_NOTE = re.compile(r"^Note:(.*)$", re.M)


def parse_sheet(sheet: str) -> dict[str, dict[str, str] | None]:
    """Labels per item id; None for an item not reviewed yet. Raises ValueError, naming
    the item, for two ticks in one question or a half-filled item."""
    marks = list(_ITEM.finditer(sheet))
    labels: dict[str, dict[str, str] | None] = {}
    for k, mark in enumerate(marks):
        block = sheet[mark.end() : marks[k + 1].start() if k + 1 < len(marks) else len(sheet)]
        ticked = {text.strip() for box, text in _TICK.findall(block) if box in "xX"}
        note = _NOTE.search(block)
        result: dict[str, str] = {}
        for key, _, options in QUESTIONS:
            chosen = [value for text, value in options if text in ticked]
            if len(chosen) > 1:
                raise ValueError(f"{mark.group(1)}: more than one box ticked for '{key}'")
            if chosen:
                result[key] = chosen[0]
        if not result:
            labels[mark.group(1)] = None
            continue
        if len(result) < len(QUESTIONS):
            missing = [key for key, _, _ in QUESTIONS if key not in result]
            raise ValueError(f"{mark.group(1)}: no box ticked for {', '.join(missing)}")
        result["note"] = note.group(1).strip() if note else ""
        labels[mark.group(1)] = result
    return labels


MAX_TEXT = 4000


def provision_texts(chunks) -> Callable[[str, str], str]:
    """`text(provision_id, lang)`: the text of a provision in one language, joined from
    its chunks and those of the provisions under it (a paragraph's points), in corpus
    order; capped at MAX_TEXT characters. A provision that is its own chunk reads as the
    answer model saw it: heading, the parent's lead-in, then the text."""
    by_lang: dict[str, list] = {}
    for chunk in chunks:
        by_lang.setdefault(chunk.lang, []).append(chunk)

    def under(provision_id: str, lang: str) -> list[str]:
        found = [
            c for c in by_lang.get(lang, [])
            if c.provision_id == provision_id or c.provision_id.startswith(provision_id + "/")
        ]  # fmt: skip
        if found and all(c.provision_id == provision_id for c in found):
            return [found[0].embed_text] + [c.text for c in found[1:]]
        return [c.text for c in found]

    def text(provision_id: str, lang: str) -> str:
        parts = under(provision_id, lang)
        parent = provision_id
        while not parts and parent.count("/") > 1:  # a point kept inside its parent's chunk
            parent = parent.rsplit("/", 1)[0]
            if found := under(parent, lang):
                parts = [f"(from {parent})", *found]
        if not parts:
            return f"({provision_id} is not in the corpus)"
        joined = "\n".join(parts)
        return joined if len(joined) <= MAX_TEXT else joined[:MAX_TEXT] + " [...]"

    return text


def write_sheet(
    items: list[AnswerItemResult],
    provision_text: Callable[[str, str], str],
    out,
    name: str = "answers",
    golden_sha: str | None = None,
) -> None:
    """Write a new sheet; never overwrite one, which may hold a reviewer's work."""
    if out.exists():
        raise FileExistsError(f"{out} exists and may hold review work; choose another name")
    out.parent.mkdir(parents=True, exist_ok=True)
    text = render_sheet(items, provision_text, name, golden_sha)
    out.write_text(text, encoding="utf-8", newline="\n")


GROUPS = ("control", "cites none of the expected", "unanswerable, answered")
COUNTS = ("n", "correct", "incomplete", "wrong", "should_refuse", "unsupported",
          "golden_incomplete", "golden_wrong", "golden_flawed")  # fmt: skip
_TITLE = re.compile(r"^# Answer review(?: \((.+?)\))?: ", re.M)


def group_of(item: AnswerItemResult) -> str:
    """Why an answer was put on the sheet (the sheet itself does not say)."""
    if item.type == "unanswerable":
        return GROUPS[2]
    return GROUPS[0] if _cites_expected(item) else GROUPS[1]


def labelled_by(sheet: str) -> str:
    """Who ticked the boxes: what the title says in brackets, else a person."""
    title = _TITLE.search(sheet)
    return title.group(1) if title and title.group(1) else "a person"


def review_summary(
    labels: dict[str, dict[str, str] | None], items: list[AnswerItemResult]
) -> dict[str, dict[str, int]]:
    """Label counts per group, then for all items and per language. Every item of the
    sheet must be labelled."""
    if missing := [i for i, v in labels.items() if not v]:
        raise ValueError(f"not reviewed yet: {', '.join(missing)}")
    by_id = {i.id: i for i in items}
    rows: dict[str, dict[str, int]] = {}
    langs = sorted({by_id[i].lang for i in labels})
    for name in (*GROUPS, "all", *(f"all, {lang}" for lang in langs)):
        rows[name] = dict.fromkeys(COUNTS, 0)
    for id_, lab in labels.items():
        item = by_id[id_]
        for name in (group_of(item), "all", f"all, {item.lang}"):
            row = rows[name]
            row["n"] += 1
            row[lab["answer"]] += 1
            row["unsupported"] += lab["supported"] == "no"
            if lab["golden"] != "right":
                row[f"golden_{lab['golden']}"] += 1
    return {name: row for name, row in rows.items() if row["n"]}
