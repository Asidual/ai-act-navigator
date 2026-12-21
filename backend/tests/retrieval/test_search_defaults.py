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


def test_passages_and_recital_cap_default_to_todays_behaviour():
    settings = Settings()
    assert settings.answer_passages == 8
    assert settings.search_max_recitals is None
    assert "max_recitals" not in settings.search_options("en")


def test_recital_cap_goes_into_the_search_options_of_every_language():
    settings = Settings(search_max_recitals=2)
    assert settings.search_options("it") == {"max_recitals": 2}
    assert settings.search_options("en")["max_recitals"] == 2


@pytest.mark.parametrize("value", ["", "off", "None", "false"])
def test_recital_cap_off_values(monkeypatch, value):
    monkeypatch.setenv("SEARCH_MAX_RECITALS", value)
    assert Settings().search_max_recitals is None


def test_recital_cap_from_the_environment(monkeypatch):
    monkeypatch.setenv("SEARCH_MAX_RECITALS", "2")
    monkeypatch.setenv("ANSWER_PASSAGES", "12")
    settings = Settings()
    assert (settings.search_max_recitals, settings.answer_passages) == (2, 12)


@pytest.mark.parametrize("field", [{"answer_passages": 0}, {"search_max_recitals": -1}])
def test_passages_and_cap_reject_impossible_values(field):
    with pytest.raises(ValueError):
        Settings(**field)
