"""Writer + blind-judge generation of golden-set drafts.

A writer model turns a sampled provision (or a provision and one it refers to) into a question.
A judge model from another family sees only the question and the source texts, never the
writer's prompt, and must confirm the question is answerable, natural and self-contained.
The writer also writes a reference answer, which the judge checks against the texts.
Survivors are approved automatically (marked with AUTO_NOTE) or kept as drafts for review.
"""

import json
import random
import re
from collections.abc import Callable, Collection, Iterable
from pathlib import Path

from navigator.corpus.model import Provision
from navigator.golden.schema import AUTO_NOTE, GoldenItem, split_for

PROMPTS = Path(__file__).with_name("prompts")
LANGUAGE = {"en": "English", "it": "Italian"}
KIND_SHARE = {"article": 0.60, "annex": 0.25, "recital": 0.15}
MULTI_HOP_SHARE = 0.3
MIN_CHARS = 80

Complete = Callable[[str, str], str]
Search = Callable[[str, str], list[str]]  # (question, lang) -> passage texts
ABSTAIN = {
    "en": "The AI Act texts in the corpus do not answer this question.",
    "it": "I testi dell'AI Act nel corpus non rispondono a questa domanda.",
}
INDEX_PROBE = {"en": "artificial intelligence", "it": "intelligenza artificiale"}
SEED_NOTE = re.compile(r"(?:^|; )from=([^;]+)")


