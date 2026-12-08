import pytest

from navigator.eval.answers import AnswerItemResult
from navigator.eval.review import parse_sheet, render_sheet, select_for_review


def item(id, type="factual", cited=("aia/art_1",), expected=("aia/art_1",), abstained=False,
         answer="Providers must do X [1]."):  # fmt: skip
    return AnswerItemResult(
        id=id, lang="en", type=type, question=f"Question {id}?", expected=list(expected),
        answer=answer, abstained=abstained,
        reason="model" if abstained else "answered", top_relevance=0.9,
        cited=[] if abstained else list(cited), retried=False, timings_ms={},
    )  # fmt: skip


def items():
    return (
        [item(f"miss-{n}", cited=["aia/art_9"]) for n in range(3)]  # cites no expected
        + [item(f"unans-{n}", type="unanswerable", expected=[]) for n in range(2)]
        + [item(f"ok-{n}") for n in range(10)]
        + [item("refused", abstained=True)]
    )


def test_selection_takes_every_suspect_answer_and_a_seeded_sample_of_the_rest():
    chosen = select_for_review(items(), controls=4)
    ids = {i.id for i in chosen}
    assert {f"miss-{n}" for n in range(3)} <= ids
    assert {"unans-0", "unans-1"} <= ids
    assert len([i for i in ids if i.startswith("ok-")]) == 4
    assert "refused" not in ids  # only answers are reviewed
    assert [i.id for i in chosen] == [i.id for i in select_for_review(items(), controls=4)]
    assert [i.id for i in chosen][:3] != ["miss-0", "miss-1", "miss-2"]  # shuffled


def texts(provision_id, lang):
    return f"Text of {provision_id}."


def test_sheet_shows_question_answer_passages_and_unticked_options():
    sheet = render_sheet([item("qa-1", cited=["aia/art_9"])], texts)
    assert "<!-- id: qa-1 -->" in sheet and "Question qa-1?" in sheet
    assert "Providers must do X [1]." in sheet
    assert "[1] Art. 9" in sheet and "Text of aia/art_9." in sheet  # what the answer cites
    two = render_sheet(
        [item("qa-2", cited=["aia/art_9", "aia/art_3"], answer="X [2]. Y [1].")], texts
    )
    assert two.index("[1] Art. 3") < two.index("[2] Art. 9")  # passages in number order
    assert "Art. 1" in sheet and "Text of aia/art_1." in sheet  # what the golden set expects
    assert "- [x]" not in sheet
    assert sheet.count("- [ ]") == 4 + 2 + 4


def tick(sheet, *labels):
    for label in labels:
        sheet = sheet.replace(f"- [ ] {label}", f"- [x] {label}", 1)
    return sheet


def test_a_filled_sheet_reads_back_as_labels():
    sheet = render_sheet([item("qa-1"), item("qa-2")], texts)
    sheet = tick(sheet, "wrong", "no, a sentence", "right")
    sheet = sheet.replace("Note:", "Note: cites the wrong article", 1)
    labels = parse_sheet(sheet)
    assert labels["qa-1"] == {"answer": "wrong", "supported": "no", "golden": "right",
                              "note": "cites the wrong article"}  # fmt: skip
    assert labels["qa-2"] is None  # not reviewed yet


def test_two_ticks_in_one_question_is_an_error():
    sheet = tick(render_sheet([item("qa-1")], texts), "wrong", "correct and complete")
    with pytest.raises(ValueError, match="qa-1"):
        parse_sheet(sheet)


def test_a_half_filled_item_is_an_error():
    sheet = tick(render_sheet([item("qa-1")], texts), "wrong")
    with pytest.raises(ValueError, match="qa-1"):
        parse_sheet(sheet)


