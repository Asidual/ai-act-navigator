"""Golden set v2: the audit of every v1 item, applied as one decision per item.

Each v1 item was audited by two Claude Sonnet agents (one on the question and the
reference answer, one on the provisions that answer it); items where they disagreed, were
unsure or found a flaw were decided by Claude Opus. The decisions, with every auditor's
reason, are committed next to the set (`eval/golden/audit-v2.jsonl`); `apply_audit`
turns v1 into v2 from them, so the change is reproducible and reviewable item by item.
The audit is by models, not by a person.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from navigator.golden.generate import ABSTAIN
from navigator.golden.schema import GoldenItem
from navigator.retrieval.compose import is_recital


class AuditDecision(BaseModel):
    id: str
    status: Literal["approved", "rejected"]  # rejected: the question itself is flawed
    type: Literal["factual", "multi_hop", "unanswerable", "recital"]
    expected_provisions: list[str]
    acceptable_provisions: list[str] = Field(default_factory=list)
    reference_answer: str | None = None  # None: keep v1's (or the fixed statement)
    question: str | None = None  # a corrected question (golden v4 translations); None: keep
    decided_by: Literal["sonnet", "opus"]
    changes: list[str] = Field(default_factory=list)  # what differs from v1, for the notes
    note: str = ""
    reviews: dict = Field(default_factory=dict)  # every auditor's output, kept for review


def load_audit(path: Path) -> dict[str, AuditDecision]:
    out: dict[str, AuditDecision] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = AuditDecision.model_validate_json(line)
            if d.id in out:
                raise ValueError(f"two audit decisions for {d.id}")
            out[d.id] = d
    return out


def apply_audit(
    items: list[GoldenItem], decisions: dict[str, AuditDecision], version: str = "v2"
) -> list[GoldenItem]:
    if missing := [i.id for i in items if i.id not in decisions]:
        raise ValueError(f"no audit decision for {', '.join(missing)}")
    out = []
    for item in items:
        d = decisions[item.id]
        if d.type == "unanswerable":
            reference = ABSTAIN[item.lang]
        else:
            reference = d.reference_answer or item.reference_answer
        what = ", ".join(d.changes) if d.changes else "no change"
        audited = f"audit {version} by Claude agents ({d.decided_by}): {what}"
        out.append(
            item.model_copy(
                update={
                    "question": d.question or item.question,
                    "status": d.status,
                    "type": d.type,
                    "expected_provisions": d.expected_provisions,
                    "acceptable_provisions": d.acceptable_provisions,
                    "reference_answer": reference,
                    "notes": f"{item.notes}; {audited}",
                }
            )
        )
    return out


def add_audited(
    items: list[GoldenItem],
    candidates: list[GoldenItem],
    decisions: dict[str, AuditDecision],
    version: str = "v3",
) -> list[GoldenItem]:
    """The set with the audited candidates appended (golden v3: new multi-hop items; v4:
    translations of `dev` items; v5: recital items).

    A decision on an item already in the set fixes that item (golden v5: `tr-mh-0116`);
    the other items are left as they are. An approved multi-hop candidate must still need
    two provisions: one a single provision answers is rejected by the audit, not retyped.
    An approved recital candidate stays a recital item, answered by recitals: one an
    article answers is rejected, and so is one that shares a provision with a `test` item
    (it would ask `dev` what `test` asks). An approved translation keeps its labels, which are its
    source's: the audit checks the wording, not the provisions."""
    present = {i.id for i in items}
    if clash := [c.id for c in candidates if c.id in present]:
        raise ValueError(f"already in the set: {', '.join(clash)}")
    if extra := sorted(set(decisions) - {c.id for c in candidates} - present):
        raise ValueError(f"audit decisions for ids that are not a candidate: {', '.join(extra)}")
    by_id = {c.id: c for c in candidates}
    in_test = {
        p for i in items if i.split == "test" and i.status == "approved"
        for p in i.expected_provisions + i.acceptable_provisions
    }  # fmt: skip
    for d in decisions.values():
        if d.status != "approved":
            continue
        c = by_id.get(d.id)
        if c is None:  # a fix of an item already in the set
            continue
        if c.origin == "translated":
            same = (d.type, d.expected_provisions, d.acceptable_provisions) == (
                c.type, c.expected_provisions, c.acceptable_provisions)  # fmt: skip
            if not same:
                raise ValueError(f"{d.id}: a translation keeps its source's labels")
        elif c.type == "recital":
            recitals = d.expected_provisions and all(map(is_recital, d.expected_provisions))
            if d.type != "recital" or not recitals:
                raise ValueError(f"{d.id}: an approved recital candidate keeps a recital")
            if shared := sorted(set(d.expected_provisions + d.acceptable_provisions) & in_test):
                raise ValueError(f"{d.id}: shares {', '.join(shared)} with test items")
        elif d.type != "multi_hop" or len(d.expected_provisions) < 2:
            raise ValueError(f"{d.id}: an approved candidate needs two provisions, multi-hop")
    fixed = [
        apply_audit([i], {i.id: decisions[i.id]}, version)[0] if i.id in decisions else i
        for i in items
    ]
    return fixed + apply_audit(candidates, decisions, version)
