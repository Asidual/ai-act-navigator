"""Contextual retrieval: a local model writes a short context for every chunk, situating it in
its article (or annex, or recital); the context is prepended to the chunk's embedded text in a
separate index (`{embedder}+ctx`) so the two can be compared on the golden set.

Contexts are generated once and committed (`corpus/contexts/<model-slug>.jsonl`), so rebuilding
the index costs nothing. Each row records the sha256 of the chunk text it was written for: a
context whose chunk text changed (new chunker, new corpus version) is ignored and regenerated.
Generation is resumable: chunks with an up-to-date context are skipped.
"""

import hashlib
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
HEAD_CHARS = 1_500  # start of a long article kept in the window (title, scope, lead-in)
GAP = "\n[...]\n"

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


def article_window(
    article: str, chunk_text: str, cap: int = MAX_ARTICLE_CHARS, head: int = HEAD_CHARS
) -> str:
    """The article as the model sees it: whole when it fits in `cap` characters; otherwise its
    head plus a window around the chunk, so the passage is never cut away (Art. 3 has ~18k
    characters of definitions)."""
    if len(article) <= cap:
        return article
    # first line: intro chunks join non-contiguous pieces of their article's own text
    pos = article.find(chunk_text.strip().split("\n", 1)[0][:120])
    if pos == -1 or pos + len(chunk_text) <= cap:
        return article[:cap]
    budget = cap - head
    start = max(head, pos - budget // 4)  # some text before the passage, most after it
    end = min(len(article), start + budget)
    start = max(head, end - budget)
    return article[:head] + GAP + article[start:end]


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
    on_result: Callable[[Chunk, str], None] | None = None,
) -> dict[str, str]:
    """Chunk id -> one-line context (≤ 60 words) in the chunk's language.

    Ids in `done` are kept and not regenerated; `on_result` receives each new context as soon
    as it exists (the CLI appends it to the contexts file, so an interrupted run resumes)."""
    template = PROMPT.read_text(encoding="utf-8")
    result = dict(done or {})
    for chunk in chunks:
        if chunk.id in result:
            continue
        article = article_window(article_texts.get(article_key(chunk), chunk.text), chunk.text)
        prompt = template.format(language=LANGUAGE[chunk.lang], article=article, chunk=chunk.text)
        context = _clean(complete(model, prompt))
        if not context:
            continue
        result[chunk.id] = context
        if on_result:
            on_result(chunk, context)
    return result


def contexts_path(corpus_dir: Path, model: str) -> Path:
    """`ollama_chat/gemma4:26b` -> corpus/contexts/ollama_chat_gemma4-26b.jsonl"""
    slug = re.sub(r"[^A-Za-z0-9.-]+", "_", model.replace(":", "-"))
    return corpus_dir / "contexts" / f"{slug}.jsonl"


def text_sha256(chunk: Chunk) -> str:
    return hashlib.sha256(chunk.text.encode("utf-8")).hexdigest()


def load_contexts(path: Path, chunks: list[Chunk]) -> dict[str, str]:
    """Contexts still valid for `chunks`: same id and same text hash. A later row for the same
    id replaces an earlier one; rows without a hash (older format) count as stale."""
    if not path.exists():
        return {}
    current = {c.id: text_sha256(c) for c in chunks}
    out: dict[str, str] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("sha256") and current.get(row["id"]) == row["sha256"]:
                out[row["id"]] = row["context"]
            else:
                out.pop(row["id"], None)
    return out


def append_context(path: Path, chunk: Chunk, context: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"id": chunk.id, "sha256": text_sha256(chunk), "context": context}
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
