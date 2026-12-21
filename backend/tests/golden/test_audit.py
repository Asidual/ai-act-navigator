import pytest

from navigator.golden.audit import AuditDecision, add_audited, apply_audit
from navigator.golden.generate import ABSTAIN
from navigator.golden.schema import GoldenItem, split_for


def golden(i=1, type="factual", expected=("aia/art_5/par_1",), lang="en"):
    gid = f"qa-{i:04d}"
    return GoldenItem(
        id=gid, lang=lang, question="Which practices are prohibited?", type=type,
        expected_provisions=list(expected), origin="generated", status="approved",
        split=split_for(gid),
        reference_answer=ABSTAIN[lang] if type == "unanswerable" else "Art 5.",
        notes="writer=gemma4; auto-approved by the judge; not reviewed by a person",
    )  # fmt: skip


def decision(i=1, **kw):
    fields = dict(id=f"qa-{i:04d}", status="approved", type="factual",
                  expected_provisions=["aia/art_5/par_1"], acceptable_provisions=[],
                  reference_answer=None, decided_by="sonnet", changes=[], note="")  # fmt: skip
    fields.update(kw)
    return AuditDecision(**fields)


def test_audit_changes_the_labels_and_says_so_in_the_notes():
    d = decision(expected_provisions=["aia/art_5/par_1/pt_a"],
                 acceptable_provisions=["aia/rct_29"], reference_answer="Fixed.",
                 decided_by="opus", changes=["expected", "acceptable", "reference"])  # fmt: skip
    [new] = apply_audit([golden()], {d.id: d})
    assert new.expected_provisions == ["aia/art_5/par_1/pt_a"]
    assert new.acceptable_provisions == ["aia/rct_29"]
    assert new.reference_answer == "Fixed."
    assert new.question == "Which practices are prohibited?" and new.split == golden().split
    assert "audit v2 by Claude agents (opus): expected, acceptable, reference" in new.notes
    assert "writer=gemma4" in new.notes


def test_an_unchanged_item_keeps_its_reference_and_notes_the_audit():
    [new] = apply_audit([golden()], {"qa-0001": decision()})
    assert new.reference_answer == "Art 5." and new.expected_provisions == ["aia/art_5/par_1"]
    assert "audit v2 by Claude agents (sonnet): no change" in new.notes


def test_a_flawed_question_is_kept_as_rejected():
    [new] = apply_audit([golden()], {"qa-0001": decision(status="rejected", changes=["rejected"])})
    assert new.status == "rejected"


def test_an_answered_unanswerable_question_becomes_answerable():
    d = decision(type="factual", expected_provisions=["aia/anx_V"], reference_answer="Annex V.",
                 changes=["type"])  # fmt: skip
    [new] = apply_audit([golden(type="unanswerable", expected=())], {d.id: d})
    assert new.type == "factual" and new.expected_provisions == ["aia/anx_V"]
    assert new.reference_answer == "Annex V."


def test_an_unanswered_question_gets_the_fixed_statement():
    d = decision(type="unanswerable", expected_provisions=[], changes=["type"])
    [new] = apply_audit([golden(lang="it")], {d.id: d})
    assert new.type == "unanswerable" and new.reference_answer == ABSTAIN["it"]


def test_every_item_needs_a_decision():
    with pytest.raises(ValueError, match="qa-0002"):
        apply_audit([golden(1), golden(2)], {"qa-0001": decision()})


def test_load_audit_reads_one_decision_per_line(tmp_path):
    from navigator.golden.audit import load_audit

    path = tmp_path / "audit.jsonl"
    path.write_text(decision(1).model_dump_json() + "\n" + decision(2).model_dump_json() + "\n")
    assert list(load_audit(path)) == ["qa-0001", "qa-0002"]


def test_load_audit_refuses_a_repeated_id(tmp_path):
    from navigator.golden.audit import load_audit

    path = tmp_path / "audit.jsonl"
    path.write_text(decision(1).model_dump_json() + "\n" + decision(1).model_dump_json() + "\n")
    with pytest.raises(ValueError, match="qa-0001"):
        load_audit(path)


