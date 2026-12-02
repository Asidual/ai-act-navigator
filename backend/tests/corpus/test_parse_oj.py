from pathlib import Path

import pytest

from navigator.corpus.parse_oj import parse_oj_recitals

FIXTURES = Path(__file__).parents[1] / "fixtures"
RAW = Path(__file__).parents[3] / "corpus" / "raw"


def test_recital_ids_and_binding():
    nodes = parse_oj_recitals(
        (FIXTURES / "oj_recitals_en.xhtml").read_bytes(), "aia", "en", "2024-07-12", "32024R1689"
    )
    assert [n.id for n in nodes] == ["aia/rct_1", "aia/rct_2", "aia/rct_3"]
    first = nodes[0]
    assert first.binding is False and first.kind == "recital" and first.level == "recital"
    assert first.sources == ["32024R1689"]
    assert first.text.startswith("The purpose of this Regulation")
    assert first.label == "(1)"


def test_recital_footnote_call_removed():
    (node,) = parse_oj_recitals(
        (FIXTURES / "oj_recital_footnote_it.xhtml").read_bytes(),
        "aiomni",
        "it",
        "2026-07-24",
        "32026R1744",
    )
    assert "Consiglio stabilisce regole armonizzate" in node.text
    assert "(5)" not in node.text


@pytest.mark.corpus
def test_recital_counts():
    def ids(key, act, lang, celex):
        raw = (RAW / f"{key}.{lang}.xhtml").read_bytes()
        return {n.id for n in parse_oj_recitals(raw, act, lang, "x", celex)}

    assert len(ids("aia-oj", "aia", "en", "32024R1689")) == 180
    assert ids("aia-oj", "aia", "en", "32024R1689") == ids("aia-oj", "aia", "it", "32024R1689")
    omni_en = ids("aiomni-oj", "aiomni", "en", "32026R1744")
    assert omni_en and omni_en == ids("aiomni-oj", "aiomni", "it", "32026R1744")
