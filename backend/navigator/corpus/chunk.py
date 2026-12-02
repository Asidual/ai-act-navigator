"""Turn provisions into retrieval chunks that follow the legal structure.

Unit of retrieval: the paragraph. A paragraph (or an article without paragraphs, an annex, a
section, a top-level annex point) is one chunk when it fits in `max_tokens`; otherwise each of
its points becomes a chunk, carrying the paragraph's lead-in in its embedded text, and any
text of its own becomes an "intro" chunk. Recitals are one chunk each. A leaf that is still
too long is split into consecutive parts on block boundaries (ids `...#en~2`, `...#en~3`):
embedding models truncate long inputs, which would hide the end of the text from search.
"""

import re
from typing import Literal

from pydantic import BaseModel

from navigator.corpus.model import Lang, Provision
from navigator.corpus.parse_consolidated import LATIN_SUFFIXES

ACT_NAMES = {
    "aia": {"en": "AI Act", "it": "AI Act"},
    "aiomni": {"en": "Digital Omnibus on AI", "it": "Omnibus digitale sull'IA"},
}
_WORDS = {
    "en": {"article": "Article", "annex": "Annex", "recital": "Recital",
           "paragraph": "paragraph", "point": "point", "letter": "point"},
    "it": {"article": "Articolo", "annex": "Allegato", "recital": "Considerando",
           "paragraph": "paragrafo", "point": "punto", "letter": "lettera"},
}  # fmt: skip
_LETTER_TO_LATIN = {v: k for k, v in LATIN_SUFFIXES.items()}


class Chunk(BaseModel):
    id: str  # f"{provision_id}#{lang}", parts of a long leaf add "~2", "~3", ...
    provision_id: str
    lang: Lang
    version: str
    kind: Literal["article", "annex", "recital"]
    binding: bool
    sources: list[str]
    heading: str
    text: str
    embed_text: str
    cross_refs: list[str]


def tokens(text: str) -> int:
    return len(text) // 4


def _number(segment: str, lang: str) -> str:
    """'art_4a' -> '4a' (en) / '4 bis' (it); 'anx_III' -> 'III'; 'rct_42' -> '42'."""
    value = segment.split("_", 1)[1]
    m = re.fullmatch(r"(\d+)([a-i])", value)
    if lang == "it" and m and segment.startswith(("art_", "par_")):
        return f"{m.group(1)} {_LETTER_TO_LATIN[m.group(2)]}"
    return value


def _label_part(p: Provision) -> str:
    w = _WORDS[p.lang]
    if p.title and p.level in ("section", "point"):
        return p.title[:80]
    label = (p.label or _number(p.id.rsplit("/", 1)[1], p.lang)).strip()
    if p.level == "paragraph":
        return f"{w['paragraph']} {label.rstrip('.')}"
    if p.lang == "it":
        word = w["letter"] if re.match(r"^[a-z]", label) else w["point"]
        return f"{word} {label.rstrip('.')}"
    return f"{w['point']} {label.rstrip('.')}"


def heading(p: Provision, by_id: dict[str, Provision]) -> str:
    chain = [p]
    while chain[-1].parent_id and chain[-1].parent_id in by_id:
        chain.append(by_id[chain[-1].parent_id])
    root = chain[-1]
    w = _WORDS[p.lang]
    parts = [ACT_NAMES.get(p.act, {}).get(p.lang, p.act)]
    root_segment = root.id.split("/")[1]
    parts.append(f"{w[root.kind]} {_number(root_segment, p.lang)}")
    if root.title:
        parts.append(root.title)
    parts.extend(_label_part(node) for node in reversed(chain[:-1]))
    return " › ".join(parts)