def candidate(i=1, pair="same_article"):
    gid = f"mh-{i:04d}"
    return GoldenItem(
        id=gid, lang="en", question="What applies to both?", type="multi_hop",
        expected_provisions=["aia/art_5/par_1", "aia/art_5/par_2"], origin="generated",
        status="draft", split=split_for(gid), reference_answer="Both.", pair=pair,
        notes="writer=qwen3; judge=gemma4; pair=same_article; candidate for golden v3",
    )  # fmt: skip


def mh_decision(i=1, **kw):
    fields = dict(id=f"mh-{i:04d}", type="multi_hop",
                  expected_provisions=["aia/art_5/par_1", "aia/art_5/par_2"])  # fmt: skip
    fields.update(kw)
    return decision(**fields)


def test_v2_notes_are_unchanged_by_the_version_argument():
    (out,) = apply_audit([golden()], {"qa-0001": decision()})
    assert out.notes.endswith("; audit v2 by Claude agents (sonnet): no change")


def test_added_candidates_keep_their_pair_and_get_the_v3_note():
    items = add_audited([golden()], [candidate()], {"mh-0001": mh_decision()})
    assert [i.id for i in items] == ["qa-0001", "mh-0001"]
    assert items[0] == golden()
    assert items[1].pair == "same_article" and items[1].status == "approved"
    assert items[1].notes.endswith("; audit v3 by Claude agents (sonnet): no change")


def test_a_rejected_candidate_is_kept_as_rejected():
    d = mh_decision(status="rejected", type="factual", expected_provisions=["aia/art_5/par_1"])
    items = add_audited([], [candidate()], {"mh-0001": d})
    assert items[0].status == "rejected"


def test_an_approved_candidate_must_stay_multi_hop_with_two_provisions():
    one = mh_decision(expected_provisions=["aia/art_5/par_1"])
    with pytest.raises(ValueError, match="two provisions"):
        add_audited([], [candidate()], {"mh-0001": one})
    retyped = mh_decision(type="factual")
    with pytest.raises(ValueError, match="two provisions"):
        add_audited([], [candidate()], {"mh-0001": retyped})


def test_add_refuses_an_id_already_in_the_set():
    with pytest.raises(ValueError, match="already in the set"):
        add_audited([candidate()], [candidate()], {"mh-0001": mh_decision()})


def test_add_needs_a_decision_per_candidate_and_no_other():
    with pytest.raises(ValueError, match="no audit decision"):
        add_audited([], [candidate(1), candidate(2)], {"mh-0001": mh_decision()})
    with pytest.raises(ValueError, match="not a candidate"):
        add_audited([], [candidate(1)], {"mh-0001": mh_decision(), "mh-0009": mh_decision(9)})


# Golden v4: translated candidates


def tr_candidate(source=None):
    src = source or golden()
    tid = f"tr-{src.id}"
    return GoldenItem(
        id=tid, lang="it", question="Quali pratiche sono vietate?", type=src.type,
        expected_provisions=list(src.expected_provisions), origin="translated",
        status="draft", split=split_for(tid), reference_answer="L'articolo 5.",
        translation_of=src.id, notes="translated by m from qa-0001",
    )  # fmt: skip


def tr_decision(cand, **kw):
    fields = dict(id=cand.id, status="approved", type=cand.type,
                  expected_provisions=list(cand.expected_provisions),
                  acceptable_provisions=list(cand.acceptable_provisions),
                  decided_by="sonnet")  # fmt: skip
    fields.update(kw)
    return AuditDecision(**fields)


def test_a_corrected_question_replaces_the_question():
    d = decision(question="Which practices does the Act ban?", changes=["question"])
    [new] = apply_audit([golden()], {d.id: d}, "v4")
    assert new.question == "Which practices does the Act ban?"
    assert "audit v4 by Claude agents (sonnet): question" in new.notes


def test_without_a_corrected_question_the_question_stays():
    [new] = apply_audit([golden()], {"qa-0001": decision()}, "v4")
    assert new.question == golden().question


