from navigator.answer.grade import Grade, build_grade_prompt, parse_grade
from navigator.retrieval.search import Hit


def hit(n: int) -> Hit:
    return Hit(chunk_id=f"aia/art_{n}/par_1#en", provision_id=f"aia/art_{n}/par_1",
               heading=f"AI Act › Article {n}", text=f"text {n}", score=1.0, rank=n)  # fmt: skip


def test_plain_json():
    g = parse_grade('{"relevant": [2, 5], "coverage": "full", "missing": null}', 8)
    assert g == Grade(relevant=[2, 5], coverage="full", missing=None)


def test_fenced_json_and_prose_around_it():
    raw = (
        'Here is my verdict:\n```json\n{"relevant": [1], "coverage": "partial", '
        '"missing": "the deadline"}\n```'
    )
    g = parse_grade(raw, 8)
    assert g == Grade(relevant=[1], coverage="partial", missing="the deadline")


def test_out_of_range_and_duplicates_are_dropped():
    g = parse_grade('{"relevant": [0, 3, 3, 9, "4"], "coverage": "full"}', 8)
    assert g.relevant == [3, 4]


def test_full_with_no_passage_means_none():
    g = parse_grade('{"relevant": [], "coverage": "full", "missing": null}', 8)
    assert g.coverage == "none"


def test_none_keeps_no_passage():
    g = parse_grade('{"relevant": [2], "coverage": "none", "missing": "everything"}', 8)
    assert g.coverage == "none" and g.relevant == []


def test_invalid_replies_are_not_a_grade():
    assert parse_grade("I think passages 1 and 2 help.", 8) is None
    assert parse_grade('{"relevant": [1], "coverage": "maybe"}', 8) is None
    assert parse_grade('{"coverage": "full"}', 8) is None


def test_prompt_numbers_passages_and_names_the_verdicts():
    prompt = build_grade_prompt("Who must do a FRIA?", "en", [hit(n) for n in range(1, 4)])
    assert "[1] AI Act › Article 1" in prompt and "[3] AI Act › Article 3" in prompt
    for word in ('"full"', '"partial"', '"none"', '"relevant"', '"missing"'):
        assert word in prompt
    assert "Who must do a FRIA?" in prompt


def test_grading_options_per_mode():
    from navigator.answer.grade import grading_options

    assert grading_options("off", "m") == {"grader": None, "partial": True}
    filt = grading_options("filter", "m")
    assert callable(filt["grader"]) and filt["partial"] is False
    assert grading_options("partial", "m")["partial"] is True


def test_settings_accept_only_known_modes(monkeypatch):
    import pytest
    from pydantic import ValidationError

    from navigator.config import Settings

    monkeypatch.setenv("ANSWER_GRADE", "filter")
    assert Settings().answer_grade == "filter"
    monkeypatch.setenv("ANSWER_GRADE", "maybe")
    with pytest.raises(ValidationError):
        Settings()
