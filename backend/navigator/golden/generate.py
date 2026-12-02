"""Writer + blind-judge generation of golden-set drafts.

A writer model turns a sampled provision (or a provision and one it refers to) into a question.
A judge model from another family sees only the question and the source texts, never the
writer's prompt, and must confirm the question is answerable, natural and self-contained.
Survivors are drafts: the author reviews every one before it counts.
"""

import json
import random
import re
from collections.abc import Callable
from pathlib import Path

from navigator.corpus.model import Provision
from navigator.golden.schema import GoldenItem, split_for

PROMPTS = Path(__file__).with_name("prompts")
LANGUAGE = {"en": "English", "it": "Italian"}
KIND_SHARE = {"article": 0.60, "annex": 0.25, "recital": 0.15}
MULTI_HOP_SHARE = 0.3
MIN_CHARS = 80

Complete = Callable[[str, str], str]


def _json_object(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _candidates(provisions: list[Provision], lang: str) -> dict[str, list[Provision]]:
    pools: dict[str, list[Provision]] = {kind: [] for kind in KIND_SHARE}
    for p in provisions:
        if p.lang != lang or len(p.text) < MIN_CHARS:
            continue
        if p.level in ("paragraph", "recital") or (p.level == "point" and p.kind == "annex"):
            pools[p.kind].append(p)
        elif p.level == "article" and p.kind == "article" and not p.own_text:
            continue
    return pools


def _sample(pools: dict[str, list[Provision]], n: int, rng: random.Random) -> list[Provision]:
    for pool in pools.values():
        pool.sort(key=lambda p: p.id)
        rng.shuffle(pool)
    quotas = {kind: round(n * share) for kind, share in KIND_SHARE.items()}
    quotas["article"] += n - sum(quotas.values())
    picked: list[Provision] = []
    for kind, quota in quotas.items():
        picked += pools[kind][:quota]
        pools[kind] = pools[kind][quota:]
    leftovers = [p for kind in KIND_SHARE for p in pools[kind]]
    picked += leftovers[: n - len(picked)]
    return picked


def generate(
    provisions: list[Provision],
    n: int,
    complete: Complete,
    writer: str,
    judge: str,
    seed: int,
    start_id: int = 1,
) -> list[GoldenItem]:
    """Up to `n` draft items, half English and half Italian; failed or rejected ones are dropped."""
    rng = random.Random(seed)
    by_key = {(p.lang, p.id): p for p in provisions}
    writer_tpl = (PROMPTS / "writer.md").read_text(encoding="utf-8")
    judge_tpl = (PROMPTS / "judge.md").read_text(encoding="utf-8")
    plan: list[tuple[str, list[Provision]]] = []
    for lang, count in (("en", n - n // 2), ("it", n // 2)):
        for p in _sample(_candidates(provisions, lang), count, rng):
            refs = [r for r in p.cross_refs if (lang, r) in by_key]
            if p.kind == "article" and refs and rng.random() < MULTI_HOP_SHARE:
                plan.append(("multi_hop", [p, by_key[(lang, rng.choice(refs))]]))
            else:
                plan.append(("recital" if p.kind == "recital" else "factual", [p]))
    items: list[GoldenItem] = []
    for qtype, sources in plan:
        lang = sources[0].lang
        texts = "\n\n".join(f"[{i + 1}] {p.text}" for i, p in enumerate(sources))
        type_rule = (
            "- The question must need BOTH texts below to be answered: the first text refers to "
            "the second."
            if qtype == "multi_hop"
            else ""
        )
        written = _json_object(
            complete(
                writer,
                writer_tpl.format(language=LANGUAGE[lang], type_rule=type_rule, provisions=texts),
            )  # fmt: skip
        )
        question = (written or {}).get("question")
        if not isinstance(question, str) or not question.strip():
            continue
        verdict = _json_object(
            complete(judge, judge_tpl.format(question=question, provisions=texts))
        )
        checks = ("answerable", "natural", "self_contained")
        if not verdict or not all(verdict.get(c) is True for c in checks):
            continue
        item_id = f"qa-{start_id + len(items):04d}"
        items.append(
            GoldenItem(
                id=item_id,
                lang=lang,
                question=question.strip(),
                type=qtype,
                expected_provisions=[p.id for p in sources],
                origin="generated",
                status="draft",
                split=split_for(item_id),
                notes=f"writer={writer}; judge={judge}",
            )
        )
    return items


def litellm_complete(model: str, prompt: str, think: bool | None = False) -> str:
    """Call a local model through LiteLLM (e.g. `ollama_chat/gemma4:26b`). No paid APIs.

    Thinking is off by default: with it, gemma4 spends ~1500 tokens reasoning, is ~4x slower
    and sometimes returns an empty answer. `think=None` leaves the model's default."""
    import litellm

    extra = {} if think is None else {"think": think}
    response = litellm.completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        **extra,
    )
    return response.choices[0].message.content or ""
