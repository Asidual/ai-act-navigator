"""Streaming calls to the local answer model through LiteLLM (Ollama). No paid APIs."""

import os
from collections.abc import Callable, Iterator

NUM_CTX = 8192  # 8 passages of <= ~400 tokens plus instructions fit comfortably


def load_litellm():
    """Import LiteLLM without its start-up download of the model price map (a network call
    a local, offline project must not make), once, outside any timed call (~4 s)."""
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    import litellm

    return litellm


def ollama_stream(model: str) -> Callable[[str], Iterator[str]]:
    """`complete(prompt)` yielding text deltas; thinking off (see CLAUDE.md)."""
    litellm = load_litellm()

    def complete(prompt: str) -> Iterator[str]:
        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            num_ctx=NUM_CTX,
            think=False,
            stream=True,
        )
        for part in response:
            text = part.choices[0].delta.content
            if text:
                yield text

    return complete
