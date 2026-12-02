"""Records produced by the corpus parsers."""

from typing import Literal

from pydantic import BaseModel

Lang = Literal["en", "it"]


class Provision(BaseModel):
    id: str  # e.g. "aia/art_5/par_1/pt_a"
    parent_id: str | None
    act: str  # "aia", "aiomni"
    kind: Literal["article", "annex", "recital"]
    level: Literal["article", "annex", "section", "paragraph", "point", "recital"]
    lang: Lang
    version: str  # consolidation date, or OJ date for recitals
    binding: bool
    title: str | None = None  # article/annex heading, section heading
    label: str | None = None  # label as printed: "1.", "(a)", "a)"
    lead_in: str | None = None  # parent's text before its points, for point-level nodes
    text: str  # normalised text; points included for paragraph-level and higher nodes
    own_text: str | None = None  # text of this node without its child paragraphs/points
    sources: list[str]  # authentic CELEX ids the wording comes from
    cross_refs: list[str] = []
