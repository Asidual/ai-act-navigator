"""Contextual retrieval: a local model writes a short context for every chunk, situating it in
its article (or annex, or recital); the context is prepended to the chunk's embedded text in a
separate index (`{embedder}+ctx`) so the two can be compared on the golden set.

Contexts are generated once and committed (`corpus/contexts/<model-slug>.jsonl`), so rebuilding
the index costs nothing. Generation is resumable: ids already in the file are skipped.
"""

import json
import re
from collections.abc import Callable
from pathlib import Path

from navigator.corpus.chunk import Chunk
from navigator.corpus.model import Provision

PROMPT = Path(__file__).parents[1] / "golden" / "prompts" / "context.md"
LANGUAGE = {"en": "English", "it": "Italian"}
MAX_WORDS = 60
MAX_ARTICLE_CHARS = 12_000  # keeps the prompt within a local model's comfortable context

Complete = Callable[[str, str], str]


def article_key(chunk: Chunk) -> str:
    """'aia/art_5/par_1/pt_a' in English -> 'aia/art_5#en' (the top-level provision)."""
    return "/".join(chunk.provision_id.split("/")[:2]) + f"#{chunk.lang}"


def article_texts_from(provisions: list[Provision]) -> dict[str, str]:
    """Top-level provisions (articles, annexes, recitals) keyed like `article_key`."""
    out: dict[str, str] = {}
    for p in provisions:
        if p.parent_id is None:
            title = f"{p.title}\n" if p.title else ""
            out[f"{p.id}#{p.lang}"] = f"{title}{p.text}"
    return out


def _clean(answer: str) -> str:
    answer = re.sub(r"<think>.*?</think>", " ", answer, flags=re.DOTALL)
    words = answer.split()
    return " ".join(words[:MAX_WORDS])


def contextualize(
    chunks: list[Chunk],
    article_texts: dict[str, str],
    complete: Complete,
    model: str,
    done: dict[str, str] | None = None,
    on_result: Callable[[str, str], None] | None = None,
) -> dict[str, str]:
    """Chunk id -> one-line context (≤ 60 words) in the chunk's language.

    Ids in `done` are kept and not regenerated; `on_result` receives each new context as soon
    as it exists (the CLI appends it to the contexts file, so an interrupted run resumes)."""
    template = PROMPT.read_text(encoding="utf-8")
    result = dict(done or {})
    for chunk in chunks:
        if chunk.id in result:
            continue
        article = article_texts.get(article_key(chunk), chunk.text)[:MAX_ARTICLE_CHARS]
        prompt = template.format(language=LANGUAGE[chunk.lang], article=article, chunk=chunk.text)
        context = _clean(complete(model, prompt))
        if not context:
            continue
        result[chunk.id] = context
        if on_result:
            on_result(chunk.id, context)
    return result


def contexts_path(corpus_dir: Path, model: str) -> Path:
    """`ollama_chat/gemma4:26b` -> corpus/contexts/ollama_chat_gemma4-26b.jsonl"""
    slug = re.sub(r"[^A-Za-z0-9.-]+", "_", model.replace(":", "-"))
    return corpus_dir / "contexts" / f"{slug}.jsonl"


def load_contexts(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return {r["id"]: r["context"] for r in rows}


def append_context(path: Path, chunk_id: str, context: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"id": chunk_id, "context": context}, ensure_ascii=False) + "\n")
