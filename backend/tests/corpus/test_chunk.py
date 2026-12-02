from pathlib import Path

import pytest

from navigator.corpus.build import build_corpus
from navigator.corpus.chunk import build_chunks
from navigator.corpus.model import Provision
from navigator.corpus.parse_consolidated import parse_consolidated

FIXTURES = Path(__file__).parents[1] / "fixtures"
CORPUS = Path(__file__).parents[3] / "corpus"


def prov(pid, level, text, *, parent=None, lang="en", title=None, label=None, lead_in=None,
         own_text=None, kind="article"):  # fmt: skip
    return Provision(
        id=pid, parent_id=parent, act="aia", kind=kind, level=level, lang=lang, version="v",
        binding=kind != "recital", title=title, label=label, lead_in=lead_in, text=text,
        own_text=own_text if own_text is not None else (text if level == "point" else None),
        sources=["32024R1689"],
    )  # fmt: skip


def article_with_paragraph(point_text: str, lang: str = "en") -> list[Provision]:
    lead = "The following AI practices shall be prohibited:"
    par_text = f"{lead}\n(a) {point_text}\n(b) {point_text}"
    return [
        prov("aia/art_5", "article", f"1. {par_text}", lang=lang,
             title="Prohibited AI practices" if lang == "en" else "Pratiche di IA vietate"),
        prov("aia/art_5/par_1", "paragraph", par_text, parent="aia/art_5", lang=lang,
             label="1.", own_text=lead),
        prov("aia/art_5/par_1/pt_a", "point", point_text, parent="aia/art_5/par_1", lang=lang,
             label="(a)" if lang == "en" else "a)", lead_in=lead),
        prov("aia/art_5/par_1/pt_b", "point", point_text, parent="aia/art_5/par_1", lang=lang,
             label="(b)" if lang == "en" else "b)", lead_in=lead),
    ]  # fmt: skip


def test_short_paragraph_is_one_chunk():
    chunks = build_chunks(article_with_paragraph("short text;"))
    assert [c.provision_id for c in chunks] == ["aia/art_5/par_1"]
    chunk = chunks[0]
    assert chunk.id == "aia/art_5/par_1#en"
    assert chunk.heading == "AI Act › Article 5 › Prohibited AI practices › paragraph 1"
    assert chunk.embed_text.startswith(chunk.heading + "\n")
    assert "(b) short text;" in chunk.text


def test_long_paragraph_splits_into_points_with_lead_in():
    chunks = build_chunks(article_with_paragraph("word " * 400), max_tokens=350)
    ids = [c.provision_id for c in chunks]
    assert "aia/art_5/par_1/pt_a" in ids and "aia/art_5/par_1/pt_b" in ids
    point = next(c for c in chunks if c.provision_id == "aia/art_5/par_1/pt_a")
    assert "The following AI practices shall be prohibited:" in point.embed_text
    assert point.heading.endswith("› paragraph 1 › point (a)")


def test_heading_italian():
    (chunk,) = build_chunks(article_with_paragraph("testo breve;", lang="it"))
    assert chunk.heading == "AI Act › Articolo 5 › Pratiche di IA vietate › paragrafo 1"


def test_long_leaf_is_split_into_parts():
    text = "\n".join(["sentence " * 100] * 6)
    chunks = build_chunks([prov("aia/art_99", "article", text, own_text=text)], max_tokens=350)
    assert len(chunks) > 1
    assert chunks[0].id == "aia/art_99#en" and chunks[1].id == "aia/art_99#en~2"
    assert all(len(c.text) // 4 <= 350 for c in chunks)
    assert {c.provision_id for c in chunks} == {"aia/art_99"}


def test_intro_chunk_keeps_own_text_of_long_article():
    nodes = {n.id: n for n in parse_consolidated(
        (FIXTURES / "cons_markers_en.xhtml").read_bytes(), "aia", "en", "2026-07-27")}  # fmt: skip
    chunks = build_chunks([n for n in nodes.values() if n.id.startswith("aia/art_113")])
    intro = [c for c in chunks if c.provision_id == "aia/art_113"]
    assert intro and "It shall apply from 2 August 2026." in intro[0].text


def test_recital_chunk():
    (chunk,) = build_chunks([prov("aia/rct_42", "recital", "Recital text.", kind="recital",
                                  label="(42)")])  # fmt: skip
    assert chunk.heading == "AI Act › Recital 42" and chunk.binding is False


def test_build_chunks_is_deterministic():
    provisions = parse_consolidated(
        (FIXTURES / "cons_art5_en.xhtml").read_bytes(), "aia", "en", "2026-07-27"
    )
    assert build_chunks(provisions) == build_chunks(list(reversed(provisions)))


@pytest.mark.corpus
def test_build_corpus_deterministic_and_complete(tmp_path):
    first = build_corpus(CORPUS).read_bytes()
    second = build_corpus(CORPUS).read_bytes()
    assert first == second and b"\r\n" not in first


@pytest.mark.corpus
def test_en_it_same_provisions_and_every_provision_covered():
    import json

    path = build_corpus(CORPUS)
    chunks = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    by_lang: dict[str, set[str]] = {}
    for c in chunks:
        by_lang.setdefault(c["lang"], set()).add(c["provision_id"])
    assert by_lang["en"] == by_lang["it"]
    covered = by_lang["en"]
    from navigator.corpus.parse_consolidated import parse_consolidated as parse

    provisions = parse(
        (CORPUS / "raw" / "aia-consolidated.en.xhtml").read_bytes(), "aia", "en", "v"
    )
    parents = {p.parent_id for p in provisions}
    for leaf in (p for p in provisions if p.id not in parents):
        segments = leaf.id.split("/")
        ancestors = {"/".join(segments[:i]) for i in range(2, len(segments) + 1)}
        assert ancestors & covered, leaf.id
