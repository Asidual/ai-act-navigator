from navigator.retrieval.expand import Expand, added_chunks, like_below, pick_for_ref, pin

ROWS = [
    ("aia/art_5/par_1#en", "aia/art_5/par_1"),
    ("aia/art_6/par_1#en", "aia/art_6/par_1"),
    ("aia/art_6/par_2#en", "aia/art_6/par_2"),
    ("aia/art_6/par_2#en~2", "aia/art_6/par_2"),
    ("aia/art_60#en", "aia/art_60"),
]


def test_a_ref_to_a_point_resolves_to_its_paragraph_chunk():
    assert pick_for_ref("aia/art_5/par_1/pt_h", ROWS) == ["aia/art_5/par_1#en"]


def test_a_ref_to_an_article_resolves_to_its_chunks():
    assert pick_for_ref("aia/art_6", ROWS) == [
        "aia/art_6/par_1#en",
        "aia/art_6/par_2#en",
        "aia/art_6/par_2#en~2",
    ]


def test_a_ref_matches_on_path_segments_and_may_find_nothing():
    assert pick_for_ref("aia/art_6/par_2", ROWS) == ["aia/art_6/par_2#en", "aia/art_6/par_2#en~2"]
    assert pick_for_ref("aia/art_7", ROWS) == []


def test_like_patterns_escape_underscores():
    assert like_below("aia/art_6") == "aia/art\\_6/%"


def test_added_chunks_skip_excluded_sources_and_repeats_and_stop_at_the_cap():
    table = {"r1": ["c1", "c2"], "r2": ["c2", "c3"], "r3": ["s1", "c4"]}
    sources = [("s1", ["r1", "r2"]), ("s2", ["r3", "r1"])]
    out = added_chunks(sources, table.get, exclude={"c3"}, max_added=10)
    assert out == [("s1", "c1"), ("s1", "c2"), ("s2", "c4")]
    assert added_chunks(sources, table.get, exclude=set(), max_added=2) == [
        ("s1", "c1"),
        ("s1", "c2"),
    ]


def test_pin_places_each_reference_after_its_source():
    ranked = ["a", "b", "c", "d"]
    assert pin(ranked, {"a": "x", "b": "y", "c": "z"}, top=2, k=5) == ["a", "x", "b", "y", "c"]


def test_pin_does_not_duplicate_a_chunk_already_ranked():
    ranked = ["a", "b", "c", "d"]
    assert pin(ranked, {"a": "c", "b": "a"}, top=2, k=4) == ["a", "c", "b", "d"]


def test_expand_label_names_placement_and_top():
    assert Expand(top=3, placement="pin").label == "xpin3"
    assert Expand().label == "xrerank5"
