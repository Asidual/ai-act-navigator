"""Extract cross-references between provisions.

Examples: "Article 6(2)", "articolo 5, paragrafo 1, lettera a)".

Only references to the current act are kept. A reference qualified by another act
("of Regulation (EU) 2016/679", "del regolamento (UE) 2016/679", "TFEU") is dropped, except
references to Regulation (EU) 2024/1689 made from another act, which point to the AI Act.
"""

import re
import unicodedata

from navigator.corpus.model import Provision
from navigator.corpus.parse_consolidated import LATIN_SUFFIXES

_LATIN = "|".join(LATIN_SUFFIXES)
AI_ACT_CELEX_NUMBER = "2024/1689"

# ---------------------------------------------------------------- English
_N_EN = r"\d+[a-z]?"
_PAR_EN = r"\(\d+[a-z]?\)"
_ITEM_EN = rf"(?:{_N_EN}(?:\s?{_PAR_EN})*|(?:\s?{_PAR_EN})+)"
_PTS_EN = r"\([a-z0-9]+\)(?:\s*(?:,|and|or|to)\s*\([a-z0-9]+\))*"
_ORD = r"(?:first|second|third|fourth|fifth|sixth)"

_EN = [
    (
        "rev_par",
        re.compile(
            rf"\bparagraphs?\s+(?P<pars>{_N_EN}(?:\s*(?:,|and|or|to)\s*{_N_EN})*)"
            rf"\s+of\s+Article\s+(?P<art>{_N_EN})\b"
        ),
    ),
    (
        "rev_pt",
        re.compile(
            rf"\bpoints?\s+(?P<pts>{_PTS_EN})(?:\s+of\s+paragraph\s+(?P<par>{_N_EN}))?"
            rf"\s+of\s+Article\s+(?P<art>{_N_EN})(?:\s?\((?P<artpar>\d+[a-z]?)\))?"
        ),
    ),
    (
        "rev_anx",
        re.compile(
            r"\bpoints?\s+(?P<pt>\d+)(?:\s?\((?P<sub>[a-z])\))?\s+of\s+Annex\s+(?P<anx>[IVXLC]+)\b"
        ),
    ),
    (
        "rev_anx",
        re.compile(r"\bSection\s+(?P<sec>[A-Z0-9]+)\s+of\s+Annex\s+(?P<anx>[IVXLC]+)\b"),
    ),
    (
        "art",
        re.compile(
            rf"\bArticles?\s+(?P<body>{_ITEM_EN}(?:\s*(?:,|\band\b|\bor\b|\bto\b)\s*{_ITEM_EN})*)"
            rf"(?:,\s*{_ORD}\s+subparagraph)?(?:,?\s*points?\s+(?P<pts>{_PTS_EN}))?"
        ),
    ),
    (
        "anx",
        re.compile(
            r"\bAnnex(?:es)?\s+(?P<anx>[IVXLC]+)\b"
            r"(?:,\s*Section\s+(?P<sec>[A-Z0-9]+)\b)?"
            r"(?:,\s*points?\s+(?P<pt>\d+)(?:\s?\((?P<sub>[a-z])\))?)?",
            re.IGNORECASE,
        ),
    ),
    (
        "rel",
        re.compile(
            rf"\bparagraphs?\s+(?P<pars>{_N_EN}(?:\s*(?:,|and|or|to)\s*{_N_EN})*)"
            r"(?:\s+of\s+this\s+Article)?"
        ),
    ),
]
_SUBDIVISION_TAIL_EN = re.compile(
    rf"^(?:\s*,?\s*(?:points?\s+{_PTS_EN}|{_ORD}\s+subparagraph))*",
)
_EXTERNAL_EN = re.compile(
    r"^\s*,?\s*(?:(?:of|to|in)\s+(?:Regulation|Directive|Decision|Council|Commission|the\s+Treaty"
    r"|the\s+Charter|TFEU|TEU|that\s+Regulation|that\s+Directive|those\s+Regulations)|TFEU|TEU)"
)
_THIS_ACT_EN = re.compile(r"^\s*,?\s*of\s+this\s+Regulation")

# ---------------------------------------------------------------- Italian
_N_IT = rf"\d+(?:\s?(?:{_LATIN}))?"
_NL_IT = rf"{_N_IT}(?:\s*(?:,|e|o)\s*{_N_IT})*"
_PT_IT = rf"(?:\d+[a-z]?|[a-z]{{1,2}})(?:\s?(?:{_LATIN}))?\)"
_PTS_IT = rf"{_PT_IT}(?:\s*(?:,|e|o)\s*{_PT_IT})*"
_ORD_IT = r"(?:primo|secondo|terzo|quarto|quinto|sesto)"
_ART_WORD = r"(?:(?<=\s)|(?<=^)|(?<=['’]))articol[oi]"
_ARTITEM_IT = rf"(?:da\s+{_N_IT}\s+a\s+{_N_IT}|{_N_IT})"

