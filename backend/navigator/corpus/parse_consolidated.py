"""Parse an EUR-Lex consolidated text (XHTML) into article, annex, paragraph and point nodes.

Each fragment of a consolidated text is preceded, when its origin changes, by a marker
(`p.modref`, e.g. "▼M1") whose link title names the authentic act ("32026R1744: INSERTED").
The parser keeps that act as the current source and records it on every node it touches, so
a citation can point to the act the wording comes from. Deleted fragments appear only as a
marker followed by a rule, so nothing is emitted for them.
"""

import re
from dataclasses import dataclass, field

from lxml import html
from lxml.html import HtmlElement

from navigator.corpus.model import Lang, Provision
from navigator.corpus.text import classes, gather, is_marker, normalise

QUOTES = "‘’“”«»\"'"
_SECTION = re.compile(r"^(?:Section|Sezione)\s+([A-Z0-9]+)\b")
_NUMBERED = re.compile(r"^(\d+)\.\s")
_ARTICLE_ID = re.compile(r"^art_\w+$")
_ANNEX_ID = re.compile(r"^anx_[IVXLC]+$")
_CELEX = re.compile(r"^\s*(\d{5}[A-Z]\d{4})")
LATIN_SUFFIXES = {
    "bis": "a", "ter": "b", "quater": "c", "quinquies": "d", "sexies": "e",
    "septies": "f", "octies": "g", "novies": "h", "decies": "i",
}  # fmt: skip
_LATIN = re.compile(r"^(\w+?)\s*(" + "|".join(LATIN_SUFFIXES) + r")$", re.IGNORECASE)


@dataclass
class _Node:
    id: str
    parent: "_Node | None"
    kind: str
    level: str
    label: str | None = None
    title: str | None = None
    items: list["str | _Node"] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)

    def touch(self, celex: str) -> None:
        if celex not in self.sources:
            self.sources.append(celex)


@dataclass
class _State:
    marker: str
    nodes: list[_Node] = field(default_factory=list)
    ids: dict[str, int] = field(default_factory=dict)

    def new(self, node_id: str, parent: _Node, level: str, label: str | None = None) -> _Node:
        count = self.ids.get(node_id, 0) + 1
        self.ids[node_id] = count
        if count > 1:  # identical labels under one parent: keep ids unique and stable
            node_id = f"{node_id}_{count}"
        node = _Node(node_id, parent, parent.kind, level, label)
        node.touch(self.marker)
        parent.items.append(node)
        self.nodes.append(node)
        return node


def _point_label(raw: str) -> str | None:
    """Normalise a printed label to the id segment shared by all languages.

    '(a)' -> 'a', 'a)' -> 'a', '1.' -> '1', '(14b)' -> '14b'; Italian Latin suffixes map to
    the English letter suffixes ('b bis)' -> 'ba', '1 ter.' -> '1b'). None for bullets and
    quoted text.
    """
    raw = raw.strip()
    if not raw or raw[0] in QUOTES:
        return None
    label = re.sub(r"[()\.]", "", raw).strip()
    if m := _LATIN.match(label):
        label = m.group(1) + LATIN_SUFFIXES[m.group(2).lower()]
    label = re.sub(r"\s", "", label)
    return label if label.isalnum() else None


def _add_text(node: _Node, text: str, state: _State) -> None:
    text = normalise(text)
    if text:
        node.items.append(text)
        node.touch(state.marker)


def _set_marker(el: HtmlElement, state: _State) -> None:
    for a in el.iter("a"):
        if m := _CELEX.match(a.get("title") or ""):
            state.marker = m.group(1)
            return


def _walk(container: HtmlElement, target: _Node, state: _State) -> None:
    """Attach the content of `container` to `target`, creating paragraph and point nodes."""
    _add_text(target, container.text or "", state)
    current = target  # at article level, subparagraphs follow their numbered paragraph
    for child in container:
        if not isinstance(child.tag, str):
            continue
        cls = classes(child)
        if is_marker(child):
            _set_marker(child, state)
        elif cls & {"title-article-norm", "title-annex-1"} or child.tag in ("br", "hr"):
            pass
        elif "eli-title" in cls or "title-annex-2" in cls:
            target.title = normalise(gather(child))
        elif "title-gr-seq-level-1" in cls and target.kind == "annex":
            current = _annex_heading(child, current, state)
        elif child.tag == "div" and child.find("span[@class='no-parag']") is not None:
            current = _paragraph(child, target, current, state)
        elif child.tag == "div" and "grid-container" in cls:
            _point(child, current, state)
        elif child.tag == "div":
            _walk(child, current, state)
        else:
            _add_text(current, gather(child), state)
        _add_text(current, child.tail or "", state)


