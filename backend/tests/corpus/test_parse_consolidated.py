import re
from pathlib import Path

import pytest

from navigator.corpus.parse_consolidated import parse_consolidated

FIXTURES = Path(__file__).parents[1] / "fixtures"
RAW = Path(__file__).parents[3] / "corpus" / "raw"
VERSION = "2026-07-27"


def parse(name: str, lang: str = "en"):
    nodes = parse_consolidated((FIXTURES / name).read_bytes(), "aia", lang, VERSION)
    return {n.id: n for n in nodes}


def test_article5_point_a():
    nodes = parse("cons_art5_en.xhtml")
    node = nodes["aia/art_5/par_1/pt_a"]
    assert node.lead_in == "The following AI practices shall be prohibited:"
    assert node.text.startswith("the placing on the market")
    assert node.sources == ["32024R1689"]
    assert nodes["aia/art_5"].title == "Prohibited AI practices"
    assert node.level == "point" and node.kind == "article" and node.binding


def test_inserted_point_ba_has_omnibus_source():
    assert "32026R1744" in parse("cons_art5_en.xhtml")["aia/art_5/par_1/pt_ba"].sources


def test_paragraph_text_contains_points():
    text = parse("cons_art5_en.xhtml")["aia/art_5/par_1"].text
    assert "(a) the placing on the market" in text
    assert "(ba) the placing on the market" in text


def test_same_ids_in_italian():
    en, it = parse("cons_art5_en.xhtml"), parse("cons_art5_it.xhtml", "it")
    assert set(en) == set(it)
    assert it["aia/art_5"].title == "Pratiche di IA vietate"
    assert it["aia/art_5/par_1/pt_a"].text.startswith("l'immissione") or it[
        "aia/art_5/par_1/pt_a"
    ].text.startswith("l’immissione")


def test_italian_latin_suffixes_map_to_english_ids():
    it = parse("cons_art5_it.xhtml", "it")
    assert "aia/art_5/par_1/pt_ba" in it and "aia/art_5/par_1a" in it
    assert it["aia/art_5/par_1/pt_ba"].label.startswith("b bis")


def test_article_without_paragraphs():
    node = parse("cons_art3_en.xhtml")["aia/art_3/pt_1"]
    assert node.parent_id == "aia/art_3"
    assert node.text.startswith("‘AI system’ means")
    assert node.lead_in == "For the purposes of this Regulation, the following definitions apply:"


def test_annex_iii_points():
    nodes = parse("cons_anx3_en.xhtml")
    node = nodes["aia/anx_III/pt_1/pt_a"]
    assert node.kind == "annex" and node.binding
    assert node.text.startswith("remote biometric identification systems")
    assert nodes["aia/anx_III"].title == "High-risk AI systems referred to in Article 6(2)"
    assert "aia/anx_III/pt_2" in nodes


def test_annex_sections_keep_ids_unique():
    nodes = parse("cons_anx8_en.xhtml")
    assert "aia/anx_VIII/sec_A" in nodes and "aia/anx_VIII/sec_C" in nodes
    assert "aia/anx_VIII/sec_A/pt_1" in nodes
    assert "aia/anx_VIII/sec_B/pt_1" in nodes


def test_no_marker_or_footnote_text():
    for name in ["cons_art5_en.xhtml", "cons_markers_en.xhtml", "cons_anx8_en.xhtml"]:
        for node in parse(name).values():
            for bad in ["▼", "►", "◄", "M1", "——"]:
                assert bad not in node.text, (node.id, bad)
            assert not re.search(r"\(\s*\)", node.text), node.id


def test_deleted_elements_dropped():
    nodes = parse("cons_markers_en.xhtml")
    assert "aia/art_10/par_4" in nodes and "aia/art_10/par_6" in nodes
    assert "aia/art_10/par_5" not in nodes
    assert "32026R1744" in nodes["aia/art_10/par_6"].sources


def test_replaced_then_base_markers():
    nodes = parse("cons_markers_en.xhtml")
    assert "32026R1744" in nodes["aia/art_113/pt_a"].sources
    assert nodes["aia/art_113/pt_b"].sources == ["32024R1689"]
    assert set(nodes["aia/art_113"].sources) == {"32024R1689", "32026R1744"}


def test_nbsp_and_whitespace_normalised():
    for node in parse("cons_art5_en.xhtml").values():
        assert "\xa0" not in node.text and "  " not in node.text


@pytest.mark.corpus
def test_full_consolidated_counts():
    en = {
        n.id: n
        for n in parse_consolidated(
            (RAW / "aia-consolidated.en.xhtml").read_bytes(), "aia", "en", VERSION
        )
    }
    it = {
        n.id: n
        for n in parse_consolidated(
            (RAW / "aia-consolidated.it.xhtml").read_bytes(), "aia", "it", VERSION
        )
    }
    assert set(en) == set(it)
    articles = {i for i, n in en.items() if n.level == "article" and n.kind == "article"}
    assert {"aia/art_1", "aia/art_4a", "aia/art_113"} <= articles
    annexes = {i for i, n in en.items() if n.parent_id is None and n.kind == "annex"}
    assert annexes == {
        f"aia/anx_{r}" for r in "I II III IV V VI VII VIII IX X XI XII XIII XIV".split()
    }
    assert all(n.text for n in en.values())


def test_own_text_excludes_children():
    node = parse("cons_markers_en.xhtml")["aia/art_113"]
    assert "It shall apply from 2 August 2026." in node.own_text
    assert "Chapters I and II shall apply" not in node.own_text
    assert parse("cons_art5_en.xhtml")["aia/art_5/par_1/pt_a"].own_text.startswith("the placing")
