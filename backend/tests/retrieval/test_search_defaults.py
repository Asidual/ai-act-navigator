import pytest

from navigator.config import Settings
from navigator.retrieval.expand import Expand, parse_expand


def test_parse_expand_reads_placement_and_top():
    assert parse_expand("pin:3") == Expand(placement="pin", top=3)
    assert parse_expand("rerank:5") == Expand(placement="rerank", top=5)


@pytest.mark.parametrize("value", [None, "", "off"])
def test_parse_expand_off(value):
    assert parse_expand(value) is None


@pytest.mark.parametrize("value", ["pin", "pin:x", "stack:3", "pin:0"])
def test_parse_expand_rejects_bad_values(value):
    with pytest.raises(ValueError):
        parse_expand(value)


def test_default_search_options_follow_references_in_english_only():
    settings = Settings()
    assert settings.search_options("en") == {"expand": Expand(placement="pin", top=3)}
    assert settings.search_options("it") == {}


def test_search_options_off_and_parent():
    assert Settings(search_expand=None).search_options("en") == {}
    assert Settings(search_expand=None, search_parent=True).search_options("en") == {"parent": True}
