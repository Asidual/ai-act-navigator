"""Golden v4: every answerable `dev` item translated into the other language.

A translation keeps its source's labels (type, pair kind, expected and acceptable
provisions: provision ids are the same in both languages), so each pair differs only in
language. The translator sees the target-language text of the expected provisions for the
official terminology. Items come out as drafts (ids `tr-<source id>`) and are audited by
Claude agents before they join the set. Design:
`docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`.
"""

import logging

from navigator.corpus.model import Provision
from navigator.golden.generate import LANGUAGE, PROMPTS, Complete, _json_object
from navigator.golden.multihop import passage
from navigator.golden.schema import GoldenItem, split_for

log = logging.getLogger(__name__)
MAX_CHARS = 4000
OTHER = {"en": "it", "it": "en"}


def translation_sources(items: list[GoldenItem], split: str = "dev") -> list[GoldenItem]:
    """The approved answerable items of `split` written in their own language."""
    return [
        i for i in items
        if i.status == "approved" and i.type != "unanswerable" and i.split == split
        and i.origin != "translated"
    ]  # fmt: skip


def translate_items(
    sources: list[GoldenItem], provisions: list[Provision], complete: Complete, model: str
) -> tuple[list[GoldenItem], list[str]]:
    """Draft translations of `sources`, and the ids whose call failed or whose reply was not
    a JSON object with a non-empty question and answer."""
    template = (PROMPTS / "translate.md").read_text(encoding="utf-8")
    texts = {(p.lang, p.id): p for p in provisions}
    drafts: list[GoldenItem] = []
    failed: list[str] = []
    for src in sources:
        target = OTHER[src.lang]
        shown = [
            f"[{n}] {passage(texts[(target, pid)])[:MAX_CHARS]}"
            for n, pid in enumerate(src.expected_provisions, start=1)
            if (target, pid) in texts
        ]
        prompt = template.format(
            source_language=LANGUAGE[src.lang],
            target_language=LANGUAGE[target],
            question=src.question,
            answer=src.reference_answer or "",
            provisions="\n\n".join(shown),
        )
        try:
            reply = _json_object(complete(model, prompt)) or {}
        except Exception as exc:  # noqa: BLE001 - one failed call fails one item
            log.warning("translation of %s failed: %s", src.id, exc)
            reply = {}
        question, answer = reply.get("question"), reply.get("answer")
        if not all(isinstance(v, str) and v.strip() for v in (question, answer)):
            failed.append(src.id)
            continue
        item_id = f"tr-{src.id}"
        drafts.append(
            GoldenItem(
                id=item_id,
                lang=target,
                question=question.strip(),
                type=src.type,
                expected_provisions=list(src.expected_provisions),
                acceptable_provisions=list(src.acceptable_provisions),
                reference_answer=answer.strip(),
                origin="translated",
                status="draft",
                split=split_for(item_id),
                pair=src.pair,
                translation_of=src.id,
                notes=f"translated by {model} from {src.id}; candidate for golden v4, "
                "audited before use",
            )
        )
    return drafts, failed
