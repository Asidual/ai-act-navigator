from navigator.corpus.model import Provision
from navigator.retrieval.parent import (
    PARENT_MAX_CHARS,
    ArticleText,
    article_of,
    article_texts,
    merge_parents,
)
from navigator.retrieval.search import Hit

TEXTS = {("en", "aia/art_6"): ArticleText(heading="AI Act Article 6", text="Whole article 6.")}


def hit(pid: str, rank: int, score: float | None = None) -> Hit:
    s = score if score is not None else 1.0 / rank
    return Hit(
        chunk_id=f"{pid}#en", provision_id=pid, heading=f"H {pid}", text=f"T {pid}",
        passage=f"H {pid}\nT {pid}", score=s, rank=rank, relevance=s,
    )  # fmt: skip


def test_article_of():
    assert article_of("aia/art_5/par_1/pt_a") == "aia/art_5"
    assert article_of("aia/art_5") is None
    assert article_of("aia/anx_III/pt_1") is None
    assert article_of("aia/rct_12") is None


def test_two_paragraphs_of_a_short_article_become_the_article():
    ranked = [hit("aia/art_9/par_1", 1), hit("aia/art_6/par_2", 2), hit("aia/art_6/par_1", 3)]
    out = merge_parents(ranked, TEXTS, "en", k=3)
    assert [h.provision_id for h in out] == ["aia/art_9/par_1", "aia/art_6"]
    merged = out[1]
    assert merged.chunk_id == "aia/art_6#en@article"
    assert merged.text == "Whole article 6."
    assert merged.passage == "AI Act Article 6\nWhole article 6."
    assert merged.score == 0.5 and merged.relevance == 0.5


def test_a_long_article_or_an_annex_is_left_alone():
    ranked = [hit("aia/art_3/pt_1", 1), hit("aia/art_3/pt_2", 2), hit("aia/anx_III/pt_1", 3)]
    ranked.append(hit("aia/anx_III/pt_2", 4))
    assert merge_parents(ranked, TEXTS, "en", k=4) == ranked


def test_freed_places_fill_from_the_next_hits_but_not_from_the_merged_article():
    ranked = [
        hit("aia/art_6/par_1", 1),
        hit("aia/art_6/par_2", 2),
        hit("aia/art_6/par_3", 3),
        hit("aia/art_7/par_1", 4),
    ]
    out = merge_parents(ranked, TEXTS, "en", k=2)
    assert [h.provision_id for h in out] == ["aia/art_6", "aia/art_7/par_1"]


def test_ranks_are_renumbered():
    ranked = [hit("aia/art_6/par_1", 1), hit("aia/art_9/par_1", 2), hit("aia/art_6/par_2", 3)]
    ranked.append(hit("aia/art_10/par_1", 4))
    out = merge_parents(ranked, TEXTS, "en", k=3)
    assert [h.rank for h in out] == [1, 2, 3]
    assert [h.provision_id for h in out] == ["aia/art_6", "aia/art_9/par_1", "aia/art_10/par_1"]


def test_article_texts_keep_short_articles_only():
    def p(pid, level, text, parent=None):
        return Provision(
            id=pid, parent_id=parent, act="aia", kind="article", level=level, lang="en",
            version="v", binding=True, title="Title", text=text, sources=["x"],
        )  # fmt: skip

    short = p("aia/art_6", "article", "Short text.")
    long = p("aia/art_3", "article", "x" * (PARENT_MAX_CHARS + 1))
    par = p("aia/art_6/par_1", "paragraph", "Short text.", parent="aia/art_6")
    texts = article_texts([short, long, par])
    assert list(texts) == [("en", "aia/art_6")]
    assert texts[("en", "aia/art_6")].text == "Short text."
    assert "Article 6" in texts[("en", "aia/art_6")].heading
