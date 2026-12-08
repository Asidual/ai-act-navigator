import json

import pytest

from navigator.eval.answers import AnswerItemResult
from navigator.eval.judge import (
    JudgedSentence,
    JudgeItem,
    build_correctness_prompt,
    build_faithfulness_prompt,
    judge_agreement,
    judge_item,
    judge_metrics,
    parse_correctness,
    parse_faithfulness,
    prompt_sha,
    run_judge,
    split_sentences,
)


def item(id="qa-1", type="factual", answer="Providers must do X [1]. Deployers do Y [2].",
         cited=("aia/art_9", "aia/art_26"), abstained=False, lang="en"):  # fmt: skip
    return AnswerItemResult(
        id=id, lang=lang, type=type, question=f"Question {id}?",
        expected=[] if type == "unanswerable" else ["aia/art_9"], answer=answer,
        abstained=abstained, reason="model" if abstained else "answered", top_relevance=0.9,
        cited=[] if abstained else list(cited), retried=False, timings_ms={},
    )  # fmt: skip


def texts(provision_id, lang):
    return f"Text of {provision_id}."


def test_sentences_split_an_answer_and_keep_their_citations():
    answer = (
        "Providers must do X [1]. Deployers must do Y [2, 3].\n\n"
        "- **Item** Z, e.g. under Art. 5 [1]\n"
        "Recitals are not binding."
    )
    assert split_sentences(answer) == [
        ("Providers must do X [1].", [1]),
        ("Deployers must do Y [2, 3].", [2, 3]),
        ("- **Item** Z, e.g. under Art. 5 [1]", [1]),
        ("Recitals are not binding.", []),
    ]


def test_correctness_prompt_holds_question_reference_passages_and_answer():
    prompt = build_correctness_prompt(item(), "The reference answer.", texts)
    for part in ("Question qa-1?", "The reference answer.", "Text of aia/art_26.",
                 "Providers must do X [1].", '"should_refuse"'):  # fmt: skip
        assert part in prompt
    assert prompt.index("[1] Art. 9") < prompt.index("[2] Art. 26")
    unanswerable = build_correctness_prompt(item(type="unanswerable"), None, texts)
    assert "do not answer this question" in unanswerable


def test_faithfulness_prompt_numbers_the_sentences_with_their_citations():
    prompt = build_faithfulness_prompt(item(), texts)
    assert "1. Providers must do X [1]. (cites [1])" in prompt
    assert "2. Deployers do Y [2]. (cites [2])" in prompt
    assert "Text of aia/art_9." in prompt and '"no_claim"' in prompt


def test_correctness_reply_is_read_from_json_in_prose_or_a_fence():
    assert parse_correctness('```json\n{"verdict": "incomplete", "reason": "misses Z"}\n```') == (
        "incomplete",
        "misses Z",
    )
    assert parse_correctness('{"verdict": "maybe"}') is None
    assert parse_correctness("no json") is None


def test_faithfulness_reply_needs_one_known_verdict_per_sentence():
    reply = json.dumps({"sentences": [{"n": 1, "verdict": "yes"}, {"n": 2, "verdict": "no"}]})
    assert parse_faithfulness(reply, 2) == ["yes", "no"]
    assert parse_faithfulness(reply, 3) is None  # a sentence left out
    assert parse_faithfulness('{"sentences": [{"n": 1, "verdict": "perhaps"}]}', 1) is None


def test_faithfulness_verdicts_are_read_in_order_when_n_holds_the_cited_passage():
    # seen with qwen3: "n" is the passage a sentence cites, not the sentence number
    reply = json.dumps({"sentences": [{"n": 1, "verdict": "yes"}, {"n": 1, "verdict": "no"},
                                      {"n": 4, "verdict": "yes"}]})  # fmt: skip
    assert parse_faithfulness(reply, 3) == ["yes", "no", "yes"]


TWO_SENTENCES = '{"sentences": [{"n": 1, "verdict": "yes"}, {"n": 2, "verdict": "no"}]}'


def fake_model(correct='{"verdict": "correct", "reason": "ok"}', faithful=TWO_SENTENCES):
    calls = []

    def complete(prompt):
        calls.append(prompt)
        return faithful if "Sentences:" in prompt else correct

    complete.calls = calls
    return complete


def test_judge_item_asks_both_questions_and_records_the_verdicts():
    judged = judge_item(item(), "Ref.", texts, fake_model())
    assert judged.answer == "correct" and judged.reason == "ok"
    assert [s.verdict for s in judged.sentences] == ["yes", "no"]
    assert judged.supported == "no"
    unreadable = judge_item(item(), "Ref.", texts, fake_model(faithful="??"))
    assert unreadable.supported is None and unreadable.sentences[0].verdict is None


def test_a_sentence_without_a_legal_claim_does_not_count_against_support():
    model = fake_model(faithful='{"sentences": [{"n": 1, "verdict": "yes"},'
                                ' {"n": 2, "verdict": "no_claim"}]}')  # fmt: skip
    assert judge_item(item(), "Ref.", texts, model).supported == "yes"


def judged(id, answer="correct", supported="yes", type="factual", verdicts=("yes",)):
    return JudgeItem(id=id, lang="en", type=type, answer=answer, reason="",
                     sentences=[JudgedSentence(text="s", cites=[1], verdict=v) for v in verdicts],
                     supported=supported)  # fmt: skip


