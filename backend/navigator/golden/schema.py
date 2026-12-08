"""Golden-set items for retrieval and answer evaluation (`eval/golden/qa.jsonl`)."""

import hashlib
import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

AUTO_NOTE = "auto-approved by the judge; not reviewed by a person"


PairKind = Literal["xref", "same_article", "same_section"]


def split_for(item_id: str) -> Literal["dev", "test"]:
    """Deterministic dev/test split from the item id: 30/70, or 50/50 for the multi-hop
    items of golden v3 (ids `mh-...`), so that `dev` has enough of them to tune on."""
    share = 5 if item_id.startswith("mh-") else 3
    return "dev" if int(hashlib.sha256(item_id.encode()).hexdigest(), 16) % 10 < share else "test"


class GoldenItem(BaseModel):
    id: str  # "qa-0001"
    lang: Literal["en", "it"]
    question: str
    type: Literal["factual", "multi_hop", "unanswerable", "recital"]
    expected_provisions: list[str]  # empty iff type == "unanswerable"
    # Provisions that also answer the question (or a needed part): citing them counts as
    # right for citation precision; recall counts the expected ones only.
    acceptable_provisions: list[str] = Field(default_factory=list)
    reference_answer: str | None = None  # filled in milestone 1b
    origin: Literal["hand", "generated"]
    status: Literal["draft", "approved", "contested", "rejected"]
    split: Literal["dev", "test"]
    fast: bool = False  # member of the CI fast subset
    notes: str = ""
    # Multi-hop items of golden v3: how the two provisions were paired (None for older items)
    pair: PairKind | None = None


def load_golden(path: Path) -> list[GoldenItem]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [GoldenItem.model_validate_json(line) for line in f if line.strip()]


def save_golden(path: Path, items: list[GoldenItem]) -> None:
    """Atomic write, one JSON object per line, LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for item in items:
            f.write(item.model_dump_json() + "\n")
    os.replace(tmp, path)


def mark_fast(items: list[GoldenItem], n: int = 40) -> list[GoldenItem]:
    """Mark the CI fast subset: `n` approved answerable `test` items, chosen by id hash."""

    def eligible(i: GoldenItem) -> bool:
        return i.status == "approved" and i.type != "unanswerable" and i.split == "test"

    ids = [i.id for i in items if eligible(i)]
    ranked = sorted(ids, key=lambda x: hashlib.sha256(x.encode()).hexdigest())
    chosen = set(ranked[:n])
    return [i.model_copy(update={"fast": i.id in chosen}) for i in items]


def golden_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_golden(items: list[GoldenItem], provision_ids: set[str]) -> list[str]:
    """Human-readable problems; an empty list means the set is consistent with the corpus."""
    errors: list[str] = []
    seen: set[str] = set()
    for item in items:
        if item.id in seen:
            errors.append(f"{item.id}: duplicate id")
        seen.add(item.id)
        if item.split != split_for(item.id):
            errors.append(f"{item.id}: split is {item.split}, expected {split_for(item.id)}")
        if item.type == "unanswerable" and item.expected_provisions:
            errors.append(f"{item.id}: unanswerable item lists expected provisions")
        if item.type != "unanswerable" and not item.expected_provisions:
            errors.append(f"{item.id}: answerable item has no expected provisions")
        if item.status == "approved" and not (item.reference_answer or "").strip():
            errors.append(f"{item.id}: approved item has no reference answer")
        for pid in item.expected_provisions + item.acceptable_provisions:
            if pid not in provision_ids:
                errors.append(f"{item.id}: unknown provision {pid}")
        for pid in set(item.expected_provisions) & set(item.acceptable_provisions):
            errors.append(f"{item.id}: {pid} is both expected and acceptable")
        if item.pair and item.type != "multi_hop":
            errors.append(f"{item.id}: pair on a {item.type} item")
        if item.pair and item.status == "approved" and len(item.expected_provisions) < 2:
            errors.append(f"{item.id}: multi-hop item needs two provisions")
        if item.type == "unanswerable" and item.acceptable_provisions:
            errors.append(f"{item.id}: unanswerable item lists acceptable provisions")
    return errors
