from navigator.golden.review import apply_review
from navigator.golden.schema import (
    GoldenItem,
    golden_sha256,
    load_golden,
    save_golden,
    split_for,
    validate_golden,
)

KNOWN = {"aia/art_5", "aia/art_5/par_1", "aia/art_5/par_1/pt_a", "aia/anx_III"}


def item(i: int = 1, **kw) -> GoldenItem:
    gid = kw.pop("id", f"qa-{i:04d}")
    fields = dict(
        id=gid, lang="en", question="Which AI practices are prohibited?", type="factual",
        expected_provisions=["aia/art_5/par_1"], origin="hand", status="approved",
        split=split_for(gid),
    )  # fmt: skip
    fields.update(kw)
    return GoldenItem(**fields)


def test_valid_items_have_no_errors():
    assert validate_golden([item(1), item(2)], KNOWN) == []


def test_duplicate_id():
    errors = validate_golden([item(1), item(1)], KNOWN)
    assert any("duplicate" in e for e in errors)


def test_unknown_provision():
    errors = validate_golden([item(1, expected_provisions=["aia/art_999"])], KNOWN)
    assert any("aia/art_999" in e for e in errors)


def test_wrong_split():
    good = item(1)
    bad = good.model_copy(update={"split": "dev" if good.split == "test" else "test"})
    assert any("split" in e for e in validate_golden([bad], KNOWN))


def test_unanswerable_with_provisions():
    errors = validate_golden([item(1, type="unanswerable")], KNOWN)
    assert any("unanswerable" in e for e in errors)


def test_answerable_without_provisions():
    errors = validate_golden([item(1, expected_provisions=[])], KNOWN)
    assert any("no expected provisions" in e for e in errors)


def test_split_is_deterministic():
    splits = {split_for(f"qa-{i:04d}") for i in range(200)}
    assert splits == {"dev", "test"}
    assert split_for("qa-0001") == split_for("qa-0001")
    dev_share = sum(split_for(f"qa-{i:04d}") == "dev" for i in range(1000)) / 1000
    assert 0.25 < dev_share < 0.35


def test_save_load_roundtrip_and_hash(tmp_path):
    path = tmp_path / "qa.jsonl"
    save_golden(path, [item(1), item(2, lang="it")])
    assert load_golden(path) == [item(1), item(2, lang="it")]
    assert b"\r\n" not in path.read_bytes()
    assert len(golden_sha256(path)) == 64


def test_apply_review_keys():
    draft = item(1, origin="generated", status="draft")
    assert apply_review(draft, "a").status == "approved"
    assert apply_review(draft, "c").status == "contested"
    assert apply_review(draft, "r").status == "rejected"
    edited = apply_review(draft, "e", question="Which practices does Article 5 prohibit?")
    assert edited.status == "approved" and edited.question.startswith("Which practices")
    assert apply_review(draft, "s") == draft
