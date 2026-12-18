"""Load at start-up what the first question would otherwise wait for."""

import logging
import time

# uvicorn's own logger, so the lines appear next to its start-up messages
log = logging.getLogger("uvicorn.error")


def preload() -> dict:
    """The search (embedder, reranker, database pool, one warm-up call each) and LiteLLM,
    then the answer model in Ollama with the answers' context size, kept for
    `answer_keep_alive`. Runs in a background thread: the API
    answers meanwhile, and a question that arrives first waits on the same lock instead of
    loading twice. Never raises: a failure is logged and the first request reports it."""
    from navigator.answer import ollama
    from navigator.answer.llm import NUM_CTX, load_litellm
    from navigator.api import routes_search
    from navigator.config import get_settings

    done: dict = {}
    start = time.perf_counter()
    try:
        retriever = routes_search.get_retriever(False)
        retriever.embedder.embed_query("warm-up")
        if retriever.reranker is not None:
            retriever.reranker.score("warm-up", ["warm-up"])
        load_litellm()  # its import takes seconds; the first answer would pay for it
        done["search_s"] = round(time.perf_counter() - start, 1)
        log.info(
            "preload: embedder, reranker, database and LiteLLM ready in %.1f s", done["search_s"]
        )
    except Exception as exc:  # noqa: BLE001 - logged; the first request reports it
        log.warning("preload: search not loaded (%s)", exc)
    settings = get_settings()
    if settings.answer_model.startswith(("ollama_chat/", "ollama/")):
        start = time.perf_counter()
        done["answer_model"] = ollama.load(
            settings.answer_model, settings.answer_keep_alive, options={"num_ctx": NUM_CTX}
        )
        if done["answer_model"]:
            log.info(
                "preload: %s loaded in Ollama in %.1f s (kept %s)",
                ollama.ollama_name(settings.answer_model),
                time.perf_counter() - start,
                settings.answer_keep_alive or "Ollama's default",
            )
        else:
            log.warning("preload: %s not loaded (is Ollama running?)", settings.answer_model)
    return done