def _split_long(text: str, max_tokens: int) -> list[str]:
    blocks: list[str] = []
    for block in text.split("\n"):
        if tokens(block) <= max_tokens:
            blocks.append(block)
            continue
        sentences = re.split(r"(?<=[.;:])\s+", block)
        for sentence in sentences:
            words = sentence.split(" ")
            while tokens(" ".join(words)) > max_tokens:
                cut = max(1, len(words) // 2)
                while tokens(" ".join(words[:cut])) > max_tokens and cut > 1:
                    cut //= 2
                blocks.append(" ".join(words[:cut]))
                words = words[cut:]
            blocks.append(" ".join(words))
    parts: list[str] = []
    for block in blocks:
        if parts and tokens(parts[-1] + "\n" + block) <= max_tokens:
            parts[-1] += "\n" + block
        else:
            parts.append(block)
    return [p for p in parts if p.strip()]


def with_contexts(chunks: list[Chunk], contexts: dict[str, str]) -> list[Chunk]:
    """Prepend a chunk's context line (contextual retrieval) to its embedded text only;
    `text` and `heading` stay as they are. Chunks without a context are returned unchanged."""
    return [
        c.model_copy(update={"embed_text": f"{contexts[c.id]}\n{c.embed_text}"})
        if contexts.get(c.id)
        else c
        for c in chunks
    ]


def build_chunks(
    provisions: list[Provision], max_tokens: int = 350, contexts: dict[str, str] | None = None
) -> list[Chunk]:
    """Chunks for all provisions (any languages), sorted by chunk id; `contexts` (chunk id ->
    context line) are prepended to the embedded text."""
    by_key = {(p.lang, p.id): p for p in provisions}
    children: dict[tuple[str, str], list[Provision]] = {}
    for p in sorted(provisions, key=lambda x: (x.lang, x.id)):
        if p.parent_id:
            children.setdefault((p.lang, p.parent_id), []).append(p)
    order = {(p.lang, p.id): i for i, p in enumerate(provisions)}  # document order
    for kids in children.values():
        kids.sort(key=lambda k: order[(k.lang, k.id)])
    out: list[Chunk] = []
    # Split decisions use the longest language version of a provision, so every language
    # gets the same chunk structure (and the same provision ids).
    size: dict[str, int] = {}
    for p in provisions:
        size[p.id] = max(size.get(p.id, 0), tokens(p.text))

    lang_index: dict[str, dict[str, Provision]] = {}
    for (lang, pid), p in by_key.items():
        lang_index.setdefault(lang, {})[pid] = p

    def make(p: Provision, text: str) -> None:
        head = heading(p, lang_index[p.lang])
        lead = f"{p.lead_in}\n" if p.level == "point" and p.lead_in else ""
        for n, part in enumerate(_split_long(text, max_tokens), start=1):
            out.append(
                Chunk(
                    id=f"{p.id}#{p.lang}" + (f"~{n}" if n > 1 else ""),
                    provision_id=p.id,
                    lang=p.lang,
                    version=p.version,
                    kind=p.kind,
                    binding=p.binding,
                    sources=p.sources,
                    heading=head,
                    text=part,
                    embed_text=f"{head}\n{lead}{part}",
                    cross_refs=p.cross_refs,
                )
            )

    def emit(p: Provision) -> None:
        kids = children.get((p.lang, p.id), [])
        if not kids:
            make(p, p.text)
            return
        has_paragraphs = any(k.level == "paragraph" for k in kids)
        if not has_paragraphs and size[p.id] <= max_tokens:
            make(p, p.text)
            return
        own = (p.own_text or "").strip()
        lead = " ".join((kids[0].lead_in or "").split()) if kids[0].level == "point" else ""
        is_container = p.level in ("article", "annex", "section")
        if own and (is_container or " ".join(own.split()) != lead):
            make(p, own)
        for k in kids:
            emit(k)

    for p in sorted(provisions, key=lambda x: (x.lang, order[(x.lang, x.id)])):
        if p.parent_id is None or (p.lang, p.parent_id) not in by_key:
            emit(p)
    return with_contexts(sorted(out, key=lambda c: c.id), contexts or {})
