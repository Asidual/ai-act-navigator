from navigator.answer.graph import AnswerResult
from navigator.answer.trace import LlmCall, diagnose, stage_name


def result(**overrides) -> AnswerResult:
    base = dict(
        question="q", lang="en", answer="A [1].", abstained=False, reason="answered",
        citations=[], passages=[], retried=False,
        timings_ms={"rerank": 600.0, "generate": 400.0},
        top_relevance=0.9,
    )  # fmt: skip
    return AnswerResult(**{**base, **overrides})


def kinds(items) -> list[str]:
    return [d.kind for d in items]


def test_clean_answer_with_a_dominant_rerank_is_one_bottleneck_warning():
    out = diagnose(result())
    assert kinds(out) == ["bottleneck"]
    assert out[0].stage == "rerank"
    assert "60%" in out[0].message


def test_no_bottleneck_when_no_stage_reaches_half():
    out = diagnose(result(timings_ms={"rerank": 400.0, "generate": 400.0, "embed": 300.0}))
    assert out == []


def test_faults_lead_then_problems_then_warnings_then_notes():
    out = diagnose(
        result(retried=True, timings_ms={"rerank": 900.0, "expand": 10.0, "generate": 90.0}),
        faults=["bad_citation"],
    )
    assert kinds(out) == ["fault", "citation_retry", "bottleneck", "expansion"]
    assert [d.severity for d in out] == ["problem", "problem", "warning", "info"]


def test_abstention_names_its_reason():
    out = diagnose(result(abstained=True, reason="model", answer="no", top_relevance=0.72))
    abstained = [d for d in out if d.kind == "abstained"][0]
    assert "found no answer" in abstained.message


def test_weak_retrieval_only_when_answering():
    assert "weak_retrieval" in kinds(diagnose(result(top_relevance=0.3)))
    assert "weak_retrieval" not in kinds(
        diagnose(result(top_relevance=0.3, abstained=True, reason="model"))
    )


def test_no_rerank_replaces_weak_retrieval():
    out = diagnose(result(top_relevance=0.2), faults=["no_rerank"])
    assert "no_rerank" in kinds(out)
    assert "weak_retrieval" not in kinds(out)


def test_cold_call_is_reported_with_its_wait():
    calls = [LlmCall(node="generate", model="gemma4:26b", ms=30000.0, first_token_ms=28000.0,
                     cold=True)]  # fmt: skip
    out = diagnose(result(calls=calls))
    cold = [d for d in out if d.kind == "cold_model"][0]
    assert "gemma4:26b" in cold.message and "28.0 s" in cold.message


def test_unknown_coldness_says_nothing():
    calls = [LlmCall(node="generate", ms=1.0, cold=None)]
    assert "cold_model" not in kinds(diagnose(result(calls=calls)))


def test_stage_names():
    assert stage_name("generate") == "answer"
    assert stage_name("generate_2") == "answer (draft 2)"
    assert stage_name("rerank") == "rerank"
    assert stage_name("odd") == "odd"


def test_old_results_without_trace_fields_still_load():
    old = result().model_dump()
    for key in ("calls", "diagnostics", "faults"):
        old.pop(key, None)
    assert AnswerResult.model_validate(old).calls == []


def test_bad_citation_on_an_abstaining_draft_says_nothing_was_added():
    out = diagnose(result(abstained=True, reason="model", answer="no"), faults=["bad_citation"])
    assert "nothing was added" in out[0].message


def test_recitals_only_answer_is_flagged():
    from navigator.answer.graph import Citation

    def cite(n, pid, binding):
        return Citation(n=n, chunk_id=pid + "#it", provision_id=pid, label=pid, heading="h",
                        text="t", binding=binding, relevance=0.9)  # fmt: skip

    recitals = [cite(1, "aia/rct_1", False), cite(2, "aia/rct_44", False)]
    assert "recitals_only" in kinds(diagnose(result(citations=recitals)))
    mixed = [*recitals, cite(3, "aia/art_5/par_1", True)]
    assert "recitals_only" not in kinds(diagnose(result(citations=mixed)))


def test_speed_is_left_out_when_the_window_is_too_short():
    from navigator.answer.graph import _llm_call
    from navigator.answer.trace import Usage

    usage = Usage(model="m", prompt_tokens=10, completion_tokens=136, cold=True)
    short = _llm_call("generate", {"usage": usage, "first": 35.2, "last": 35.33}, 0.0, 35.4)
    assert short.tokens_per_s is None and short.first_token_ms == 35200.0
    long = _llm_call("generate", {"usage": usage, "first": 1.0, "last": 3.0}, 0.0, 3.1)
    assert long.tokens_per_s == 68.0
