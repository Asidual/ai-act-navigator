"""Parse recitals from an Official Journal act (XHTML, act-by-act format since 2023).

Consolidated texts omit recitals, so they come from the OJ texts of the base act and of each
amending act. Recitals are not binding; answers must say when they rely on one.
"""

import re

from lxml import html

from navigator.corpus.model import Lang, Provision
from navigator.corpus.text import gather, normalise

_RECITAL_ID = re.compile(r"^rct_(\d+)$")


def parse_oj_recitals(
    xhtml: bytes, act: str, lang: Lang, version: str, celex: str
) -> list[Provision]:
    """Return one non-binding Provision per recital (`div#rct_N`), label removed from the text."""
    doc = html.document_fromstring(xhtml)
    out: list[Provision] = []
    for div in doc.iter("div"):
        m = _RECITAL_ID.match(div.get("id") or "")
        if not m:
            continue
        cells = div.findall(".//td")
        label = normalise(gather(cells[0])) if len(cells) > 1 else f"({m.group(1)})"
        body = cells[1:] if len(cells) > 1 else [div]
        text = normalise(" ".join(gather(c) for c in body))
        out.append(
            Provision(
                id=f"{act}/rct_{m.group(1)}",
                parent_id=None,
                act=act,
                kind="recital",
                level="recital",
                lang=lang,
                version=version,
                binding=False,
                label=label,
                text=text,
                sources=[celex],
            )
        )
    return out
