from navigator.answer.parse import ParsedAnswer, check_citations, parse_answer


def test_citations_in_order_of_first_appearance():
    parsed = parse_answer("Deployers must [1][3]. Also [1, 2].")
    assert parsed.abstained is False
    assert parsed.cited == [1, 3, 2]


def test_abstention_marker_variants():
    for raw in [
        "NO_ANSWER",
        " NO_ANSWER.",
        "NO_ANSWER\nbecause the texts are silent",
        "**NO_ANSWER**",
    ]:
        assert parse_answer(raw).abstained is True, raw


def test_normal_text_is_not_abstention():
    parsed = parse_answer("Providers must register [2].")
    assert parsed.abstained is False
    assert parsed.text == "Providers must register [2]."


def test_check_unknown_passage():
    assert check_citations(ParsedAnswer(abstained=False, text="x [9]", cited=[9]), 8) == [
        "unknown passage [9]"
    ]


def test_check_no_citation():
    assert check_citations(ParsedAnswer(abstained=False, text="x", cited=[]), 8) == ["no citation"]


def test_check_abstained_is_fine():
    assert check_citations(ParsedAnswer(abstained=True, text="", cited=[]), 8) == []


def test_check_only_the_shown_passages():
    parsed = ParsedAnswer(abstained=False, text="x [3] [5]", cited=[3, 5])
    assert check_citations(parsed, {2, 5}) == ["unknown passage [3]"]
