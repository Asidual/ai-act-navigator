"""Text extraction and normalisation shared by the parsers."""

import re
import unicodedata

from lxml.html import HtmlElement

_EMPTY_PARENS = re.compile(r"\s*\(\s*\)")
_SPACES = re.compile(r"[ \t\r\n\f\v]+")
_BLOCK_TAGS = {"p", "div", "br", "td", "tr", "li"}


def classes(el: HtmlElement) -> set[str]:
    return set((el.get("class") or "").split())


def is_footnote_call(el: HtmlElement) -> bool:
    """Footnote calls: '#E0001' in consolidated texts, '#ntr5-...' in OJ texts."""
    return el.tag == "a" and (el.get("href") or "").startswith(("#E", "#ntr"))


def is_marker(el: HtmlElement) -> bool:
    return bool(classes(el) & {"modref", "arrow"})


def gather(el: HtmlElement) -> str:
    """All text under `el`, without footnote calls and amendment markers."""
    parts: list[str] = [el.text or ""]
    for child in el:
        if not isinstance(child.tag, str) or is_footnote_call(child) or is_marker(child):
            parts.append(child.tail or "")
            continue
        parts.append(" " if child.tag in _BLOCK_TAGS else "")
        parts.append(gather(child))
        parts.append(child.tail or "")
    return "".join(parts)


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\xa0", " ")
    text = _EMPTY_PARENS.sub("", text)
    return _SPACES.sub(" ", text).strip()