def _annex_root(node: _Node) -> _Node:
    while node.parent is not None:
        node = node.parent
    return node


def _section_of(node: _Node) -> _Node:
    while node.parent is not None and node.level != "section":
        node = node.parent
    return node


def _annex_heading(el: HtmlElement, current: _Node, state: _State) -> _Node:
    heading = normalise(gather(el))
    if m := _SECTION.match(heading):
        node = state.new(
            f"{_annex_root(current).id}/sec_{m.group(1)}", _annex_root(current), "section"
        )
        node.title = heading
        return node
    if m := _NUMBERED.match(heading):
        parent = _section_of(current)
        node = state.new(f"{parent.id}/pt_{m.group(1)}", parent, "point", f"{m.group(1)}.")
        node.title = heading
        return node
    _add_text(current, heading, state)
    return current


def _paragraph(el: HtmlElement, target: _Node, current: _Node, state: _State) -> _Node:
    span = el.find("span[@class='no-parag']")
    raw = normalise(span.text or "")
    label = _point_label(raw)
    if target.level != "article" or label is None:  # quoted amending text stays plain text
        _add_text(current, gather(el), state)
        return current
    node = state.new(f"{target.id}/par_{label}", target, "paragraph", raw)
    tail = span.tail
    el.remove(span)
    _add_text(node, tail or "", state)
    _walk(el, node, state)
    return node


def _point(el: HtmlElement, parent: _Node, state: _State) -> None:
    col1 = next((d for d in el if "grid-list-column-1" in classes(d)), None)
    raw = normalise(gather(col1)) if col1 is not None else ""
    label = _point_label(raw)
    if label is None:  # dash bullets and quoted text: keep as text of the parent
        _add_text(parent, gather(el), state)
        return
    node = state.new(f"{parent.id}/pt_{label}", parent, "point", raw)
    for col in el:
        if isinstance(col.tag, str) and "grid-list-column-2" in classes(col):
            _walk(col, node, state)


def _full_text(node: _Node) -> str:
    parts = []
    for item in node.items:
        if isinstance(item, str):
            parts.append(item)
            continue
        body = _full_text(item)
        if item.label and not item.title:
            body = f"{item.label} {body}"
        parts.append(body)
    return "\n".join(p for p in parts if p)


def _own_lead_in(node: _Node) -> str | None:
    lead = []
    for item in node.items:
        if not isinstance(item, str):
            break
        lead.append(item)
    return " ".join(lead) or None


def _all_sources(node: _Node) -> list[str]:
    out = list(node.sources)
    for item in node.items:
        if isinstance(item, _Node):
            out.extend(s for s in _all_sources(item) if s not in out)
    return out


def parse_consolidated(
    xhtml: bytes, act: str, lang: Lang, version: str, base_celex: str = "32024R1689"
) -> list[Provision]:
    """Return one Provision per article, annex, section, paragraph and point.

    Markers are read in document order, including those between articles, so the source
    in effect when an article starts is the last marker seen before it.
    """
    state = _State(marker=base_celex)

    def scan(el: HtmlElement) -> None:
        for child in el:
            if not isinstance(child.tag, str):
                continue
            child_id = child.get("id") or ""
            if child.tag == "div" and (_ARTICLE_ID.match(child_id) or _ANNEX_ID.match(child_id)):
                kind = "article" if child_id.startswith("art_") else "annex"
                root = _Node(f"{act}/{child_id}", None, kind, kind)
                root.touch(state.marker)
                state.nodes.append(root)
                _walk(child, root, state)
            elif is_marker(child):
                _set_marker(child, state)
            else:
                scan(child)

    scan(html.document_fromstring(xhtml))
    out: list[Provision] = []
    for node in state.nodes:
        text = _full_text(node)
        if not text:
            continue
        out.append(
            Provision(
                id=node.id,
                parent_id=node.parent.id if node.parent else None,
                act=act,
                kind=node.kind,
                level=node.level,
                lang=lang,
                version=version,
                binding=True,
                title=node.title,
                label=node.label,
                lead_in=_own_lead_in(node.parent) if node.level == "point" else None,
                text=text,
                own_text="\n".join(i for i in node.items if isinstance(i, str)) or None,
                sources=_all_sources(node),
            )
        )
    return out
