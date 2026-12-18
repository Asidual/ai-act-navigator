import httpx
import pytest

from navigator.answer import ollama
from navigator.answer.faults import FAKE_PASSAGE, check_faults, with_bad_citation
from navigator.answer.trace import ModelStart, Usage


def model(*answers: str):
    state = {"n": 0}

    def complete(prompt: str):
        text = answers[state["n"]]
        state["n"] += 1
        yield from (text[i : i + 3] for i in range(0, len(text), 3))
        yield Usage(model="m", prompt_tokens=10, completion_tokens=5)

    return complete


def test_bad_citation_is_added_to_the_first_draft_only():
    complete = with_bad_citation(model("A [1].", "B [2]."))
    first = list(complete("p"))
    second = list(complete("p"))
    text1 = "".join(d for d in first if isinstance(d, str))
    text2 = "".join(d for d in second if isinstance(d, str))
    assert text1 == f"A [1]. [{FAKE_PASSAGE}]"
    assert text2 == "B [2]."
    assert isinstance(first[-1], Usage)  # usage still comes last


def test_bad_citation_passes_the_model_announcement_first():
    def announcing(prompt: str):
        yield ModelStart(model="m", loaded=False)
        yield "A [1]."
        yield Usage(model="m")

    out = list(with_bad_citation(announcing)("p"))
    assert out[0] == ModelStart(model="m", loaded=False)
    assert "".join(d for d in out if isinstance(d, str)) == f"A [1]. [{FAKE_PASSAGE}]"
    assert isinstance(out[-1], Usage)


def test_bad_citation_leaves_an_abstention_alone():
    complete = with_bad_citation(model("NO_ANSWER"))
    assert "".join(d for d in complete("p") if isinstance(d, str)) == "NO_ANSWER"


def test_faults_need_demo_mode_and_known_names():
    check_faults([], enabled=False)
    check_faults(["bad_citation"], enabled=True)
    with pytest.raises(ValueError, match="demo mode"):
        check_faults(["bad_citation"], enabled=False)
    with pytest.raises(ValueError, match="unknown"):
        check_faults(["melt_cpu"], enabled=True)


def test_ollama_name():
    assert ollama.ollama_name("ollama_chat/gemma4:26b") == "gemma4:26b"
    assert ollama.ollama_name("gemma4:26b") == "gemma4:26b"


def test_loaded_models_is_none_when_ollama_does_not_answer(monkeypatch):
    class Refusing:
        def get(self, *args, **kwargs):
            raise httpx.ConnectError("refused")

    monkeypatch.setattr(ollama, "_http", lambda: Refusing())
    assert ollama.loaded_models() is None
    assert ollama.is_loaded("ollama_chat/gemma4:26b") is None


def test_is_loaded_reads_the_ps_list(monkeypatch):
    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return {"models": [{"name": "gemma4:26b"}]}

    monkeypatch.setattr(
        ollama, "_http", lambda: type("C", (), {"get": lambda s, *a, **k: Reply()})()
    )
    assert ollama.is_loaded("ollama_chat/gemma4:26b") is True
    assert ollama.is_loaded("ollama_chat/qwen3:30b") is False


def test_ollama_is_reached_on_ipv4():
    # localhost tries ::1 first on Windows and Ollama listens on IPv4 only (~1 s per call)
    assert ollama.DEFAULT_BASE == "http://127.0.0.1:11434"
