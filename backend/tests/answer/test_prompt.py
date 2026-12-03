from navigator.answer.prompt import build_prompt
from navigator.retrieval.search import Hit


def hit(n: int, pid: str) -> Hit:
    return Hit(chunk_id=f"{pid}#en", provision_id=pid, heading=f"AI Act › heading {n}",
               text=f"text {n}", score=1.0, rank=n, relevance=0.9)  # fmt: skip


def test_prompt_numbers_passages_and_marks_recitals():
    hits = [hit(n, f"aia/art_{n}/par_1") for n in range(1, 8)] + [hit(8, "aia/rct_96")]
    prompt = build_prompt("Who must do a FRIA?", "en", hits)
    assert "[1] AI Act › heading 1" in prompt
    assert "[8] AI Act › heading 8 (recital, not binding)" in prompt
    assert "NO_ANSWER" in prompt
    assert "English" in prompt
    assert "Who must do a FRIA?" in prompt


def test_prompt_language_italian():
    assert "Italian" in build_prompt("Chi?", "it", [hit(1, "aia/art_1/par_1")])


def test_prompt_uses_the_indexed_passage_with_the_lead_in():
    h = hit(1, "aia/art_27/par_1/pt_f").model_copy(
        update={
            "heading": "AI Act › Article 27 › paragraph 1 › point (f)",
            "text": "the measures to be taken",
            "passage": "AI Act › Article 27 › paragraph 1 › point (f)\n"
            "Deployers shall perform an assessment consisting of:\nthe measures to be taken",
        }
    )
    prompt = build_prompt("Who?", "en", [h])
    assert "Deployers shall perform an assessment consisting of:" in prompt
    assert prompt.count("AI Act › Article 27 › paragraph 1 › point (f)") == 1


def test_prompt_prefers_binding_provisions():
    prompt = build_prompt("Who?", "en", [hit(1, "aia/art_1/par_1")])
    assert "binding provisions" in prompt.lower()


def test_prompt_shows_chosen_passages_with_original_numbers_and_the_missing_part():
    hits = [hit(n, f"aia/art_{n}/par_1") for n in range(1, 9)]
    prompt = build_prompt("Who?", "en", hits, numbers=[2, 5], missing="the deadline")
    assert "[2] AI Act › heading 2" in prompt and "[5] AI Act › heading 5" in prompt
    assert "[1] AI Act" not in prompt
    assert "the deadline" in prompt
