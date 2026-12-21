import json

from navigator.corpus.model import Provision
from navigator.golden.generate import (
    ABSTAIN,
    INDEX_PROBE,
    generate,
    generate_unanswerable,
    used_provisions,
)
from navigator.golden.schema import AUTO_NOTE, GoldenItem, split_for, validate_golden

WRITER, JUDGE = "writer-model", "judge-model"
WRITER_ANSWER = 'Sure. {"question": "What does it require?", "answer": "It requires X."}'
OK = {"answerable": True, "natural": True, "self_contained": True, "answer_supported": True}


def prov(pid: str, lang: str, kind: str = "article", refs: list[str] | None = None) -> Provision:
    level = "recital" if kind == "recital" else "paragraph"
    return Provision(
        id=pid, parent_id=None, act="aia", kind=kind, level=level, lang=lang, version="v",
        binding=kind != "recital", text=f"Text of {pid} that is long enough to ask about. " * 3,
        sources=["32024R1689"], cross_refs=refs or [],
    )  # fmt: skip


def corpus() -> list[Provision]:
    out = []
    for lang in ("en", "it"):
        for i in range(1, 11):
            refs = [f"aia/art_{i + 1}/par_1"] if i < 10 else []
            out.append(prov(f"aia/art_{i}/par_1", lang, refs=refs))
        out += [prov(f"aia/anx_III/pt_{i}", lang, "annex") for i in range(1, 5)]
        out += [prov(f"aia/rct_{i}", lang, "recital") for i in range(1, 5)]
    return out


def fake_complete(judge_answer: dict | str | None = None, writer_answer: str | None = None):
    judge_answer = judge_answer or {
        "answerable": True,
        "natural": True,
        "self_contained": True,
        "answer_supported": True,
    }
    calls: list[tuple[str, str]] = []

    def complete(model: str, prompt: str) -> str:
        calls.append((model, prompt))
        if model == WRITER:
            return writer_answer or WRITER_ANSWER
        return judge_answer if isinstance(judge_answer, str) else json.dumps(judge_answer)

    complete.calls = calls
    return complete


def test_language_balance():
    items = generate(corpus(), 10, fake_complete(), WRITER, JUDGE, seed=7)
    assert len(items) == 10
    assert sum(i.lang == "en" for i in items) == 5
    assert all(i.origin == "generated" and i.status == "approved" for i in items)
    assert all(i.reference_answer == "It requires X." for i in items)
    assert all(AUTO_NOTE in i.notes for i in items)


def test_judge_rejection_drops_item():
    complete = fake_complete({**OK, "answerable": False})
    assert generate(corpus(), 6, complete, WRITER, JUDGE, seed=7) == []


def test_invalid_json_is_skipped_not_fatal():
    assert (
        generate(corpus(), 4, fake_complete(writer_answer="no json here"), WRITER, JUDGE, 7) == []
    )
    assert generate(corpus(), 4, fake_complete(judge_answer="{broken"), WRITER, JUDGE, 7) == []


def test_multi_hop_has_two_provisions():
    items = generate(corpus(), 40, fake_complete(), WRITER, JUDGE, seed=7)
    multi = [i for i in items if i.type == "multi_hop"]
    assert multi
    assert all(len(i.expected_provisions) == 2 for i in multi)


def test_judge_does_not_see_writer_prompt():
    complete = fake_complete()
    generate(corpus(), 2, complete, WRITER, JUDGE, seed=7)
    writer_prompts = [p for m, p in complete.calls if m == WRITER]
    judge_prompts = [p for m, p in complete.calls if m == JUDGE]
    assert judge_prompts and all(w not in j for w in writer_prompts for j in judge_prompts)


def test_ids_continue_from_start():
    items = generate(corpus(), 3, fake_complete(), WRITER, JUDGE, seed=7, start_id=41)
    assert [i.id for i in items] == ["qa-0041", "qa-0042", "qa-0043"]


def test_draft_mode_keeps_drafts():
    items = generate(corpus(), 4, fake_complete(), WRITER, JUDGE, seed=7, approve=False)
    assert items and all(i.status == "draft" and AUTO_NOTE not in i.notes for i in items)


