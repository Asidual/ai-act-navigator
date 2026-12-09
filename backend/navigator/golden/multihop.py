"""English multi-hop candidates for golden v3: pairs of three kinds, writer qwen3, judge gemma4.

Golden v1 built every multi-hop item from a provision and one it refers to, so expanding
search along cross-references would replay the generator's recipe. Here a third of the pairs
are cross-references (`xref`), a third are two paragraphs of one article that do not refer
to each other (`same_article`), and a third are two articles of one section or chapter that
do not refer to each other (`same_section`). The two provisions of a pair always lie in
different paragraphs, so no single chunk holds both.

Items come out as drafts: they are audited (by Claude agents, as for v2) before they join
the set. Design: `docs/superpowers/specs/2026-12-08-phase-c-english-multi-hop-design.md`.
"""

import logging
import random
from collections.abc import Sequence

from navigator.corpus.model import Provision
from navigator.golden.generate import PROMPTS, Complete, _json_object
from navigator.golden.schema import GoldenItem, PairKind, split_for

log = logging.getLogger(__name__)
MIN_CHARS = 80
MAX_CHARS = 4000
KINDS: tuple[PairKind, ...] = ("xref", "same_article", "same_section")
CHECKS = ("answerable", "natural", "self_contained", "answer_supported", "needs_both")
TYPE_RULE = (
    "- The question must need BOTH texts below: an answer from only one of them would be "
    "incomplete. Do not ask two separate questions joined by 'and'."
)


def passage(p: Provision) -> str:
    """The text as a reader needs it: a point keeps the lead-in of its paragraph."""
    return f"{p.lead_in}\n{p.text}" if p.lead_in else p.text


def paragraph_of(pid: str) -> str:
    return "/".join(pid.split("/")[:3])


def article_of(pid: str) -> str:
    return "/".join(pid.split("/")[:2])


def refers(a: Provision, target: str) -> bool:
    """`a` refers to `target`, to something inside it, or to something that contains it."""
    return any(
        r == target or r.startswith(target + "/") or target.startswith(r + "/")
        for r in a.cross_refs
    )


def _fits(p: Provision, exclude: set[tuple[str, str]]) -> bool:
    return MIN_CHARS <= len(p.text) <= MAX_CHARS and (p.lang, p.id) not in exclude


def plan_pairs(
    provisions: list[Provision],
    groups: dict[str, str],
    n: int,
    rng: random.Random,
    exclude: set[tuple[str, str]],
    kinds: Sequence[PairKind] = KINDS,
) -> list[tuple[PairKind, Provision, Provision]]:
    """Up to `n` English pairs of the given kinds, `n // len(kinds)` each, the rest to the
    first kind. A kind short of candidates yields fewer pairs; each provision is used once."""
    english = {p.id: p for p in provisions if p.lang == "en"}
    cands = sorted(
        (
            p
            for p in english.values()
            if p.kind == "article" and p.level in ("paragraph", "point") and _fits(p, exclude)
        ),
        key=lambda p: p.id,
    )
    rng.shuffle(cands)
    quota: dict[PairKind, int] = dict.fromkeys(KINDS, 0)
    quota.update({k: n // len(kinds) for k in kinds})
    quota[kinds[0]] += n - sum(quota.values())
    used: set[str] = set()
    pairs: list[tuple[PairKind, Provision, Provision]] = []

    def free(p: Provision) -> bool:
        return p.id not in used

    def add(kind: PairKind, a: Provision, b: Provision) -> None:
        pairs.append((kind, a, b))
        used.update((a.id, b.id))

    def count(kind: PairKind) -> int:
        return sum(k == kind for k, _, _ in pairs)

    for a in cands:
        if count("xref") >= quota["xref"]:
            break
        targets = sorted(
            (
                english[r]
                for r in set(a.cross_refs)
                if r in english
                and english[r].kind != "recital"
                and _fits(english[r], exclude)
                and free(english[r])
                and paragraph_of(r) != paragraph_of(a.id)
            ),
            key=lambda p: p.id,
        )
        if free(a) and targets:
            add("xref", a, rng.choice(targets))

    for a in cands:
        if count("same_article") >= quota["same_article"]:
            break
        if not free(a) or a.level != "paragraph":
            continue
        siblings = [
            b
            for b in cands
            if free(b)
            and b.id != a.id
            and b.level == "paragraph"
            and article_of(b.id) == article_of(a.id)
            and paragraph_of(b.id) != paragraph_of(a.id)
            and not refers(a, b.id)
            and not refers(b, a.id)
        ]
        if siblings:
            add("same_article", a, siblings[0])

    for a in cands:
        if count("same_section") >= quota["same_section"]:
            break
        group = groups.get(article_of(a.id))
        if not free(a) or group is None:
            continue
        others = [
            b
            for b in cands
            if free(b)
            and article_of(b.id) != article_of(a.id)
            and groups.get(article_of(b.id)) == group
            and not refers(a, article_of(b.id))
            and not refers(b, article_of(a.id))
        ]
        if others:
            add("same_section", a, others[0])
    return pairs


def generate_multihop(
    provisions: list[Provision],
    groups: dict[str, str],
    n: int,
    complete: Complete,
    writer: str,
    judge: str,
    seed: int,
    start_id: int = 1,
    exclude: set[tuple[str, str]] | None = None,
    kinds: Sequence[PairKind] = KINDS,
) -> list[GoldenItem]:
    """Draft multi-hop items (ids `mh-NNNN`) for the pairs the judge confirms.

    Every writer call comes first, then every judge call: two large local models may not fit
    in GPU memory together."""
    rng = random.Random(seed)

    def call(model: str, prompt: str) -> str:
        """A failed call (a timeout, a model that never stops) drops only its pair."""
        try:
            return complete(model, prompt)
        except Exception as exc:  # noqa: BLE001 - any model failure means "no draft"
            log.warning("model call failed (%s): %s", model, exc)
            return ""

    writer_tpl = (PROMPTS / "writer.md").read_text(encoding="utf-8")
    judge_tpl = (PROMPTS / "multihop_judge.md").read_text(encoding="utf-8")
    drafts: list[tuple[PairKind, Provision, Provision, str, str, str]] = []
    for kind, a, b in plan_pairs(provisions, groups, n, rng, exclude or set(), kinds):
        texts = f"[1] {passage(a)}\n\n[2] {passage(b)}"
        prompt = writer_tpl.format(language="English", type_rule=TYPE_RULE, provisions=texts)
        written = _json_object(call(writer, prompt)) or {}
        question, answer = written.get("question"), written.get("answer")
        if all(isinstance(v, str) and v.strip() for v in (question, answer)):
            drafts.append((kind, a, b, texts, question.strip(), answer.strip()))
    items: list[GoldenItem] = []
    for kind, a, b, texts, question, answer in drafts:
        prompt = judge_tpl.format(question=question, answer=answer, provisions=texts)
        verdict = _json_object(call(judge, prompt))
        if not verdict or not all(verdict.get(c) is True for c in CHECKS):
            continue
        item_id = f"mh-{start_id + len(items):04d}"
        items.append(
            GoldenItem(
                id=item_id,
                lang="en",
                question=question,
                type="multi_hop",
                expected_provisions=[a.id, b.id],
                reference_answer=answer,
                origin="generated",
                status="draft",
                split=split_for(item_id),
                pair=kind,
                notes=(
                    f"writer={writer}; judge={judge}; pair={kind}; "
                    "candidate for golden v3, audited before use"
                ),
            )
        )
    return items
