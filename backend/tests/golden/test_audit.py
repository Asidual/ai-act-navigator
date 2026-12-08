import pytest

from navigator.golden.audit import AuditDecision, apply_audit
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
