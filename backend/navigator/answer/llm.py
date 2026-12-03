"""Streaming calls to the local answer model through LiteLLM (Ollama). No paid APIs."""

from collections.abc import Callable, Iterator

NUM_CTX = 8192  # 8 passages of <= ~400 tokens plus instructions fit comfortably


def ollama_stream(model: str) -> Callable[[str], Iterator[str]]:
    """`complete(prompt)` yielding text deltas; thinking off (see CLAUDE.md)."""

    def complete(prompt: str) -> Iterator[str]:
        import litellm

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
