"""Interactive review of generated golden-set drafts."""

from navigator.golden.schema import GoldenItem

KEYS = {"a": "approved", "c": "contested", "r": "rejected"}


def apply_review(item: GoldenItem, key: str, question: str | None = None) -> GoldenItem:
    """a = approve, c = contested, r = reject, e = edit the question and approve, s = skip."""
    if key in KEYS:
        return item.model_copy(update={"status": KEYS[key]})
    if key == "e" and question:
        return item.model_copy(update={"question": question.strip(), "status": "approved"})
    return item
