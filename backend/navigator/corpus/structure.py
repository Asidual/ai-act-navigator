"""Chapter and section of each article, read from the consolidated XHTML.

The Publications Office text nests each `div id="art_9"` inside `div id="cpt_III"` and,
where the chapter has sections, `div id="cpt_III.sct_2"`. The golden generator pairs
articles of the same section (or chapter) that do not refer to each other.
"""

import re

from lxml import html

_ARTICLE = re.compile(r"^art_\w+$")


def article_groups(raw: bytes, act: str = "aia") -> dict[str, str]:
    """`{"aia/art_9": "cpt_III.sct_2", ...}`: the innermost chapter or section around each
    article; articles outside any chapter are left out."""
    groups: dict[str, str] = {}
    for div in html.fromstring(raw).iter("div"):
        article = div.get("id") or ""
        if not _ARTICLE.match(article):
            continue
        for ancestor in div.iterancestors("div"):
            if (ancestor.get("id") or "").startswith("cpt_"):
                groups[f"{act}/{article}"] = ancestor.get("id")
                break
    return groups
