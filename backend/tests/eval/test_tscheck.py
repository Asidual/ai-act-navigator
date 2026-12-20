import pytest

from navigator.index.db import upsert_chunks
from tests.conftest import make_chunk

pytestmark = pytest.mark.db

QUESTION = "Quali obblighi ha il fornitore dell'IA?"


@pytest.fixture
def chunks(db_conn):
    upsert_chunks(
        db_conn,
        [
            make_chunk("aia/art_16", "Il fornitore garantisce la conformità.", "it"),
            make_chunk(
                "aia/art_16", "Il fornitore tiene i registri dell'IA.", "it", id="aia/art_16#it~2"
            ),
            make_chunk("aia/art_17", "Obblighi del deployer.", "it"),
            make_chunk("aia/art_18/par_1", "Il deployer informa le persone.", "it"),
        ],
    )  # fmt: skip
    return db_conn


def test_an_elided_article_is_reported_token_by_token(chunks):
    from navigator.eval.tscheck import lexeme_report

    report = lexeme_report(chunks, QUESTION, ["aia/art_16#it"], "italian")
    tokens = {t["token"]: t["lexemes"] for t in report["tokens"]}
    assert tokens["dell"] == [] and tokens["IA"] == ["ia"]  # a stop word, then the noun
    assert "'" not in tokens  # blanks are dropped
    assert report["query_lexemes"] == ["qual", "obblig", "fornitor", "ia"]


def test_missing_lists_query_lexemes_absent_from_the_chunks(chunks):
    from navigator.eval.tscheck import lexeme_report

    one = lexeme_report(chunks, QUESTION, ["aia/art_16#it"], "italian")
    assert one["missing"] == ["qual", "obblig", "ia"]
    both = lexeme_report(chunks, QUESTION, ["aia/art_16#it", "aia/art_16#it~2"], "italian")
    assert both["missing"] == ["qual", "obblig"]  # "ia" is in the second part


def test_chunks_of_a_provision_are_its_own_and_their_parts(chunks):
    from navigator.eval.tscheck import provision_chunks

    assert provision_chunks(chunks, "aia/art_16", "it") == ["aia/art_16#it", "aia/art_16#it~2"]
    assert provision_chunks(chunks, "aia/art_17", "it") == ["aia/art_17#it"]
    assert provision_chunks(chunks, "aia/art_16", "en") == []


def test_a_provision_without_a_chunk_takes_the_chunks_that_cover_it(chunks):
    from navigator.eval.tscheck import provision_chunks

    # a point inside a whole paragraph chunk: the paragraph covers it (the recall rule)
    assert provision_chunks(chunks, "aia/art_17/par_2/pt_a", "it") == ["aia/art_17#it"]
    # an article split in parts is not whole: its parts cover only the article itself
    assert provision_chunks(chunks, "aia/art_16/par_1", "it") == []
    # an article without a chunk of its own: its paragraphs' chunks
    assert provision_chunks(chunks, "aia/art_18", "it") == ["aia/art_18/par_1#it"]


def test_full_lexical_rank_beyond_any_window(chunks):
    from navigator.eval.tscheck import lexical_rank

    art_16 = ["aia/art_16#it", "aia/art_16#it~2"]
    assert lexical_rank(chunks, "registri", art_16, "it") == 1  # only the second part has it
    assert lexical_rank(chunks, "obblighi del fornitore", ["aia/art_17#it"], "it") is not None
    assert lexical_rank(chunks, "fornitore", ["aia/art_17#it"], "it") is None  # no shared word


def test_check_lists_only_provisions_italian_lexical_misses_and_english_finds(chunks):
    from navigator.eval.retrieval import EvalRun, ItemResult
    from navigator.eval.tscheck import ts_check
    from navigator.golden.schema import GoldenItem, split_for

    def g(gid, lang, src=None):
        return GoldenItem(
            id=gid, lang=lang, question=QUESTION if lang == "it" else "Provider duties?",
            type="multi_hop", expected_provisions=["aia/art_16", "aia/art_17"],
            status="approved", split=split_for(gid), reference_answer="a",
            origin="translated" if src else "generated", translation_of=src,
        )  # fmt: skip

    def r(gid, lang, lexical):
        return ItemResult(
            id=gid, lang=lang, type="multi_hop", expected=["aia/art_16", "aia/art_17"],
            hits=[], first_rank=None, recall={"recall@5": 0.0}, rr=0.0, timings_ms={},
            stages={"lexical": lexical},
        )  # fmt: skip

    golden = [g("mh-0001", "en"), g("tr-mh-0001", "it", src="mh-0001")]
    run = EvalRun(items=[
        r("mh-0001", "en", {"aia/art_16": 4, "aia/art_17": None}),  # art_17: both miss
        r("tr-mh-0001", "it", {"aia/art_16": None, "aia/art_17": None}),
    ])  # fmt: skip
    [case] = ts_check(chunks, run, golden)
    assert (case["it_id"], case["provision"]) == ("tr-mh-0001", "aia/art_16")
    assert case["it"]["chunks"] == ["aia/art_16#it", "aia/art_16#it~2"]
    assert case["it"]["missing"] == ["qual", "obblig"] and case["en"]["candidate_rank"] == 4
    assert case["it"]["question_words"] == ["qual"]
    assert case["it"]["full_rank_without_question_words"] is not None
    assert "question_words" not in case["en"]  # the diagnostic is for the Italian side


def test_rank_without_some_lexemes(chunks):
    from navigator.eval.tscheck import lexical_rank

    art_16 = ["aia/art_16#it"]
    # the shorter art_17 chunk matches "obblighi" and ranks above art_16 ("conformità")
    assert lexical_rank(chunks, "obblighi e conformità", art_16, "it") == 2
    assert lexical_rank(chunks, "obblighi e conformità", art_16, "it", drop={"obblig"}) == 1
    assert lexical_rank(chunks, "conformità", art_16, "it", drop={"conform"}) is None
