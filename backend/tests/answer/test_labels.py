import pytest

from navigator.answer.labels import citation_label, is_binding


@pytest.mark.parametrize(
    ("pid", "label"),
    [
        ("aia/art_27/par_1/pt_f", "Art. 27(1)(f)"),
        ("aia/art_3/pt_39", "Art. 3(39)"),
        ("aia/art_5", "Art. 5"),
        ("aia/anx_III/pt_5/pt_b", "Annex III, point 5(b)"),
        ("aia/anx_I/sec_A/pt_1", "Annex I, Section A, point 1"),
        ("aia/rct_96", "Recital 96"),
        ("aiomni/rct_19", "Digital Omnibus on AI, Recital 19"),
    ],
)
def test_labels_en(pid, label):
    assert citation_label(pid, "en") == label


@pytest.mark.parametrize(
    ("pid", "label"),
    [
        ("aia/art_27/par_1/pt_f", "Art. 27, par. 1, lett. f)"),
        ("aia/art_3/pt_39", "Art. 3, punto 39"),
        ("aia/anx_III/pt_5/pt_b", "Allegato III, punto 5, lett. b)"),
        ("aia/rct_96", "Considerando 96"),
        ("aiomni/rct_19", "Omnibus digitale sull'IA, considerando 19"),
    ],
)
def test_labels_it(pid, label):
    assert citation_label(pid, "it") == label


def test_only_recitals_are_not_binding():
    assert is_binding("aia/art_27/par_1") is True
    assert is_binding("aia/rct_96") is False
    assert is_binding("aiomni/rct_19") is False


def test_italian_inserted_letters_use_bis_and_ter():
    assert citation_label("aia/art_5/par_1/pt_ba", "it") == "Art. 5, par. 1, lett. b-bis)"
    assert citation_label("aia/art_5/par_1/pt_bb", "it") == "Art. 5, par. 1, lett. b-ter)"
    assert citation_label("aia/art_5/par_1/pt_ba", "en") == "Art. 5(1)(ba)"


def test_roman_numerals_are_not_inserted_letters():
    assert citation_label("aia/art_13/par_3/pt_b/pt_ii", "it") == "Art. 13, par. 3, lett. b), ii)"
    assert citation_label("aia/art_13/par_3/pt_b/pt_ii", "en") == "Art. 13(3)(b)(ii)"