def test_provision_text_joins_the_chunks_under_a_provision_in_one_language():
    from navigator.corpus.chunk import Chunk
    from navigator.eval.review import provision_texts

    def chunk(pid, lang, text):
        return Chunk(id=f"{pid}#{lang}", provision_id=pid, lang=lang, version="v",
                     kind="article", binding=True, sources=["x"], heading="h", text=text,
                     embed_text=text, cross_refs=[])  # fmt: skip

    lookup = provision_texts([chunk("aia/art_5/par_1/pt_a", "en", "(a) first"),
                              chunk("aia/art_5/par_1/pt_b", "en", "(b) second"),
                              chunk("aia/art_5/par_10", "en", "not a child"),
                              chunk("aia/art_5/par_1/pt_a", "it", "(a) primo")])  # fmt: skip
    assert lookup("aia/art_5/par_1", "en") == "(a) first\n(b) second"
    assert lookup("aia/art_5/par_1/pt_a", "it") == "(a) primo"
    assert "not in the corpus" in lookup("aia/art_99", "en")
    # a point inside a chunk of its parent: the parent's text, said so
    assert lookup("aia/art_5/par_1/pt_a/i", "en") == "(from aia/art_5/par_1/pt_a)\n(a) first"


def test_a_provision_in_one_chunk_reads_as_the_answer_model_saw_it():
    # the answer prompt shows the indexed passage: heading, the parent's lead-in, the
    # text; a point judged without its lead-in looks unsupported when it is not
    from navigator.corpus.chunk import Chunk
    from navigator.eval.review import provision_texts

    point = Chunk(id="aia/art_27/par_1/pt_f#en", provision_id="aia/art_27/par_1/pt_f",
                  lang="en", version="v", kind="article", binding=True, sources=["x"],
                  heading="AI Act > Article 27 > paragraph 1 > point (f)",
                  text="(f) the measures to be taken",
                  embed_text="AI Act > Article 27 > paragraph 1 > point (f)\n"
                             "Prior to deploying, deployers shall perform an assessment:\n"
                             "(f) the measures to be taken", cross_refs=[])  # fmt: skip
    text = provision_texts([point])("aia/art_27/par_1/pt_f", "en")
    assert text == point.embed_text


def test_write_sheet_never_overwrites_a_sheet(tmp_path):
    from navigator.eval.review import write_sheet

    out = tmp_path / "review.md"
    write_sheet([item("qa-1")], texts, out)
    assert "qa-1" in out.read_text(encoding="utf-8")
    out.write_text("my ticks", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write_sheet([item("qa-1")], texts, out)
    assert out.read_text(encoding="utf-8") == "my ticks"


def labels(answer="correct", supported="yes", golden="right"):
    return {"answer": answer, "supported": supported, "golden": golden, "note": ""}


def test_review_summary_counts_labels_by_group_and_language():
    from navigator.eval.review import review_summary

    reviewed = [item("miss-0", cited=["aia/art_9"]),
                item("unans-0", type="unanswerable", expected=[]),
                item("ok-0"), item("ok-1")]  # fmt: skip
    reviewed[1] = reviewed[1].model_copy(update={"lang": "it"})
    got = review_summary(
        {"miss-0": labels("wrong", "no", "incomplete"), "unans-0": labels("should_refuse"),
         "ok-0": labels(), "ok-1": labels("incomplete", golden="flawed")},
        reviewed,
    )  # fmt: skip
    assert got["control"] == {"n": 2, "correct": 1, "incomplete": 1, "wrong": 0,
                              "should_refuse": 0, "unsupported": 0, "golden_incomplete": 0,
                              "golden_wrong": 0, "golden_flawed": 1}  # fmt: skip
    assert got["cites none of the expected"]["wrong"] == 1
    assert got["cites none of the expected"]["unsupported"] == 1
    assert got["unanswerable, answered"]["should_refuse"] == 1
    assert got["all"]["n"] == 4 and got["all, en"]["n"] == 3 and got["all, it"]["n"] == 1
    assert list(got)[:3] == ["control", "cites none of the expected", "unanswerable, answered"]


def test_review_summary_needs_every_item_labelled():
    from navigator.eval.review import review_summary

    with pytest.raises(ValueError, match="ok-1"):
        review_summary({"ok-0": labels(), "ok-1": None}, [item("ok-0"), item("ok-1")])


def test_who_labelled_a_sheet_is_read_from_its_title():
    from navigator.eval.review import labelled_by

    sheet = render_sheet([item("qa-1")], texts, name="run")
    assert labelled_by(sheet) == "a person"
    marked = sheet.replace("# Answer review: ", "# Answer review (labels by Claude agents): ", 1)
    assert labelled_by(marked) == "labels by Claude agents"