_IT = [
    (
        "rev_par",
        re.compile(rf"\bparagraf[oi]\s+(?P<pars>{_NL_IT})\s+dell['’]articolo\s+(?P<art>{_N_IT})\b"),
    ),
    (
        "rev_anx",
        re.compile(
            r"\bpunt[oi]\s+(?P<pt>\d+)(?:,\s*lettera\s+(?P<sub>[a-z])\))?"
            r"\s+dell['’]allegato\s+(?P<anx>[IVXLC]+)\b"
        ),
    ),
    (
        "art",
        re.compile(
            rf"{_ART_WORD}\s+(?P<list>{_ARTITEM_IT}(?:\s*(?:,|e|o)\s*{_ARTITEM_IT})*)"
            rf"(?:,\s*paragraf[oi]\s+(?P<pars>{_NL_IT}))?"
            rf"(?:,\s*{_ORD_IT}\s+comma)?"
            rf"(?:,\s*(?:letter[ae]|punt[oi])\s+(?P<pts>{_PTS_IT}))?",
            re.IGNORECASE,
        ),
    ),
    (
        "anx",
        re.compile(
            r"(?:(?<=\s)|(?<=^)|(?<=['’]))allegat[oi]\s+(?P<anx>[IVXLC]+)\b"
            r"(?:,\s*sezione\s+(?P<sec>[A-Z0-9]+)\b)?"
            r"(?:,\s*punt[oi]\s+(?P<pt>\d+)(?:,\s*lettera\s+(?P<sub>[a-z])\))?)?",
            re.IGNORECASE,
        ),
    ),
    (
        "rel",
        re.compile(rf"\bparagraf[oi]\s+(?P<pars>{_NL_IT})(?:\s+del\s+presente\s+articolo)?"),
    ),
]
_SUBDIVISION_TAIL_IT = re.compile(
    rf"^(?:\s*,?\s*(?:(?:letter[ae]|punt[oi])\s+{_PTS_IT}|{_ORD_IT}\s+comma))*",
    re.IGNORECASE,
)
_EXTERNAL_IT = re.compile(
    r"^\s*,?\s*(?:(?:del|della|dello|dei|delle|alla|al)\s+(?:regolamento|regolamenti|direttiva"
    r"|decisione|trattato|TFUE|TUE|Carta|suddett[oa]|medesim[oa]|predett[oa])|TFUE|TUE)",
    re.IGNORECASE,
)
_THIS_ACT_IT = re.compile(r"^\s*,?\s*del\s+presente\s+regolamento", re.IGNORECASE)


def _num(token: str) -> str:
    """'4 bis' -> '4a', '6' -> '6', '4a' -> '4a'."""
    token = token.strip().lower()
    if m := re.match(rf"^(\d+)\s?({_LATIN})$", token):
        return m.group(1) + LATIN_SUFFIXES[m.group(2)]
    return re.sub(r"\s", "", token)


def _pt(token: str) -> str:
    return _num(token.strip().strip("()"))


def _split(group: str, sep: str) -> list[str]:
    return [t for t in re.split(sep, group) if t.strip()]


def _range(a: str, b: str) -> list[str]:
    if a.isdigit() and b.isdigit() and 0 < int(b) - int(a) < 50:
        return [str(i) for i in range(int(a), int(b) + 1)]
    return [a, b]


def _en_article_body(body: str) -> list[tuple[str, str | None]]:
    """'6(1) and (2)' -> [('6','1'), ('6','2')]; '8 to 10' -> [('8',None), ...]."""
    items: list[tuple[str, str | None]] = []
    pending_range = False
    for m in re.finditer(
        rf"(?P<n>{_N_EN})(?P<p>(?:\s?{_PAR_EN})*)|(?P<po>(?:\s?{_PAR_EN})+)|\bto\b", body
    ):
        if m.group(0) == "to":
            pending_range = True
            continue
        if m.group("n"):
            art = m.group("n")
            pars = re.findall(r"\((\d+[a-z]?)\)", m.group("p") or "")
            if pending_range and items and items[-1][1] is None and not pars:
                start = items.pop()[0]
                items.extend((n, None) for n in _range(start, art))
            else:
                items.extend((art, p) for p in (pars[:1] or [None]))
        elif items:
            pars = re.findall(r"\((\d+[a-z]?)\)", m.group("po"))
            items.extend((items[-1][0], p) for p in pars[:1])
        pending_range = False
    return items


def _ids(act: str, art: str, pars: list[str | None], pts: list[str]) -> list[str]:
    out = []
    for par in pars:
        base = f"{act}/art_{art}" + (f"/par_{par}" if par else "")
        out.extend([f"{base}/pt_{p}" for p in pts] or [base])
    return out


def _annex_id(act: str, m: re.Match) -> str:
    rid = f"{act}/anx_{m.group('anx').upper()}"
    if m.groupdict().get("sec"):
        rid += f"/sec_{m.group('sec')}"
    if m.groupdict().get("pt"):
        rid += f"/pt_{m.group('pt')}"
        if m.groupdict().get("sub"):
            rid += f"/pt_{m.group('sub')}"
    return rid


