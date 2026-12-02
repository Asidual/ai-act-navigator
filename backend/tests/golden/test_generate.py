import json

from navigator.corpus.model import Provision
from navigator.golden.generate import generate

WRITER, JUDGE = "writer-model", "judge-model"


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
    judge_answer = judge_answer or {"answerable": True, "natural": True, "self_contained": True}
    calls: list[tuple[str, str]] = []

    def complete(model: str, prompt: str) -> str:
        calls.append((model, prompt))
        if model == WRITER:
            return writer_answer or 'Sure. {"question": "What does it require?"}'
        return judge_answer if isinstance(judge_answer, str) else json.dumps(judge_answer)

    complete.calls = calls
    return complete


def test_language_balance():
    items = generate(corpus(), 10, fake_complete(), WRITER, JUDGE, seed=7)
    assert len(items) == 10
    assert sum(i.lang == "en" for i in items) == 5
    assert all(i.origin == "generated" and i.status == "draft" for i in items)


def test_judge_rejection_drops_item():
    complete = fake_complete({"answerable": False, "natural": True, "self_contained": True})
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
