import pytest

from navigator.corpus.crossrefs import extract_cross_refs, resolve_cross_refs
from navigator.corpus.model import Provision

CASES = [
    ("referred to in Article 6(2)", "en", "aia/art_1", ["aia/art_6/par_2"]),
    ("Article 5(1), point (a)", "en", "aia/art_1", ["aia/art_5/par_1/pt_a"]),
    ("Articles 8 to 10", "en", "aia/art_1", ["aia/art_8", "aia/art_9", "aia/art_10"]),
    ("listed in Annex III", "en", "aia/art_1", ["aia/anx_III"]),
    ("paragraph 3 of this Article", "en", "aia/art_26/par_1", ["aia/art_26/par_3"]),
    ("Article 9 of Regulation (EU) 2016/679", "en", "aia/art_1", []),
    ("di cui all'articolo 6, paragrafo 2", "it", "aia/art_1", ["aia/art_6/par_2"]),
    ("articolo 5, paragrafo 1, lettera a)", "it", "aia/art_1", ["aia/art_5/par_1/pt_a"]),
    ("gli articoli da 8 a 10", "it", "aia/art_1", ["aia/art_8", "aia/art_9", "aia/art_10"]),
    ("allegato III", "it", "aia/art_1", ["aia/anx_III"]),
    # Review Focus 1: non-breaking spaces as printed in the Official Journal
    ("Article 6(2)", "en", "aia/art_1", ["aia/art_6/par_2"]),
    ("ANNEX III", "en", "aia/art_1", ["aia/anx_III"]),
    # further forms found in the corpus
    (
        "Article 10(2), points (f) and (g)",
        "en",
        "aia/art_4a",
        ["aia/art_10/par_2/pt_f", "aia/art_10/par_2/pt_g"],
    ),
    ("Article 6(1) and (2)", "en", "aia/art_1", ["aia/art_6/par_1", "aia/art_6/par_2"]),
    ("point (12) of Article 3", "en", "aia/art_1", ["aia/art_3/pt_12"]),
    ("Annex III, point 1(a)", "en", "aia/art_1", ["aia/anx_III/pt_1/pt_a"]),
    ("Article 4a", "en", "aia/art_1", ["aia/art_4a"]),
    ("articolo 4 bis", "it", "aia/art_1", ["aia/art_4a"]),
    ("Article 114 TFEU", "en", "aia/art_1", []),
    ("articolo 22 del regolamento (UE) 2016/679", "it", "aia/art_1", []),
    ("Article 6 of this Regulation", "en", "aia/art_1", ["aia/art_6"]),
    ("Article 6(2) of Regulation (EU) 2024/1689", "en", "aiomni/rct_3", ["aia/art_6/par_2"]),
    ("paragrafo 3 del presente articolo", "it", "aia/art_26/par_1", ["aia/art_26/par_3"]),
    ("listed in Section B of Annex I", "en", "aia/art_2", ["aia/anx_I/sec_B"]),
    ("elencata nell'allegato I, sezione B", "it", "aia/art_2", ["aia/anx_I/sec_B"]),
    (
        "agli articoli da 9 a 11 e da 17 a 18",
        "it",
        "aia/art_2",
        ["aia/art_9", "aia/art_10", "aia/art_11", "aia/art_17", "aia/art_18"],
    ),
    (
        "all'articolo 2, punto 1), lettera c), del regolamento (UE) n. 1025/2012",
        "it",
        "aia/art_3",
        [],
    ),
]


@pytest.mark.parametrize(("text", "lang", "current", "expected"), CASES)
def test_extract_cross_refs(text, lang, current, expected):
    act = current.split("/")[0]
    assert extract_cross_refs(text, lang, act, current) == expected


def _prov(pid: str, text: str, lang: str = "en") -> Provision:
    parent = pid.rsplit("/", 1)[0] if pid.count("/") > 1 else None
    return Provision(
        id=pid, parent_id=parent, act="aia", kind="article", level="paragraph", lang=lang,
        version="v", binding=True, text=text, sources=["32024R1689"],
    )  # fmt: skip


def test_resolve_drops_unknown_and_self():
    provisions = [
        _prov("aia/art_6", "x"),
        _prov("aia/art_6/par_1", "See Article 6(1), Article 999 and Article 10(5)."),
        _prov("aia/art_10", "y"),
        _prov("aia/art_10/par_4", "z"),
    ]
    resolved = {p.id: p for p in resolve_cross_refs(provisions)}
    # self reference dropped, unknown article dropped, deleted paragraph -> its article
    assert resolved["aia/art_6/par_1"].cross_refs == ["aia/art_10"]


def test_resolve_is_per_language():
    provisions = [_prov("aia/art_6", "Article 7", "en"), _prov("aia/art_7", "x", "it")]
    assert resolve_cross_refs(provisions)[0].cross_refs == []
