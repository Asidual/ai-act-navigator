from types import SimpleNamespace

import litellm

from navigator.answer.llm import ollama_stream


def chunk(text):
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))])


def test_stream_yields_content_deltas_with_thinking_off(monkeypatch):
    seen = {}

    def fake_completion(**kwargs):
        seen.update(kwargs)
        return iter([chunk("Deployers "), chunk(None), chunk("must [1].")])

    monkeypatch.setattr(litellm, "completion", fake_completion)
    out = list(ollama_stream("ollama_chat/gemma4:26b")("prompt"))
    assert out == ["Deployers ", "must [1]."]
    assert seen["stream"] is True
    assert seen["think"] is False
    assert seen["temperature"] <= 0.3
    assert seen["messages"] == [{"role": "user", "content": "prompt"}]
