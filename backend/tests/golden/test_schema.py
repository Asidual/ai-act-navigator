import pytest

from navigator.golden.review import apply_review
from navigator.golden.schema import (
    GoldenItem,
    golden_sha256,
    load_golden,
    mark_fast,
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
        split=split_for(gid), reference_answer="Article 5 lists them.",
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


def mixed(n: int) -> list[GoldenItem]:
    kinds = ["factual", "multi_hop", "unanswerable", "recital"]
    statuses = ["approved", "approved", "approved", "draft", "rejected"]
    out = []
    for i in range(1, n + 1):
        qtype = kinds[i % len(kinds)]
        provisions = [] if qtype == "unanswerable" else ["aia/art_5/par_1"]
        out.append(item(i, type=qtype, expected_provisions=provisions, status=statuses[i % 5]))
    return out


def eligible(i: GoldenItem) -> bool:
    return i.status == "approved" and i.type != "unanswerable" and i.split == "test"


def test_mark_fast_picks_n_test_answerable_approved():
    items = mixed(240)
    assert sum(eligible(i) for i in items) > 40
    marked = mark_fast(items)
    assert sum(i.fast for i in marked) == 40
    assert all(eligible(i) for i in marked if i.fast)
    assert [i.fast for i in mark_fast(items)] == [i.fast for i in marked]


def test_mark_fast_with_few_eligible():
    items = [i for i in mixed(240) if not eligible(i)] + [i for i in mixed(240) if eligible(i)][:5]
    items = [i.model_copy(update={"fast": True}) if not eligible(i) else i for i in items]
    marked = mark_fast(items)
    assert sum(i.fast for i in marked) == 5
    assert all(eligible(i) for i in marked if i.fast)


def test_approved_without_reference_answer():
    errors = validate_golden([item(1, reference_answer=None)], KNOWN)
    assert errors == ["qa-0001: approved item has no reference answer"]
    assert validate_golden([item(1, reference_answer=None, status="draft")], KNOWN) == []


def test_acceptable_provisions_are_checked_like_expected_ones():
    ok = item(1, acceptable_provisions=["aia/anx_III"])
    assert validate_golden([ok], KNOWN) == []
    errors = validate_golden(
        [item(2, acceptable_provisions=["aia/art_999"]),
         item(3, acceptable_provisions=["aia/art_5/par_1"]),
         item(4, type="unanswerable", expected_provisions=[], acceptable_provisions=["aia/art_5"],
              reference_answer="Not answered.")],
        KNOWN,
    )  # fmt: skip
    assert any("qa-0002" in e and "aia/art_999" in e for e in errors)
    assert any("qa-0003" in e and "both" in e for e in errors)
    assert any("qa-0004" in e and "acceptable" in e for e in errors)


def test_mh_ids_split_half_and_half():
    dev = sum(split_for(f"mh-{n:04d}") == "dev" for n in range(1, 401))
    assert 170 <= dev <= 230
    assert sum(split_for(f"qa-{n:04d}") == "dev" for n in range(1, 401)) < 150


def test_an_item_line_without_pair_still_loads():
    line = (
        '{"id":"qa-0001","lang":"en","question":"q","type":"factual",'
        '"expected_provisions":["aia/art_5"],"origin":"generated","status":"approved",'
        '"split":"test"}'
    )
    assert GoldenItem.model_validate_json(line).pair is None


def test_pair_only_on_multi_hop_items():
    errors = validate_golden([item(1, pair="xref")], KNOWN)
    assert any("pair on a factual item" in e for e in errors)


def test_an_approved_new_multi_hop_item_needs_two_provisions():
    one = item(1, type="multi_hop", pair="same_article")
    two = item(
        2, type="multi_hop", pair="xref", expected_provisions=["aia/art_5/par_1", "aia/anx_III"]
    )
    old = item(3, type="multi_hop")  # v2 kept a few with one provision after the audit
    assert any("needs two provisions" in e for e in validate_golden([one], KNOWN))
    assert validate_golden([two, old], KNOWN) == []


# Golden v4: translated items


def translation(source: GoldenItem, lang: str = "it", **kw) -> GoldenItem:
    fields = dict(
        id=f"tr-{source.id}", lang=lang, question="Quali pratiche sono vietate?",
        type=source.type, expected_provisions=list(source.expected_provisions),
        acceptable_provisions=list(source.acceptable_provisions), pair=source.pair,
        origin="translated", status="approved", split=split_for(f"tr-{source.id}"),
        reference_answer="L'articolo 5 le elenca.", translation_of=source.id,
    )  # fmt: skip
    fields.update(kw)
    return GoldenItem(**fields)


def test_translation_takes_the_split_of_its_source():
    for source in ("qa-0017", "mh-0065", "qa-0001", "qa-0002", "mh-0001"):
        assert split_for(f"tr-{source}") == split_for(source)


def test_older_items_parse_without_translation_of():
    line = (
        '{"id":"qa-0001","lang":"en","question":"q","type":"factual",'
        '"expected_provisions":["aia/art_5"],"origin":"generated","status":"approved",'
        '"split":"test"}'
    )
    assert GoldenItem.model_validate_json(line).translation_of is None


def test_validate_accepts_a_faithful_translation():
    src = item(1)
    assert validate_golden([src, translation(src)], KNOWN) == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"lang": "en"}, "same language as its source"),
        ({"expected_provisions": ["aia/art_5"]}, "labels differ from its source"),
        ({"acceptable_provisions": ["aia/anx_III"]}, "labels differ from its source"),
        ({"type": "multi_hop"}, "labels differ from its source"),
        ({"translation_of": "qa-0002"}, "id must be tr-qa-0002"),
    ],
)
def test_validate_flags_bad_translations(change, message):
    src = item(1)
    bad = translation(src).model_copy(update=change)
    assert any(message in e for e in validate_golden([src, item(2), bad], KNOWN))


def test_validate_flags_a_missing_source():
    errors = validate_golden([translation(item(1))], KNOWN)
    assert any("source qa-0001 not in the set" in e for e in errors)


def test_validate_flags_a_translation_without_its_source_id():
    bad = translation(item(1), translation_of=None)
    assert any("translation_of" in e for e in validate_golden([item(1), bad], KNOWN))


def test_validate_flags_translation_of_on_another_origin():
    bad = item(2, translation_of="qa-0001")
    errors = validate_golden([item(1), bad], KNOWN)
    assert any("translation_of on a hand item" in e for e in errors)


def test_recital_candidate_ids_are_always_dev():
    assert {split_for(f"rc-{i:04d}") for i in range(1, 101)} == {"dev"}
    assert split_for("qa-0077") == "test"  # the other prefixes keep their split