def _refs_en(kind: str, m: re.Match, act: str, article: str | None) -> list[str]:
    if kind == "rev_par":
        return _ids(act, m["art"], [_num(p) for p in _split(m["pars"], r",|and|or|to")], [])
    if kind == "rev_pt":
        par = m["par"] or m["artpar"]
        return _ids(act, m["art"], [par], [_pt(p) for p in _split(m["pts"], r",|and|or|to")])
    if kind in ("rev_anx", "anx"):
        return [_annex_id(act, m)]
    if kind == "art":
        items = _en_article_body(m["body"])
        pts = [_pt(p) for p in _split(m["pts"], r",|and|or|to")] if m["pts"] else []
        if pts and len(items) == 1:
            return _ids(act, items[0][0], [items[0][1]], pts)
        return [rid for art, par in items for rid in _ids(act, art, [par], [])]
    if kind == "rel" and article:
        pars = _split(m["pars"], r",|and|or|to")
        return [f"{article}/par_{_num(p)}" for p in pars]
    return []


def _refs_it(kind: str, m: re.Match, act: str, article: str | None) -> list[str]:
    if kind == "rev_par":
        return _ids(act, _num(m["art"]), [_num(p) for p in _split(m["pars"], r",|\be\b|\bo\b")], [])
    if kind in ("rev_anx", "anx"):
        return [_annex_id(act, m)]
    if kind == "art":
        arts: list[str] = []
        for item in re.finditer(rf"da\s+({_N_IT})\s+a\s+({_N_IT})|({_N_IT})", m["list"]):
            if item.group(3):
                arts.append(_num(item.group(3)))
            else:
                arts.extend(_range(_num(item.group(1)), _num(item.group(2))))
        pars: list[str | None] = (
            [_num(p) for p in _split(m["pars"], r",|\be\b|\bo\b")] if m["pars"] else [None]
        )
        pts = [_pt(p) for p in _split(m["pts"], r",|\be\b|\bo\b")] if m["pts"] else []
        if len(arts) == 1:
            return _ids(act, arts[0], pars, pts if len(pars) == 1 else [])
        return [f"{act}/art_{a}" for a in arts]
    if kind == "rel" and article:
        return [f"{article}/par_{_num(p)}" for p in _split(m["pars"], r",|\be\b|\bo\b")]
    return []


def extract_cross_refs(text: str, lang: str, act: str, current_id: str) -> list[str]:
    """Provision ids referred to in `text`, in order of appearance, deduplicated.

    No check against the corpus here; `resolve_cross_refs` does that.
    """
    text = unicodedata.normalize("NFC", text).replace("\xa0", " ")
    segments = current_id.split("/")
    article = (
        "/".join(segments[:2]) if len(segments) > 1 and segments[1].startswith("art_") else None
    )
    patterns, tail, external, this_act, refs_of = (
        (_EN, _SUBDIVISION_TAIL_EN, _EXTERNAL_EN, _THIS_ACT_EN, _refs_en)
        if lang == "en"
        else (_IT, _SUBDIVISION_TAIL_IT, _EXTERNAL_IT, _THIS_ACT_IT, _refs_it)
    )
    found: list[tuple[int, list[str]]] = []
    taken: list[tuple[int, int]] = []
    for kind, pattern in patterns:
        for m in pattern.finditer(text):
            if any(m.start() < end and start < m.end() for start, end in taken):
                continue
            taken.append((m.start(), m.end()))
            after = text[m.end() : m.end() + 120]
            after = after[tail.match(after).end() :]  # "…, lettera c), del regolamento …"
            target_act = act
            if external.match(after) and not this_act.match(after):
                if AI_ACT_CELEX_NUMBER not in after[:60]:
                    continue
                target_act = "aia"
            if kind == "rel" and target_act != act:
                continue
            found.append((m.start(), refs_of(kind, m, target_act, article)))
    out: list[str] = []
    for _, refs in sorted(found, key=lambda x: x[0]):
        out.extend(r for r in refs if r not in out)
    return out


def resolve_cross_refs(provisions: list[Provision]) -> list[Provision]:
    """Fill `cross_refs` with ids that exist in the same language.

    A reference to a provision that does not exist (for example a paragraph deleted by an
    amendment) falls back to its nearest existing ancestor; references to the provision itself
    or to one of its ancestors are dropped.
    """
    known: dict[str, set[str]] = {}
    for p in provisions:
        known.setdefault(p.lang, set()).add(p.id)
    out = []
    for p in provisions:
        ids = known[p.lang]
        own_line = {p.id} | {"/".join(p.id.split("/")[:i]) for i in range(2, p.id.count("/") + 1)}
        refs: list[str] = []
        for ref in extract_cross_refs(p.text, p.lang, p.act, p.id):
            while ref not in ids and ref.count("/") > 1:
                ref = ref.rsplit("/", 1)[0]
            if ref in ids and ref not in own_line and ref not in refs:
                refs.append(ref)
        out.append(p.model_copy(update={"cross_refs": refs}))
    return out
