"""Parent-article merging: several hits from one short article become the article.

When two or more of the shown hits are paragraphs of one article, the answer usually needs
the article as a whole (a rule and its exception, an obligation and its deadline). They are
replaced, at the best one's rank, by one hit holding the article's whole text, and the
freed places go to the next hits. Only articles of at most `PARENT_MAX_CHARS` characters
are merged, and the eval records the length of what is shown (`chars@5`), because a whole
article covers every paragraph of it for recall. Off by default.
"""

from typing import TYPE_CHECKING

from pydantic import BaseModel

from navigator.corpus.chunk import heading
from navigator.corpus.model import Provision

if TYPE_CHECKING:
    from navigator.retrieval.search import Hit

PARENT_MAX_CHARS = 4000


class ArticleText(BaseModel):
    heading: str
    text: str


def article_of(provision_id: str) -> str | None:
    """The article a provision below article level belongs to; None otherwise."""
    parts = provision_id.split("/")
    if len(parts) > 2 and parts[1].startswith("art_"):
        return "/".join(parts[:2])
    return None


def article_texts(provisions: list[Provision]) -> dict[tuple[str, str], ArticleText]:
    """(lang, article id) -> heading and whole text, for articles short enough to merge."""
    by_lang: dict[str, dict[str, Provision]] = {}  # ids repeat across languages
    for p in provisions:
        by_lang.setdefault(p.lang, {})[p.id] = p
    return {
        (p.lang, p.id): ArticleText(heading=heading(p, by_lang[p.lang]), text=p.text)
        for p in provisions
        if p.level == "article" and p.kind == "article" and len(p.text) <= PARENT_MAX_CHARS
    }


def articles_if_needed(settings) -> dict[tuple[str, str], ArticleText] | None:
    """Article texts for a `Retriever` when the setting `search_parent` is on, else None."""
    if not settings.search_parent:
        return None
    from navigator.corpus.build import load_provisions

    return article_texts(load_provisions(settings.corpus_dir))


def merge_parents(
    ranked: list["Hit"], texts: dict[tuple[str, str], ArticleText], lang: str, k: int
) -> list["Hit"]:
    """The top `k` of `ranked` with each article that has two or more hits there (and a
    text in `texts`) merged into one hit at its best rank; freed places are filled from the
    hits after `k`, skipping those inside a merged article. One pass; ranks from 1."""
    top = ranked[:k]
    counts: dict[str, int] = {}
    for h in top:
        if (art := article_of(h.provision_id)) is not None:
            counts[art] = counts.get(art, 0) + 1
    merged = {a for a, n in counts.items() if n >= 2 and (lang, a) in texts}
    if not merged:
        return top
    out: list[Hit] = []
    placed: set[str] = set()
    for h in ranked:
        if len(out) >= k:
            break
        art = article_of(h.provision_id)
        if art in merged:
            if art in placed:
                continue
            placed.add(art)
            text = texts[(lang, art)]
            h = h.model_copy(
                update={
                    "chunk_id": f"{art}#{lang}@article",
                    "provision_id": art,
                    "heading": text.heading,
                    "text": text.text,
                    "passage": f"{text.heading}\n{text.text}",
                }
            )
        out.append(h)
    return [h.model_copy(update={"rank": i}) for i, h in enumerate(out, start=1)]