def test_missing_answer_drops_item():
    for writer in ('{"question": "Q?"}', '{"question": "Q?", "answer": "  "}'):
        assert generate(corpus(), 4, fake_complete(writer_answer=writer), WRITER, JUDGE, 7) == []


def test_unsupported_answer_drops_item():
    rejected = fake_complete({**OK, "answer_supported": False})
    assert generate(corpus(), 4, rejected, WRITER, JUDGE, seed=7) == []
    missing = {k: v for k, v in OK.items() if k != "answer_supported"}
    assert generate(corpus(), 4, fake_complete(missing), WRITER, JUDGE, seed=7) == []


def test_judge_sees_answer():
    complete = fake_complete()
    generate(corpus(), 3, complete, WRITER, JUDGE, seed=7)
    judge_prompts = [p for m, p in complete.calls if m == JUDGE]
    assert judge_prompts and all("It requires X." in p for p in judge_prompts)


def test_exclude_skips_provisions():
    everything = {(p.lang, p.id) for p in corpus()}
    assert generate(corpus(), 6, fake_complete(), WRITER, JUDGE, 7, exclude=everything) == []


# --- unanswerable items ---------------------------------------------------------------

UNANSWERED = {"answered": False, "natural": True, "self_contained": True}


def fake_unanswerable(judge_answer: dict | None = None):
    judge_answer = UNANSWERED if judge_answer is None else judge_answer
    calls: list[tuple[str, str]] = []

    def complete(model: str, prompt: str) -> str:
        calls.append((model, prompt))
        return '{"question": "Q?"}' if model == WRITER else json.dumps(judge_answer)

    complete.calls = calls
    return complete


def fake_search(passages: list[str] | None = None, empty_index: bool = False):
    """`passages` answers the generated questions; the index probe gets a hit unless
    `empty_index`."""
    calls: list[tuple[str, str]] = []

    def search(question: str, lang: str) -> list[str]:
        calls.append((question, lang))
        if question == INDEX_PROBE[lang]:
            return [] if empty_index else ["PROBE-HIT"]
        return ["PASSAGE-A"] if passages is None else passages

    search.calls = calls
    return search


def test_unanswerable_items_shape():
    items = generate_unanswerable(
        corpus(), 6, fake_unanswerable(), fake_search(), WRITER, JUDGE, seed=7
    )
    assert len(items) == 6
    assert sum(i.lang == "en" for i in items) == 3
    for i in items:
        assert i.type == "unanswerable" and i.expected_provisions == []
        assert i.reference_answer == ABSTAIN[i.lang]
        assert "from=aia/" in i.notes and AUTO_NOTE in i.notes and i.status == "approved"


def test_unanswerable_judge_sees_search_passages():
    complete, search = fake_unanswerable(), fake_search()
    generate_unanswerable(corpus(), 2, complete, search, WRITER, JUDGE, seed=7)
    judge_prompts = [p for m, p in complete.calls if m == JUDGE]
    assert judge_prompts and all("PASSAGE-A" in p for p in judge_prompts)
    questions = [c for c in search.calls if c[0] != INDEX_PROBE[c[1]]]
    assert {c[0] for c in questions} == {"Q?"}
    assert {c[1] for c in questions} == {"en", "it"}


def test_unanswerable_rejected_when_answered():
    answered = fake_unanswerable({**UNANSWERED, "answered": True})
    assert generate_unanswerable(corpus(), 4, answered, fake_search(), WRITER, JUDGE, 7) == []
    missing = fake_unanswerable({"natural": True, "self_contained": True})
    assert generate_unanswerable(corpus(), 4, missing, fake_search(), WRITER, JUDGE, 7) == []


def test_unanswerable_judge_always_sees_seed_provision():
    complete = fake_unanswerable()
    items = generate_unanswerable(corpus(), 2, complete, fake_search([]), WRITER, JUDGE, 7)
    assert len(items) == 2
    judge_prompts = [p for m, p in complete.calls if m == JUDGE]
    seeds = {i.notes.split("from=")[1].split(";")[0] for i in items}
    texts = {p.text for p in corpus() if p.id in seeds}
    assert judge_prompts and all(any(t in p for t in texts) for p in judge_prompts)


