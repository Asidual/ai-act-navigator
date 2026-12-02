from navigator.corpus.chunk import build_chunks
from navigator.corpus.contextualize import (
    MAX_WORDS,
    article_key,
    article_texts_from,
    contextualize,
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
        chunks, articles, complete, "m", done=done, on_result=lambda i, c: saved.append((i, c))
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