def _json_object(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _candidates(
    provisions: list[Provision], lang: str, exclude: set[tuple[str, str]] = frozenset()
) -> dict[str, list[Provision]]:
    pools: dict[str, list[Provision]] = {kind: [] for kind in KIND_SHARE}
    for p in provisions:
        if p.lang != lang or len(p.text) < MIN_CHARS or (p.lang, p.id) in exclude:
            continue
        if p.level in ("paragraph", "recital") or (p.level == "point" and p.kind == "annex"):
            pools[p.kind].append(p)
        elif p.level == "article" and p.kind == "article" and not p.own_text:
            continue
    return pools


def _sample(
    pools: dict[str, list[Provision]],
    n: int,
    rng: random.Random,
    kinds: Collection[str] | None = None,
) -> list[Provision]:
    """`n` provisions, by kind in the shares of KIND_SHARE (among `kinds` only, if given)."""
    shares = {k: s for k, s in KIND_SHARE.items() if kinds is None or k in kinds}
    total = 1.0 if kinds is None else sum(shares.values())
    for pool in pools.values():
        pool.sort(key=lambda p: p.id)
        rng.shuffle(pool)
    quotas = {kind: round(n * share / total) for kind, share in shares.items()}
    quotas[next(iter(quotas))] += n - sum(quotas.values())
    picked: list[Provision] = []
    for kind, quota in quotas.items():
        picked += pools[kind][:quota]
        pools[kind] = pools[kind][quota:]
    leftovers = [p for kind in shares for p in pools[kind]]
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
    approve: bool = True,
    exclude: set[tuple[str, str]] | None = None,
    kinds: Collection[str] | None = None,
    id_prefix: str = "qa",
) -> list[GoldenItem]:
    """Up to `n` items, half English and half Italian; failed or rejected ones are dropped.

    `exclude` holds (lang, provision id) pairs that are never sampled (already used).
    `kinds` limits the provisions sampled (e.g. `{"recital"}` for golden v5); ids are
    `<id_prefix>-NNNN`."""
    if kinds is not None and (unknown := set(kinds) - set(KIND_SHARE)):
        raise ValueError(f"unknown provision kind {sorted(unknown)}: use {', '.join(KIND_SHARE)}")
    rng = random.Random(seed)
    by_key = {(p.lang, p.id): p for p in provisions}
    writer_tpl = (PROMPTS / "writer.md").read_text(encoding="utf-8")
    judge_tpl = (PROMPTS / "judge.md").read_text(encoding="utf-8")
    plan: list[tuple[str, list[Provision]]] = []
    for lang, count in (("en", n - n // 2), ("it", n // 2)):
        for p in _sample(_candidates(provisions, lang, exclude or set()), count, rng, kinds):
            refs = [r for r in p.cross_refs if (lang, r) in by_key]
            if p.kind == "article" and refs and rng.random() < MULTI_HOP_SHARE:
                plan.append(("multi_hop", [p, by_key[(lang, rng.choice(refs))]]))
            else:
                plan.append(("recital" if p.kind == "recital" else "factual", [p]))
    # Phase 1: every writer call, then phase 2: every judge call. Two large local models may
    # not fit in GPU memory together; grouping calls by model avoids a reload per item.
    drafts: list[tuple[str, list[Provision], str, str, str]] = []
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
        answer = (written or {}).get("answer")
        if all(isinstance(v, str) and v.strip() for v in (question, answer)):
            drafts.append((qtype, sources, texts, question, answer))
    items: list[GoldenItem] = []
    for qtype, sources, texts, question, answer in drafts:
        lang = sources[0].lang
        verdict = _json_object(
            complete(judge, judge_tpl.format(question=question, answer=answer, provisions=texts))
        )
        checks = ("answerable", "natural", "self_contained", "answer_supported")
        if not verdict or not all(verdict.get(c) is True for c in checks):
            continue
        item_id = f"{id_prefix}-{start_id + len(items):04d}"
        items.append(
            GoldenItem(
                id=item_id,
                lang=lang,
                question=question.strip(),
                type=qtype,
                expected_provisions=[p.id for p in sources],
                reference_answer=answer.strip(),
                origin="generated",
                status="approved" if approve else "draft",
                split=split_for(item_id),
                notes=f"writer={writer}; judge={judge}" + (f"; {AUTO_NOTE}" if approve else ""),
            )
        )
    return items


def generate_unanswerable(
    provisions: list[Provision],
    n: int,
    complete: Complete,
    search: Search,
    writer: str,
    judge: str,
    seed: int,
    start_id: int = 1,
    approve: bool = True,
    exclude: set[tuple[str, str]] | None = None,
) -> list[GoldenItem]:
    """Up to `n` questions the corpus does not answer, half English and half Italian.

    The writer starts from an article or annex provision and asks something on its topic that
    the text does not settle. The judge sees only the question, the seed provision and the
    passages our own search returns for it, and keeps the item only if none of them answers it.
    Raises ValueError, before any model call, if the search index has nothing for a language:
    with an empty index every question would look unanswerable."""
    rng = random.Random(seed)
    writer_tpl = (PROMPTS / "unanswerable_writer.md").read_text(encoding="utf-8")
    judge_tpl = (PROMPTS / "unanswerable_judge.md").read_text(encoding="utf-8")
    langs = [lang for lang, count in (("en", n - n // 2), ("it", n // 2)) if count]
    for lang in langs:
        if not search(INDEX_PROBE[lang], lang):
            raise ValueError(f"the search index returns nothing for '{lang}': build it first")
    seeds: list[Provision] = []
    for lang, count in (("en", n - n // 2), ("it", n // 2)):
        pools = _candidates(provisions, lang, exclude or set())
        pools["recital"] = []
        seeds += _sample(pools, count, rng)
    drafts: list[tuple[Provision, str]] = []  # writer calls first, then judge calls (see above)
    for source in seeds:
        written = _json_object(
            complete(
                writer, writer_tpl.format(language=LANGUAGE[source.lang], provision=source.text)
            )
        )
        question = (written or {}).get("question")
        if isinstance(question, str) and question.strip():
            drafts.append((source, question.strip()))
    items: list[GoldenItem] = []
    for source, question in drafts:
        lang = source.lang
        # The seed provision always goes first: if the writer slipped and asked something the
        # seed answers, the judge must see it even when search misses it.
        passages = [source.text] + [t for t in search(question, lang) if t != source.text]
        shown = "\n\n".join(f"[{i + 1}] {t}" for i, t in enumerate(passages))
        verdict = _json_object(complete(judge, judge_tpl.format(question=question, passages=shown)))
        if not verdict or verdict.get("answered") is not False:
            continue
        if not all(verdict.get(c) is True for c in ("natural", "self_contained")):
            continue
        item_id = f"qa-{start_id + len(items):04d}"
        notes = f"writer={writer}; judge={judge}; from={source.id}"
        items.append(
            GoldenItem(
                id=item_id,
                lang=lang,
                question=question,
                type="unanswerable",
                expected_provisions=[],
                reference_answer=ABSTAIN[lang],
                origin="generated",
                status="approved" if approve else "draft",
                split=split_for(item_id),
                notes=notes + (f"; {AUTO_NOTE}" if approve else ""),
            )
        )
    return items


def next_number(ids: Iterable[str], prefix: str) -> int:
    """The number after the highest `<prefix>-NNNN` id; other prefixes (`tr-qa-...`) are not
    counted."""
    pattern = re.compile(rf"{re.escape(prefix)}-(\d+)")
    numbers = [int(m.group(1)) for i in ids if (m := pattern.fullmatch(i))]
    return max(numbers, default=0) + 1


def used_in_any_language(items: list[GoldenItem]) -> set[tuple[str, str]]:
    """Every provision an item expects or accepts, in both languages: candidates for a new
    version (golden v5) never reuse one, even in the other language."""
    ids = {pid for i in items for pid in i.expected_provisions + i.acceptable_provisions}
    return {(lang, pid) for pid in ids for lang in LANGUAGE}


def used_provisions(items: list[GoldenItem]) -> set[tuple[str, str]]:
    """(lang, provision id) pairs already used as expected provisions or unanswerable seeds."""
    used = {(i.lang, pid) for i in items for pid in i.expected_provisions}
    used |= {(i.lang, m.group(1).strip()) for i in items for m in SEED_NOTE.finditer(i.notes)}
    return used


NUM_CTX = 8192  # fits the longest prompt (a 12k-char article window); Ollama's GPU default
# (32k) wastes memory and 4k would truncate it


def litellm_complete(
    model: str,
    prompt: str,
    think: bool | None = False,
    max_tokens: int | None = None,
    timeout: float | None = None,
    temperature: float = 0.3,
) -> str:
    """Call a local model through LiteLLM (e.g. `ollama_chat/gemma4:26b`). No paid APIs.

    Thinking is off by default: with it, gemma4 spends ~1500 tokens reasoning, is ~4x slower
    and sometimes returns an empty answer. `think=None` leaves the model's default."""
    from navigator.answer.llm import load_litellm

    litellm = load_litellm()
    extra: dict = {} if think is None else {"think": think}
    if max_tokens is not None:  # a model stuck repeating itself stops here
        extra["max_tokens"] = max_tokens
    if timeout is not None:
        extra["timeout"] = timeout
    response = litellm.completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        num_ctx=NUM_CTX,
        **extra,
    )
    return response.choices[0].message.content or ""


def cached_complete(
    complete: Complete, path: Path, keep: Callable[[str], bool] | None = None
) -> Complete:
    """`complete` with its replies kept in `path` (JSONL), keyed by model and prompt, so an
    interrupted generation run resumes without repeating finished calls. Failed calls are
    not kept. The file is also a record of every reply the models gave. `keep`: replies it
    rejects (e.g. not JSON) are recorded but never reused, so a rerun asks again."""
    import hashlib

    def key(model: str, prompt: str) -> str:
        return hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()

    cache: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if keep is None or keep(row["reply"]):
                    cache[row["key"]] = row["reply"]

    def call(model: str, prompt: str) -> str:
        k = key(model, prompt)
        if k in cache:
            return cache[k]
        reply = complete(model, prompt)
        if keep is None or keep(reply):
            cache[k] = reply
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"key": k, "model": model, "reply": reply}) + "\n")
        return reply

    return call