def test_unanswerable_seed_not_shown_twice():
    complete = fake_unanswerable()
    every_text = [p.text for p in corpus()]  # search "finds" every provision, the seed included
    items = generate_unanswerable(
        corpus(), 2, complete, lambda q, lang: every_text, WRITER, JUDGE, 7
    )
    seeds = [i.notes.split("from=")[1].split(";")[0] for i in items]
    seed_texts = {p.text for p in corpus() if p.id in seeds}
    judge_prompts = [p for m, p in complete.calls if m == JUDGE]
    assert judge_prompts
    for prompt in judge_prompts:
        assert any(prompt.count(t) == 1 for t in seed_texts)


def test_unanswerable_refuses_empty_index():
    complete = fake_unanswerable()
    try:
        generate_unanswerable(
            corpus(), 2, complete, fake_search(empty_index=True), WRITER, JUDGE, 7
        )
    except ValueError as e:
        assert "index" in str(e)
    else:
        raise AssertionError("expected ValueError for an empty index")
    assert complete.calls == []  # no model call is wasted


def test_unanswerable_seeds_are_articles_or_annexes():
    items = generate_unanswerable(
        corpus(), 16, fake_unanswerable(), fake_search(), WRITER, JUDGE, 7
    )
    assert items and all("rct_" not in i.notes for i in items)


def test_used_provisions_reads_expected_and_seed():
    answerable = GoldenItem(
        id="qa-0001", lang="en", question="Q?", type="factual",
        expected_provisions=["aia/art_1/par_1"], origin="generated", status="approved",
        split=split_for("qa-0001"),
    )  # fmt: skip
    unanswerable = GoldenItem(
        id="qa-0002", lang="it", question="Q?", type="unanswerable", expected_provisions=[],
        origin="generated", status="approved", split=split_for("qa-0002"),
        notes=f"writer=w; judge=j; from=aia/art_2/par_1; {AUTO_NOTE}",
    )  # fmt: skip
    assert used_provisions([answerable, unanswerable]) == {
        ("en", "aia/art_1/par_1"),
        ("it", "aia/art_2/par_1"),
    }


def test_unanswerable_excludes_used_seeds():
    everything = {(p.lang, p.id) for p in corpus()}
    items = generate_unanswerable(
        corpus(), 4, fake_unanswerable(), fake_search(), WRITER, JUDGE, 7, exclude=everything
    )
    assert items == []


def test_unanswerable_validates():
    items = generate_unanswerable(corpus(), 6, fake_unanswerable(), fake_search(), WRITER, JUDGE, 7)
    assert validate_golden(items, {p.id for p in corpus()}) == []


def first_judge_after_last_writer(calls: list[tuple[str, str]]) -> bool:
    models = [m for m, _ in calls]
    return (
        JUDGE in models
        and WRITER in models
        and (
            max(i for i, m in enumerate(models) if m == WRITER)
            < min(i for i, m in enumerate(models) if m == JUDGE)
        )
    )


def test_answerable_calls_are_grouped_by_model():
    complete = fake_complete()
    generate(corpus(), 6, complete, WRITER, JUDGE, seed=7)
    assert first_judge_after_last_writer(complete.calls)  # one model swap, not one per item


def test_unanswerable_calls_are_grouped_by_model():
    complete = fake_unanswerable()
    generate_unanswerable(corpus(), 6, complete, fake_search(), WRITER, JUDGE, seed=7)
    assert first_judge_after_last_writer(complete.calls)


def test_litellm_complete_bounds_context_and_thinking(monkeypatch):
    import litellm

    from navigator.golden.generate import NUM_CTX, litellm_complete

    seen = {}

    class Msg:
        content = "ok"

    class Choice:
        message = Msg()

    class Response:
        choices = [Choice()]

    def fake_completion(**kwargs):
        seen.update(kwargs)
        return Response()

    monkeypatch.setattr(litellm, "completion", fake_completion)
    assert litellm_complete("ollama_chat/x", "hi") == "ok"
    assert NUM_CTX == 8192 and seen["num_ctx"] == 8192 and seen["think"] is False


