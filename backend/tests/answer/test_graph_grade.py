"""The answer graph with the source grader."""

from navigator.answer.graph import answer, build_answer_graph, stream_answer
from tests.answer.test_graph import StubModel, StubRetriever


class Recorder(StubModel):
    """StubModel that keeps the prompts it was given."""

    def __init__(self, *answers: str):
        super().__init__(*answers)
        self.prompts: list[str] = []

    def __call__(self, prompt: str):
        self.prompts.append(prompt)
        return super().__call__(prompt)


def grader(reply: str):
    calls = []

    def grade(prompt: str) -> str:
        calls.append(prompt)
        return reply

    grade.calls = calls
    return grade


def run(reply: str, *answers: str):
    model = Recorder(*answers)
    g = grader(reply)
    graph = build_answer_graph(StubRetriever(0.9), model, threshold=0.0, grader=g)
    return answer("Who must do a FRIA?", "en", graph), model, g


def test_none_abstains_without_writing_an_answer():
    result, model, g = run('{"relevant": [], "coverage": "none", "missing": "the deadline"}')
    assert len(g.calls) == 1
    assert model.calls == 0
    assert result.abstained and result.reason == "no_relevant_source"
    assert result.graded and result.coverage == "none"
    assert "grade" in result.timings_ms


def test_only_relevant_passages_reach_the_prompt_with_their_numbers():
    result, model, _ = run('{"relevant": [2, 5], "coverage": "full"}', "Deployers [5].")
    prompt = model.prompts[0]
    assert "[2] AI Act › Article 2" in prompt and "[5] AI Act › Article 5" in prompt
    assert "[1] AI Act" not in prompt and "[3] AI Act" not in prompt
    assert result.relevant == [2, 5] and result.coverage == "full"
    assert result.citations[0].provision_id == "aia/art_5/par_1"


def test_citing_a_dropped_passage_fails_the_check():
    result, model, _ = run('{"relevant": [2], "coverage": "full"}', "X [3].", "Y [3].")
    assert model.calls == 2
    assert result.abstained and result.reason == "citation_check"


def test_partial_coverage_is_stated_and_carried():
    result, model, _ = run(
        '{"relevant": [1], "coverage": "partial", "missing": "the deadline"}',
        "Deployers must notify [1]; the provisions do not set a deadline.",
    )
    assert "the deadline" in model.prompts[0]
    assert result.abstained is False
    assert result.coverage == "partial" and result.missing == "the deadline"


def test_unreadable_grade_keeps_every_passage():
    result, model, _ = run("passages 1 and 2 look good", "Deployers [7].")
    assert result.graded is False and result.relevant is None
    assert "[8] AI Act" in model.prompts[0]
    assert result.abstained is False


def test_graded_event_comes_before_tokens():
    model = Recorder("Deployers [2].")
    graph = build_answer_graph(
        StubRetriever(0.9), model, threshold=0.0,
        grader=grader('{"relevant": [2], "coverage": "full"}'),
    )  # fmt: skip
    names = [e["event"] for e in stream_answer("Who?", "en", graph)]
    assert names.index("graded") < names.index("token")


def test_without_a_grader_nothing_changes():
    model = Recorder("Deployers [7].")
    result = answer("Who?", "en", build_answer_graph(StubRetriever(0.9), model, threshold=0.0))
    assert result.graded is False and "[8] AI Act" in model.prompts[0]


def test_filter_mode_drops_passages_without_the_partial_instruction():
    model = Recorder("Deployers must notify [1].")
    graph = build_answer_graph(
        StubRetriever(0.9), model, threshold=0.0, partial=False,
        grader=grader('{"relevant": [1], "coverage": "partial", "missing": "the deadline"}'),
    )  # fmt: skip
    result = answer("Who?", "en", graph)
    assert "the deadline" not in model.prompts[0]
    assert "[2] AI Act" not in model.prompts[0]
    assert result.coverage == "partial"  # recorded for the metrics
    assert result.missing is None  # but not shown as a partial answer
