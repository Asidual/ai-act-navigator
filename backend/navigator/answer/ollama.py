"""Small calls to the local Ollama server: which models are loaded, loading or unloading one.

Used by the demo trace (cold start), the API's start-up preload and the `cold_model` fault.
Never raises: Ollama may be down, and the answer path reports that on its own.
"""

import os

import httpx

# 127.0.0.1, not localhost: on Windows localhost tries IPv6 (::1) first and Ollama listens on
# IPv4 only, which cost ~1 s per request.
DEFAULT_BASE = "http://127.0.0.1:11434"
TIMEOUT_S = 1.0
_client: httpx.Client | None = None


def _http() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(timeout=TIMEOUT_S)
    return _client


def ollama_base() -> str:
    return os.environ.get("OLLAMA_API_BASE", DEFAULT_BASE).rstrip("/")


def ollama_name(model: str) -> str:
    """LiteLLM name -> Ollama name: `ollama_chat/gemma4:26b` -> `gemma4:26b`."""
    return model.split("/", 1)[1] if model.startswith(("ollama_chat/", "ollama/")) else model


def loaded_models(base: str | None = None) -> list[str] | None:
    """Names of the models Ollama holds in memory now; None if Ollama does not answer."""
    try:
        response = _http().get(f"{base or ollama_base()}/api/ps")
        response.raise_for_status()
        return [m.get("name", "") for m in response.json().get("models", [])]
    except (httpx.HTTPError, ValueError):
        return None


def is_loaded(model: str, base: str | None = None) -> bool | None:
    names = loaded_models(base)
    return None if names is None else ollama_name(model) in names


def load(
    model: str,
    keep_alive: str | None = None,
    options: dict | None = None,
    base: str | None = None,
) -> bool:
    """Ask Ollama to load `model` now (a request with no prompt) and keep it for `keep_alive`;
    True if it did. Loading a large model takes tens of seconds. `options` must match the
    later calls' (`num_ctx` above all): a model loaded with another context size is loaded
    again by the first real call."""
    body: dict = {"model": ollama_name(model)}
    if keep_alive:
        body["keep_alive"] = keep_alive
    if options:
        body["options"] = options
    try:
        response = _http().post(f"{base or ollama_base()}/api/generate", json=body, timeout=300.0)
        return response.status_code == 200
    except httpx.HTTPError:
        return False


def unload(model: str, base: str | None = None) -> bool:
    """Ask Ollama to drop `model` from memory now (`keep_alive: 0`); True if it accepted."""
    try:
        response = _http().post(
            f"{base or ollama_base()}/api/generate",
            json={"model": ollama_name(model), "keep_alive": 0},
            timeout=30.0,
        )
        return response.status_code == 200
    except httpx.HTTPError:
        return False
