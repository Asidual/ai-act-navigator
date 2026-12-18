"""Streaming calls to the local answer model through LiteLLM (Ollama). No paid APIs."""

import os
from collections.abc import Callable, Iterator

from navigator.answer.trace import ModelStart, Usage

NUM_CTX = 8192  # 8 passages of <= ~400 tokens plus instructions fit comfortably


def load_litellm():
    """Import LiteLLM without its start-up download of the model price map (a network call
    a local, offline project must not make), once, outside any timed call (~4 s)."""
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    import litellm

    return litellm


def ollama_stream(
    model: str, api_base: str | None = None, keep_alive: str | None = None
) -> Callable[[str], Iterator[str | Usage | ModelStart]]:
    """`complete(prompt)` yielding one `ModelStart` (the model, and whether it was in memory)
    before the request is sent, then text deltas, then one `Usage` (tokens as Ollama reports
    them, and whether the model had to be loaded first); thinking off (see CLAUDE.md).
    `api_base` overrides the Ollama address (the demo's `model_down` fault); `keep_alive`
    tells Ollama how long to keep the model loaded after the call (e.g. "30m")."""
    from navigator.answer.ollama import is_loaded

    litellm = load_litellm()
    name = model.split("/", 1)[-1]

    def complete(prompt: str) -> Iterator[str | Usage | ModelStart]:
        # Checked here, when the caller asks for the stream and before it starts its clock,
        # so the check is never counted as model time.
        loaded = is_loaded(model, api_base) if api_base is None else None
        return _stream(prompt, loaded)

    def _stream(prompt: str, loaded: bool | None) -> Iterator[str | Usage | ModelStart]:
        yield ModelStart(model=name, loaded=loaded)
        extra = {"api_base": api_base} if api_base else {}
        if keep_alive:
            extra["keep_alive"] = keep_alive
        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            num_ctx=NUM_CTX,
            think=False,
            stream=True,
            stream_options={"include_usage": True},
            **extra,
        )
        usage = None
        for part in response:
            if getattr(part, "usage", None):
                usage = part.usage
            if not part.choices:
                continue
            text = part.choices[0].delta.content
            if text:
                yield text
        yield Usage(
            model=name,
            prompt_tokens=getattr(usage, "prompt_tokens", None),
            completion_tokens=getattr(usage, "completion_tokens", None),
            cold=None if loaded is None else not loaded,
        )

    return complete
