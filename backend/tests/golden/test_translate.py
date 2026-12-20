import json

import pytest

from navigator.corpus.model import Provision
from navigator.golden.schema import GoldenItem, split_for
from navigator.golden.translate import translate_items, translation_sources

ENGLISH_TEXT = "The provider shall keep the technical documentation up to date."
ITALIAN_TEXT = "Il fornitore mantiene aggiornata la documentazione tecnica."


def prov(pid: str, lang: str, text: str) -> Provision:
    return Provision(
        id=pid, parent_id=None, act="aia", kind="article", level="paragraph", lang=lang,
        version="v", binding=True, text=text, sources=["32024R1689"],
    )  # fmt: skip


PROVISIONS = [
    prov("aia/art_11/par_1", "en", ENGLISH_TEXT),
    prov("aia/art_11/par_1", "it", ITALIAN_TEXT),
]


def golden(gid: str, lang: str = "en", **kw) -> GoldenItem:
    fields = dict(
        id=gid, lang=lang, question="Who keeps the documentation up to date?",
        type="factual", expected_provisions=["aia/art_11/par_1"], origin="generated",
        status="approved", split=split_for(gid), reference_answer="The provider does.",
    )  # fmt: skip
    fields.update(kw)
    return GoldenItem(**fields)


def dev_id(prefix: str, start: int = 1) -> str:
    """The first id from `start` on that falls in `dev`."""
    n = start
    while split_for(f"{prefix}-{n:04d}") != "dev":
        n += 1
    return f"{prefix}-{n:04d}"


def test_sources_are_the_approved_answerable_items_of_the_split():
    keep_qa, keep_mh = dev_id("qa"), dev_id("mh")
    test_id = next(f"qa-{n:04d}" for n in range(1, 99) if split_for(f"qa-{n:04d}") == "test")
    other = dev_id("qa", int(keep_qa[3:]) + 1)
    rejected = dev_id("qa", int(other[3:]) + 1)
    items = [
        golden(keep_qa),
        golden(test_id),
        golden(other, type="unanswerable", expected_provisions=[]),
        golden(rejected, status="rejected"),
        golden(keep_mh, type="multi_hop", pair="xref",
               expected_provisions=["aia/art_11/par_1", "aia/art_12/par_1"]),
        golden(f"tr-{keep_qa}", lang="it", origin="translated", translation_of=keep_qa),
    ]  # fmt: skip
    assert [i.id for i in translation_sources(items, "dev")] == [keep_qa, keep_mh]


def fixed(reply: str):
    def complete(model: str, prompt: str) -> str:
        return reply

    return complete


def test_a_draft_copies_the_labels_and_names_its_source():
    src = golden("qa-0001", acceptable_provisions=["aia/art_11"])
    reply = json.dumps({"question": "Chi aggiorna la documentazione?", "answer": "Il fornitore."})
    [d], failed = translate_items([src], PROVISIONS, fixed(reply), "m")
    assert failed == []
    assert (d.id, d.lang, d.origin, d.status, d.translation_of) == (
        "tr-qa-0001", "it", "translated", "draft", "qa-0001")  # fmt: skip
    assert d.question == "Chi aggiorna la documentazione?"
    assert d.reference_answer == "Il fornitore."
    assert (d.type, d.pair, d.expected_provisions, d.acceptable_provisions) == (
        src.type, src.pair, src.expected_provisions, src.acceptable_provisions)  # fmt: skip
    assert d.split == split_for("qa-0001")
    assert "translated by m from qa-0001" in d.notes


def test_an_italian_source_is_translated_into_english():
    src = golden("qa-0002", lang="it", question="Chi aggiorna la documentazione?")
    reply = json.dumps({"question": "Who updates the documentation?", "answer": "The provider."})
    [d], _ = translate_items([src], PROVISIONS, fixed(reply), "m")
    assert d.lang == "en" and d.id == "tr-qa-0002"


def test_the_prompt_shows_the_target_language_text_only():
    seen: list[str] = []

    def complete(model: str, prompt: str) -> str:
        seen.append(prompt)
        return json.dumps({"question": "Domanda?", "answer": "Risposta."})

    translate_items([golden("qa-0001")], PROVISIONS, complete, "m")
    assert ITALIAN_TEXT in seen[0] and ENGLISH_TEXT not in seen[0]
    assert "Who keeps the documentation up to date?" in seen[0]


@pytest.mark.parametrize("reply", ["", "not json", '{"question": "", "answer": "x"}'])
def test_a_bad_reply_fails_that_item_only(reply):
    first = golden("qa-0001")
    second = golden("qa-0002", lang="it", question="Chi aggiorna la documentazione?")
    good = json.dumps({"question": "Who?", "answer": "The provider."})

    def complete(model: str, prompt: str) -> str:
        return reply if first.question in prompt else good

    drafts, failed = translate_items([first, second], PROVISIONS, complete, "m")
    assert failed == ["qa-0001"]
    assert [d.id for d in drafts] == ["tr-qa-0002"]


def test_a_failed_call_fails_that_item_only():
    def complete(model: str, prompt: str) -> str:
        raise TimeoutError("model too slow")

    drafts, failed = translate_items([golden("qa-0001")], PROVISIONS, complete, "m")
    assert drafts == [] and failed == ["qa-0001"]