def test_judge_metrics_count_correct_answers_and_supported_sentences():
    m = judge_metrics([
        judged("a"), judged("b", answer="incomplete", supported="no", verdicts=("yes", "no")),
        judged("c", answer="wrong", verdicts=("yes", "no_claim")),
        judged("d", answer="should_refuse", type="unanswerable"),
        judged("e", answer=None, supported=None, verdicts=(None,)),
    ])  # fmt: skip
    assert m["n"] == 5 and m["unreadable"] == 1
    assert m["correct"] == pytest.approx(1 / 3, abs=1e-4)  # a, b, c answerable and readable
    assert m["correct_or_incomplete"] == pytest.approx(2 / 3, abs=1e-4)
    assert m["faithful_answers"] == pytest.approx(3 / 4)
    assert m["faithful_sentences"] == pytest.approx(4 / 5)  # no_claim left out


def test_agreement_with_review_labels_on_yes_no_outcomes():
    labels = {
        "a": {"answer": "correct", "supported": "yes", "golden": "right", "note": ""},
        "b": {"answer": "incomplete", "supported": "no", "golden": "right", "note": ""},
        "c": {"answer": "wrong", "supported": "no", "golden": "right", "note": ""},
        "d": {"answer": "should_refuse", "supported": "yes", "golden": "right", "note": ""},
    }
    items = [judged("a"), judged("b", answer="correct", supported="no"),
             judged("c", answer="incomplete", supported="no"),
             judged("d", answer="should_refuse", supported="no"),
             judged("x")]  # fmt: skip
    got = judge_agreement(items, labels)
    assert got["n"] == 4
    assert got["answer_agree"] == pytest.approx(0.75)  # c: wrong vs incomplete
    assert got["supported_agree"] == pytest.approx(0.75)  # d
    assert got["answer_kappa"] == pytest.approx(0.5)
    assert got["validated"] is False  # kappa below 0.6


def test_abstained_answers_are_not_judged_and_a_run_resumes(tmp_path):
    items = [item("qa-1"), item("qa-2", abstained=True), item("qa-3")]
    model = fake_model()
    checkpoint = tmp_path / "j.partial.jsonl"
    run = run_judge(items, {"qa-1": "R", "qa-3": "R"}, texts, model, {"m": 1}, checkpoint)
    assert [i.id for i in run.items] == ["qa-1", "qa-3"]
    assert len(model.calls) == 4
    again = fake_model()
    run_judge(items, {"qa-1": "R", "qa-3": "R"}, texts, again, {"m": 1}, checkpoint)
    assert again.calls == []  # everything came from the checkpoint
    with pytest.raises(ValueError):
        run_judge(items, {}, texts, again, {"m": 2}, checkpoint)  # another setup


def test_rubric_v1_keeps_the_prompts_measured_on_test():
    # the agreement on the test sheet was measured with these prompts
    assert prompt_sha("v1") == "33c159de89f3"


def test_rubric_v2_asks_for_the_points_and_the_evidence_before_the_verdict():
    correctness = build_correctness_prompt(item(), "The reference answer.", texts, rubric="v2")
    faithfulness = build_faithfulness_prompt(item(), texts, rubric="v2")
    assert '"points"' in correctness and '"extra_claims"' in correctness
    assert correctness.index('"points"') < correctness.index('"verdict"')
    assert '"evidence"' in faithfulness
    assert faithfulness.index('"evidence"') < faithfulness.index('"verdict"')
    assert "1. Providers must do X [1]. (cites [1])" in faithfulness
    assert prompt_sha("v2") != prompt_sha("v1")
    with pytest.raises(ValueError):
        prompt_sha("v9")


def test_v2_replies_with_points_and_evidence_are_read():
    reply = json.dumps({"points": [{"point": "X", "given": True}], "extra_claims": ["Z"],
                        "verdict": "wrong", "reason": "adds Z"})  # fmt: skip
    assert parse_correctness(reply) == ("wrong", "adds Z")
    sentences = json.dumps({"sentences": [{"n": 1, "evidence": "must do X", "verdict": "yes"},
                                          {"n": 2, "evidence": "", "verdict": "no"}]})  # fmt: skip
    assert parse_faithfulness(sentences, 2) == ["yes", "no"]


def test_a_run_records_its_rubric_and_does_not_resume_from_another(tmp_path):
    items = [item("qa-1")]
    checkpoint = tmp_path / "j.partial.jsonl"
    model = fake_model()
    run = run_judge(items, {"qa-1": "R"}, texts, model, {"m": 1}, checkpoint, rubric="v2")
    assert run.meta["rubric"] == "v2" and run.meta["prompt_sha"] == prompt_sha("v2")
    assert '"points"' in model.calls[0]
    checkpoint.write_text(checkpoint.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(ValueError):
        run_judge(items, {"qa-1": "R"}, texts, fake_model(), {"m": 1}, checkpoint, rubric="v1")


def test_rubric_v3_lists_missing_and_changed_claims_and_keeps_the_v1_sentence_check():
    correctness = build_correctness_prompt(item(), "The reference answer.", texts, rubric="v3")
    assert '"missing"' in correctness and '"changed"' in correctness
    assert correctness.index('"changed"') < correctness.index('"verdict"')
    assert "recitals are not binding" in correctness  # a true note, not a change
    assert build_faithfulness_prompt(item(), texts, rubric="v3") == build_faithfulness_prompt(
        item(), texts, rubric="v1"
    )
    assert len({prompt_sha("v1"), prompt_sha("v2"), prompt_sha("v3")}) == 3
