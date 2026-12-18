from types import SimpleNamespace

import litellm

from navigator.answer import ollama
from navigator.answer.llm import ollama_stream
from navigator.answer.trace import ModelStart, Usage


def chunk(text):
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))])


def test_stream_yields_content_deltas_with_thinking_off(monkeypatch):
    seen = {}
    monkeypatch.setattr(ollama, "is_loaded", lambda model, base=None: None)

    def fake_completion(**kwargs):
        seen.update(kwargs)
        return iter([chunk("Deployers "), chunk(None), chunk("must [1].")])

    monkeypatch.setattr(litellm, "completion", fake_completion)
    out = list(ollama_stream("ollama_chat/gemma4:26b")("prompt"))
    assert [d for d in out if isinstance(d, str)] == ["Deployers ", "must [1]."]
    assert out[-1] == Usage(model="gemma4:26b", cold=None)  # no usage reported: never estimated
    assert seen["stream"] is True
    assert seen["think"] is False
    assert seen["temperature"] <= 0.3
    assert seen["messages"] == [{"role": "user", "content": "prompt"}]


def test_litellm_is_loaded_offline(monkeypatch):
    import os

    from navigator.answer.llm import load_litellm

    monkeypatch.delenv("LITELLM_LOCAL_MODEL_COST_MAP", raising=False)
    assert load_litellm() is litellm
    assert os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] == "True"


def test_usage_and_coldness_come_last(monkeypatch):
    usage = SimpleNamespace(prompt_tokens=3000, completion_tokens=120)
    parts = [chunk("A [1]."), SimpleNamespace(choices=[], usage=usage)]
    monkeypatch.setattr(litellm, "completion", lambda **kwargs: iter(parts))
    monkeypatch.setattr(ollama, "is_loaded", lambda model, base=None: False)
    out = list(ollama_stream("ollama_chat/gemma4:26b")("prompt"))
    assert out[1:] == ["A [1].", Usage(model="gemma4:26b", prompt_tokens=3000,
                                       completion_tokens=120, cold=True)]  # fmt: skip


def test_model_and_its_memory_state_come_first_before_the_request(monkeypatch):
    """The live view shows "loading the model" while Ollama loads it: it must know first."""
    requested = []

    def fake_completion(**kwargs):
        requested.append(1)
        return iter([chunk("A [1].")])

    monkeypatch.setattr(litellm, "completion", fake_completion)
    monkeypatch.setattr(ollama, "is_loaded", lambda model, base=None: False)
    stream = ollama_stream("ollama_chat/gemma4:26b")("prompt")
    assert next(stream) == ModelStart(model="gemma4:26b", loaded=False)
    assert requested == []  # announced before the request is sent
    assert next(stream) == "A [1]."


def test_model_state_is_unknown_on_another_address(monkeypatch):
    monkeypatch.setattr(litellm, "completion", lambda **kwargs: iter([]))
    out = list(ollama_stream("ollama_chat/gemma4:26b", api_base="http://127.0.0.1:9")("p"))
    assert out[0] == ModelStart(model="gemma4:26b", loaded=None)


def test_api_base_override_reaches_litellm(monkeypatch):
    seen = {}

    def fake_completion(**kwargs):
        seen.update(kwargs)
        return iter([])

    monkeypatch.setattr(litellm, "completion", fake_completion)
    list(ollama_stream("ollama_chat/gemma4:26b", api_base="http://127.0.0.1:9")("p"))
    assert seen["api_base"] == "http://127.0.0.1:9"


def test_keep_alive_reaches_litellm_only_when_set(monkeypatch):
    seen = []
    monkeypatch.setattr(ollama, "is_loaded", lambda model, base=None: True)
    monkeypatch.setattr(litellm, "completion", lambda **kwargs: seen.append(kwargs) or iter([]))
    list(ollama_stream("ollama_chat/gemma4:26b", keep_alive="30m")("p"))
    list(ollama_stream("ollama_chat/gemma4:26b")("p"))
    assert seen[0]["keep_alive"] == "30m" and "keep_alive" not in seen[1]


def test_model_state_is_checked_before_the_stream_starts(monkeypatch):
    """The graph starts its clock after `complete(prompt)` returns: the check must be done."""
    checked = []
    monkeypatch.setattr(ollama, "is_loaded", lambda model, base=None: checked.append(1) or True)
    monkeypatch.setattr(litellm, "completion", lambda **kwargs: iter([]))
    stream = ollama_stream("ollama_chat/gemma4:26b")("prompt")
    assert checked == [1]
    assert list(stream)[-1].cold is False