def test_a_translated_factual_candidate_is_added():
    cand = tr_candidate()
    items = add_audited([golden()], [cand], {cand.id: tr_decision(cand)}, "v4")
    assert [i.id for i in items] == ["qa-0001", "tr-qa-0001"]
    assert items[-1].status == "approved" and items[-1].translation_of == "qa-0001"
    assert "audit v4 by Claude agents (sonnet)" in items[-1].notes


def test_a_translated_candidate_cannot_change_its_labels():
    cand = tr_candidate()
    for change in ({"expected_provisions": ["aia/art_6"]}, {"type": "recital"},
                   {"acceptable_provisions": ["aia/rct_29"]}):  # fmt: skip
        with pytest.raises(ValueError, match="keeps its source's labels"):
            add_audited([golden()], [cand], {cand.id: tr_decision(cand, **change)}, "v4")


def test_a_rejected_translation_may_differ_and_is_kept_as_rejected():
    cand = tr_candidate()
    d = tr_decision(cand, status="rejected", changes=["rejected"])
    [_, new] = add_audited([golden()], [cand], {cand.id: d}, "v4")
    assert new.status == "rejected"


# Golden v5: recital candidates, and fixes of items already in the set


def rc_candidate(i=1):
    gid = f"rc-{i:04d}"
    return GoldenItem(
        id=gid, lang="it", question="Perché servono regole comuni?", type="recital",
        expected_provisions=["aia/rct_3"], origin="generated", status="approved",
        split=split_for(gid), reference_answer="Per evitare la frammentazione.",
        notes="writer=gemma4; judge=qwen3; auto-approved by the judge; not reviewed by a person",
    )  # fmt: skip


def rc_decision(i=1, **kw):
    fields = dict(id=f"rc-{i:04d}", type="recital", expected_provisions=["aia/rct_3"])
    fields.update(kw)
    return decision(**fields)


def test_a_recital_candidate_is_added_as_a_dev_recital_item():
    items = add_audited([golden()], [rc_candidate()], {"rc-0001": rc_decision()}, "v5")
    assert items[0] == golden()
    assert (items[1].type, items[1].split, items[1].status) == ("recital", "dev", "approved")
    assert items[1].notes.endswith("; audit v5 by Claude agents (sonnet): no change")


def test_an_approved_recital_candidate_must_keep_a_recital():
    retyped = rc_decision(type="factual", expected_provisions=["aia/art_5/par_1"])
    with pytest.raises(ValueError, match="recital"):
        add_audited([], [rc_candidate()], {"rc-0001": retyped})
    article = rc_decision(expected_provisions=["aia/art_5/par_1"])
    with pytest.raises(ValueError, match="recital"):
        add_audited([], [rc_candidate()], {"rc-0001": article})
    rejected = rc_decision(status="rejected", type="factual", expected_provisions=["aia/art_5"])
    assert add_audited([], [rc_candidate()], {"rc-0001": rejected})[0].status == "rejected"


def test_a_decision_on_an_item_of_the_set_fixes_it_and_nothing_else():
    fix = decision(2, reference_answer="Fixed.", decided_by="opus", changes=["reference"])
    decisions = {"qa-0002": fix, "rc-0001": rc_decision()}
    items = add_audited([golden(1), golden(2)], [rc_candidate()], decisions, "v5")
    assert [i.id for i in items] == ["qa-0001", "qa-0002", "rc-0001"]
    assert items[0] == golden(1)
    assert items[1].reference_answer == "Fixed."
    assert items[1].notes.endswith("; audit v5 by Claude agents (opus): reference")


def test_an_approved_recital_candidate_shares_no_provision_with_test():
    test_id = next(n for n in range(1, 200) if split_for(f"qa-{n:04d}") == "test")
    dev_id = next(n for n in range(1, 200) if split_for(f"qa-{n:04d}") == "dev")
    shared = rc_decision(acceptable_provisions=["aia/art_5/par_1"])
    with pytest.raises(ValueError, match="test"):
        add_audited([golden(test_id)], [rc_candidate()], {"rc-0001": shared}, "v5")
    items = add_audited([golden(dev_id)], [rc_candidate()], {"rc-0001": shared}, "v5")
    assert items[-1].acceptable_provisions == ["aia/art_5/par_1"]