def test_litellm_complete_passes_token_and_time_limits_only_when_given(monkeypatch):
    import litellm

    from navigator.golden.generate import litellm_complete

    seen = {}

    class Response:
        choices = [type("C", (), {"message": type("M", (), {"content": "ok"})()})()]

    def fake_completion(**kwargs):
        seen.clear()
        seen.update(kwargs)
        return Response()

    monkeypatch.setattr(litellm, "completion", fake_completion)
    litellm_complete("ollama_chat/x", "hi")
    assert "max_tokens" not in seen and "timeout" not in seen
    litellm_complete("ollama_chat/x", "hi", max_tokens=800, timeout=180)
    assert seen["max_tokens"] == 800 and seen["timeout"] == 180


def test_litellm_complete_temperature_defaults_to_0_3(monkeypatch):
    import litellm

    from navigator.golden.generate import litellm_complete

    seen = {}

    class Response:
        choices = [type("C", (), {"message": type("M", (), {"content": "ok"})()})()]

    def fake_completion(**kwargs):
        seen.clear()
        seen.update(kwargs)
        return Response()

    monkeypatch.setattr(litellm, "completion", fake_completion)
    litellm_complete("ollama_chat/x", "hi")
    assert seen["temperature"] == 0.3
    litellm_complete("ollama_chat/x", "hi", temperature=0.0)
    assert seen["temperature"] == 0.0


def test_cached_complete_reuses_replies_across_runs(tmp_path):
    from navigator.golden.generate import cached_complete

    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if prompt == "boom":
            raise TimeoutError("read timed out")
        return f"reply to {prompt}"

    path = tmp_path / "calls.jsonl"
    first = cached_complete(complete, path)
    assert first("m", "a") == "reply to a" and first("m", "a") == "reply to a"
    assert len(calls) == 1
    try:
        first("m", "boom")
    except TimeoutError:
        pass
    second = cached_complete(complete, path)  # a new run, after an interruption
    assert second("m", "a") == "reply to a" and second("other", "a") == "reply to a"
    assert calls[-1] == ("other", "a") and len(calls) == 3
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2  # failures are not kept


def test_cached_complete_asks_again_for_replies_it_should_not_keep(tmp_path):
    from navigator.golden.generate import cached_complete

    replies = iter(["not json", '{"ok": 1}'])
    calls = []

    def complete(model, prompt):
        calls.append(prompt)
        return next(replies)

    path = tmp_path / "calls.jsonl"
    usable = lambda reply: reply.startswith("{")  # noqa: E731
    assert cached_complete(complete, path, keep=usable)("m", "a") == "not json"
    rerun = cached_complete(complete, path, keep=usable)  # the bad reply is not reused
    assert rerun("m", "a") == '{"ok": 1}' and rerun("m", "a") == '{"ok": 1}'
    assert len(calls) == 2
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2  # both kept as a record


# --- golden v5: recital candidates ----------------------------------------------------


def test_generate_only_the_kinds_asked():
    items = generate(
        corpus(), 6, fake_complete(), WRITER, JUDGE, seed=7, kinds={"recital"}, id_prefix="rc"
    )
    assert len(items) == 6 and sum(i.lang == "en" for i in items) == 3
    assert all(
        i.type == "recital" and i.expected_provisions[0].startswith("aia/rct_") for i in items
    )
    assert [i.id for i in items] == [f"rc-{n:04d}" for n in range(1, 7)]
    assert all(i.split == "dev" for i in items)


def test_generate_refuses_an_unknown_kind():
    import pytest

    with pytest.raises(ValueError, match="kind"):
        generate(corpus(), 2, fake_complete(), WRITER, JUDGE, seed=7, kinds={"preamble"})


def test_next_number_counts_only_its_own_prefix():
    from navigator.golden.generate import next_number

    ids = ["qa-0007", "qa-0221", "tr-qa-0300", "mh-0158", "rc-0004"]
    assert next_number(ids, "qa") == 222
    assert next_number(ids, "rc") == 5
    assert next_number(ids, "xx") == 1


def test_used_in_any_language_takes_both_languages_and_acceptable_provisions():
    from navigator.golden.generate import used_in_any_language

    item = GoldenItem(
        id="qa-0077", lang="en", question="Why?", type="recital",
        expected_provisions=["aia/rct_176"], acceptable_provisions=["aia/rct_66"],
        origin="generated", status="approved", split=split_for("qa-0077"),
    )  # fmt: skip
    used = used_in_any_language([item])
    assert {("en", "aia/rct_176"), ("it", "aia/rct_176"), ("it", "aia/rct_66")} <= used
