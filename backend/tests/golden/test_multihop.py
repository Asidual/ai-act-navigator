import json
import random

from navigator.corpus.model import Provision
from navigator.golden.multihop import generate_multihop, paragraph_of, plan_pairs
from navigator.golden.schema import split_for, validate_golden

WRITER, JUDGE = "writer-model", "judge-model"
OK = {
    "answerable": True,
    "natural": True,
    "self_contained": True,
    "answer_supported": True,
    "needs_both": True,
}


def prov(pid, level="paragraph", refs=None, lead_in=None, lang="en", kind="article"):
    return Provision(
        id=pid, parent_id=None, act="aia", kind=kind, level=level, lang=lang, version="v",
        binding=True, text=f"Text of {pid} that is long enough to ask a question about. " * 2,
        lead_in=lead_in, sources=["32024R1689"], cross_refs=refs or [],
    )  # fmt: skip


def corpus():
    out = []
    for i in (1, 2, 3):  # xref: art_i/par_1 -> art_1i/par_1
        out += [prov(f"aia/art_{i}/par_1", refs=[f"aia/art_1{i}/par_1"])]
        out += [prov(f"aia/art_1{i}/par_1")]
    for i in (20, 21, 22):  # same_article: two paragraphs, no references
        out += [prov(f"aia/art_{i}/par_1"), prov(f"aia/art_{i}/par_2")]
    for i in range(30, 36):  # same_section: one paragraph each, all in cpt_X
        out += [prov(f"aia/art_{i}/par_1")]
    out += [prov(f"aia/art_{i}/par_1", lang="it") for i in range(40, 46)]
    return out


GROUPS = {f"aia/art_{i}": "cpt_X" for i in range(30, 36)}


def fake_complete(judge: dict | None = None):
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if model == WRITER:
            return '{"question": "What applies?", "answer": "Both rules apply."}'
        return json.dumps(judge or OK)

    complete.calls = calls
    return complete


def test_pairs_are_english_and_of_three_kinds_in_quota():
    pairs = plan_pairs(corpus(), GROUPS, 9, random.Random(1), set())
    kinds = [k for k, _, _ in pairs]
    assert sorted(kinds) == ["same_article"] * 3 + ["same_section"] * 3 + ["xref"] * 3
    assert all(a.lang == b.lang == "en" for _, a, b in pairs)
    ids = [p.id for _, a, b in pairs for p in (a, b)]
    assert len(ids) == len(set(ids))


def test_no_pair_lies_in_one_paragraph():
    ps = [
        prov("aia/art_5/par_1/pt_a", level="point", refs=["aia/art_5/par_1/pt_b"]),
        prov("aia/art_5/par_1/pt_b", level="point"),
        prov("aia/art_5/par_1", refs=["aia/art_5/par_1/pt_a"]),
    ]
    assert plan_pairs(ps, {"aia/art_5": "cpt_II"}, 9, random.Random(1), set()) == []
    assert paragraph_of("aia/art_5/par_1/pt_a") == "aia/art_5/par_1"


def test_same_article_pairs_do_not_refer_to_each_other():
    ps = [prov("aia/art_7/par_1", refs=["aia/art_7/par_2"]), prov("aia/art_7/par_2")]
    pairs = plan_pairs(ps, {}, 3, random.Random(1), set())
    assert [k for k, _, _ in pairs] == ["xref"]


def test_same_section_pairs_do_not_refer_to_each_other():
    ps = [prov("aia/art_8/par_1", refs=["aia/art_9/par_1"]), prov("aia/art_9/par_1")]
    groups = {"aia/art_8": "cpt_III.sct_2", "aia/art_9": "cpt_III.sct_2"}
    pairs = plan_pairs(ps, groups, 3, random.Random(1), set())
    assert [k for k, _, _ in pairs] == ["xref"]


def test_chosen_kinds_share_the_quota():
    pairs = plan_pairs(corpus(), GROUPS, 6, random.Random(1), set(), ("xref", "same_article"))
    assert sorted(k for k, _, _ in pairs) == ["same_article"] * 3 + ["xref"] * 3


def test_a_kind_short_of_candidates_yields_fewer_pairs():
    pairs = plan_pairs(corpus(), {}, 9, random.Random(1), set())
    assert sorted(k for k, _, _ in pairs) == ["same_article"] * 3 + ["xref"] * 3


def test_excluded_provisions_are_not_paired():
    exclude = {("en", f"aia/art_{i}/par_1") for i in (1, 2, 3)}
    pairs = plan_pairs(corpus(), GROUPS, 9, random.Random(1), exclude)
    assert "xref" not in [k for k, _, _ in pairs]


def test_point_texts_carry_their_lead_in():
    ps = [
        prov("aia/art_5/par_1/pt_a", level="point", refs=["aia/art_6/par_1"],
             lead_in="The following practices shall be prohibited:"),
        prov("aia/art_6/par_1"),
    ]  # fmt: skip
    complete = fake_complete()
    generate_multihop(ps, {}, 3, complete, WRITER, JUDGE, seed=1)
    assert "The following practices shall be prohibited:" in complete.calls[0][1]


def test_judge_must_confirm_needs_both():
    judge = {**OK, "needs_both": False}
    assert generate_multihop(corpus(), GROUPS, 9, fake_complete(judge), WRITER, JUDGE, 1) == []


def test_kept_items_are_drafts_with_mh_ids_pair_and_their_split():
    items = generate_multihop(corpus(), GROUPS, 9, fake_complete(), WRITER, JUDGE, seed=1)
    assert [i.id for i in items] == [f"mh-{n:04d}" for n in range(1, 10)]
    assert all(i.status == "draft" and i.type == "multi_hop" and i.pair for i in items)
    assert all(i.split == split_for(i.id) and len(i.expected_provisions) == 2 for i in items)
    assert all(f"pair={i.pair}" in i.notes for i in items)
    ids = {p.id for p in corpus()}
    assert validate_golden(items, ids) == []


def test_ids_start_after_the_given_one():
    items = generate_multihop(corpus(), GROUPS, 3, fake_complete(), WRITER, JUDGE, 1, start_id=7)
    assert items[0].id == "mh-0007"


def test_writer_calls_come_before_judge_calls():
    complete = fake_complete()
    generate_multihop(corpus(), GROUPS, 9, complete, WRITER, JUDGE, seed=1)
    models = [m for m, _ in complete.calls]
    assert models == sorted(models, key=lambda m: m != WRITER)
    assert "needs_both" in complete.calls[-1][1]


def test_a_failed_model_call_drops_only_its_pair():
    inner = fake_complete()
    failed = []

    def complete(model, prompt):
        if model == WRITER and not failed:
            failed.append(prompt)
            raise TimeoutError("read timed out")
        return inner(model, prompt)

    items = generate_multihop(corpus(), GROUPS, 9, complete, WRITER, JUDGE, seed=1)
    assert len(failed) == 1 and len(items) == 8
