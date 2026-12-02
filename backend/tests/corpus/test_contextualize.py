import json

from navigator.corpus.chunk import build_chunks
from navigator.corpus.contextualize import (
    MAX_WORDS,
    append_context,
    article_key,
    article_texts_from,
    article_window,
    contextualize,
    load_contexts,
)
from tests.corpus.test_chunk import article_with_paragraph

PAR = "aia/art_5/par_1#en"


def test_context_prepended_to_embed_text():
    provisions = article_with_paragraph("short text;")
    plain = build_chunks(provisions)
    ctx = build_chunks(provisions, contexts={PAR: "Lists the AI practices banned in the EU."})
    (chunk,) = ctx
    assert chunk.embed_text == "Lists the AI practices banned in the EU.\n" + plain[0].embed_text
    assert chunk.text == plain[0].text and chunk.heading == plain[0].heading


def test_chunks_without_context_are_unchanged():
    provisions = article_with_paragraph("short text;")
    assert build_chunks(provisions, contexts={"other#en": "x"}) == build_chunks(provisions)


def fake(answer: str = "Context sentence."):
    calls: list[tuple[str, str]] = []

    def complete(model: str, prompt: str) -> str:
        calls.append((model, prompt))
        return answer

    complete.calls = calls
    return complete


def chunks_and_articles():
    provisions = article_with_paragraph("word " * 400)  # splits into point chunks
    return build_chunks(provisions, max_tokens=350), article_texts_from(provisions)


def test_resume_skips_done_ids():
    chunks, articles = chunks_and_articles()
    done = {chunks[0].id: "already there"}
    saved: list[tuple[str, str]] = []
    complete = fake()
    result = contextualize(
        chunks, articles, complete, "m", done=done, on_result=lambda ch, c: saved.append((ch.id, c))
    )
    assert len(complete.calls) == len(chunks) - 1
    assert result[chunks[0].id] == "already there"
    assert [i for i, _ in saved] == [c.id for c in chunks[1:]]


def test_overlong_context_truncated_to_60_words():
    chunks, articles = chunks_and_articles()
    result = contextualize(chunks[:1], articles, fake("word " * 100), "m")
    assert MAX_WORDS == 60
    assert len(result[chunks[0].id].split()) == 60


def test_context_is_one_line_without_thinking():
    chunks, articles = chunks_and_articles()
    answer = "<think>reasoning</think>\nFirst sentence.\n\nSecond sentence."
    result = contextualize(chunks[:1], articles, fake(answer), "m")
    assert result[chunks[0].id] == "First sentence. Second sentence."


def test_prompt_has_article_chunk_and_language():
    provisions = article_with_paragraph("testo breve;", lang="it")
    chunks = build_chunks(provisions)
    complete = fake()
    contextualize(chunks, article_texts_from(provisions), complete, "m")
    (_, prompt), *_ = complete.calls
    assert "Italian" in prompt
    assert "Pratiche di IA vietate" in prompt  # the article (with its title)
    assert chunks[0].text in prompt
    assert article_key(chunks[0]) == "aia/art_5#it"


def test_empty_answer_is_not_saved():
    chunks, articles = chunks_and_articles()
    assert contextualize(chunks[:1], articles, fake("   "), "m") == {}


def test_long_article_window_keeps_head_and_chunk():
    article = "TITLE Definitions\n" + "".join(f"({n}) definition {n} text; " for n in range(1, 800))
    chunk_text = "(700) definition 700 text;"
    window = article_window(article, chunk_text, cap=2000, head=300)
    assert window.startswith("TITLE Definitions")
    assert chunk_text in window
    assert "\n[...]\n" in window
    assert len(window) <= 2000 + len("\n[...]\n")


def test_short_article_or_early_chunk_is_unchanged():
    assert article_window("short article", "short", cap=2000, head=300) == "short article"
    article = "A" * 100 + " target passage " + "B" * 5000
    assert article_window(article, "target passage", cap=2000, head=300) == article[:2000]


def test_contexts_file_records_text_hash_and_drops_stale(tmp_path):
    chunks, _ = chunks_and_articles()
    path = tmp_path / "ctx.jsonl"
    append_context(path, chunks[0], "first")
    append_context(path, chunks[1], "second")
    append_context(path, chunks[1], "second, regenerated")  # a later line wins
    both = {chunks[0].id: "first", chunks[1].id: "second, regenerated"}
    assert load_contexts(path, chunks) == both
    changed = [chunks[0].model_copy(update={"text": "new text"}), chunks[1]]
    assert load_contexts(path, changed) == {chunks[1].id: "second, regenerated"}


def test_rows_without_hash_are_stale(tmp_path):
    chunks, _ = chunks_and_articles()
    path = tmp_path / "ctx.jsonl"
    row = json.dumps({"id": chunks[0].id, "context": "old format"})
    path.write_text(row + "\n", encoding="utf-8")
    assert load_contexts(path, chunks) == {}
