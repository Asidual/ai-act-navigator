# Synthetic Golden Set Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Local models write the whole golden set (questions, reference answers, unanswerable
items) with no human in the loop, the set is frozen and labelled synthetic, and Langfuse is
removed from the near-term plan.

**Architecture:** Extend `navigator/golden/generate.py` (writer + blind judge) with reference
answers and a second generator for unanswerable items whose judge checks our own hybrid search
results. Judge-passed items are stored `approved` with a fixed note. `golden freeze` marks the
CI fast subset and records that the set is synthetic; the eval report repeats it.

**Tech Stack:** Python 3.13, uv, typer, pydantic, LiteLLM → Ollama (`gemma4:26b` writer,
`qwen3:30b` judge), embedded Postgres via pgembed, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-02-synthetic-golden-set-design.md` (amends
`docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md` §9, §10, §12).

## Global Constraints

- Zero cost: local models only, no paid APIs.
- No Docker on the author's machine; DB is `DATABASE_URL=embedded`.
- Repository content in English; files written with LF.
- Commits only with the author's OK; Conventional Commits, scope `golden` / `eval` / none for docs.
- Every reported number must say the golden set is synthetic and not reviewed by a person.
- Unanswerable questions must not be about GDPR, NIS2 or Italian Law 132/2025.
- Golden generation and `corpus contextualize` never run at the same time (both use Ollama).

## Review Focus

- Writer returns a question but no answer (or an empty one) → item dropped, not stored without a reference answer. Test in Task 1.
- Judge JSON lacks `answer_supported` → item dropped (missing key ≠ true). Test in Task 1.
- Search returns no passages for an unanswerable question → judge still runs on "(no passages)" and the item can be kept. Test in Task 2.
- Re-running `golden generate` → provisions already used (as expected provision or as seed of an unanswerable item) are not sampled again. Test in Task 2.
- Fewer than 40 eligible test items at freeze → all of them are marked fast, no crash. Test in Task 3.

---

### Task 1: Reference answers and auto-approval in the answerable generator

**Files:**
- Modify: `backend/navigator/golden/schema.py`, `backend/navigator/golden/generate.py`,
  `backend/navigator/golden/prompts/writer.md`, `backend/navigator/golden/prompts/judge.md`
- Test: `backend/tests/golden/test_generate.py`

**Interfaces:**
- Produces in `schema.py`: `AUTO_NOTE = "auto-approved by the judge; not reviewed by a person"`.
- Produces in `generate.py`:
  `generate(provisions, n, complete, writer, judge, seed, start_id=1, approve=True, exclude: set[tuple[str, str]] | None = None) -> list[GoldenItem]`
  — `exclude` holds `(lang, provision_id)` pairs never used as the main sampled provision.
  Items get `reference_answer`, `status="approved"` if `approve` else `"draft"`, and
  `notes=f"writer={writer}; judge={judge}"` plus `f"; {AUTO_NOTE}"` when approved.

- [ ] **Step 1: Update tests.** `fake_complete` writer default becomes
  `'Sure. {"question": "What does it require?", "answer": "It requires X."}'`; judge default adds
  `"answer_supported": True`. Change `test_language_balance` to assert
  `status == "approved"`, `reference_answer == "It requires X."` and `AUTO_NOTE in notes`. Add:
  - `test_draft_mode_keeps_drafts`: `approve=False` → all `status == "draft"`, `AUTO_NOTE not in notes`.
  - `test_missing_answer_drops_item`: writer `'{"question": "Q?"}'` and writer `'{"question": "Q?", "answer": "  "}'` → `[]`.
  - `test_unsupported_answer_drops_item`: judge with `"answer_supported": False` → `[]`; judge without the key → `[]`.
  - `test_judge_sees_answer`: every judge prompt contains `"It requires X."`.
  - `test_exclude_skips_provisions`: excluding every `("en", id)` and `("it", id)` of `corpus()` → `[]`.
- [ ] **Step 2: Run** `uv run pytest tests/golden/test_generate.py -v` — new tests FAIL.
- [ ] **Step 3: Implement.** Writer prompt asks for `{"question": "...", "answer": "..."}`, the
  answer 2–4 sentences in `{language}`, only from the provision text, no article numbers needed.
  Judge prompt gets an `{answer}` slot and a fourth check `answer_supported` (the answer is
  correct and fully supported by the texts); judge template keeps never seeing the writer prompt.
  Filter `exclude` inside `_candidates`.
- [ ] **Step 4: Run** `uv run pytest tests/golden -v` and `uv run ruff check . && uv run ruff format --check .` — PASS.
- [ ] **Step 5: Commit** (author's OK) `feat(golden): reference answers and judge auto-approval`.

### Task 2: Unanswerable items

**Files:**
- Modify: `backend/navigator/golden/generate.py`
- Create: `backend/navigator/golden/prompts/unanswerable_writer.md`, `backend/navigator/golden/prompts/unanswerable_judge.md`
- Test: `backend/tests/golden/test_generate.py`

**Interfaces:**
- Consumes: `AUTO_NOTE`, `_candidates`, `_sample`, `_json_object` from Task 1.
- Produces in `generate.py`:
  - `Search = Callable[[str, str], list[str]]` — `(question, lang) -> passage texts`.
  - `ABSTAIN = {"en": "The AI Act texts in the corpus do not answer this question.", "it": "I testi dell'AI Act nel corpus non rispondono a questa domanda."}`
  - `generate_unanswerable(provisions, n, complete, search, writer, judge, seed, start_id=1, approve=True, exclude=None) -> list[GoldenItem]`
    — half en / half it; seeds sampled from articles and annexes only; items have
    `type="unanswerable"`, `expected_provisions=[]`, `reference_answer=ABSTAIN[lang]`,
    `notes=f"writer={writer}; judge={judge}; from={seed_id}"` (+ `; {AUTO_NOTE}` when approved).
  - `used_provisions(items: list[GoldenItem]) -> set[tuple[str, str]]` — `(lang, id)` from
    `expected_provisions` and from the `from=` field of `notes`.

- [ ] **Step 1: Write tests** (fake writer returns `{"question": "Q?"}`, fake judge returns
  `{"answered": false, "natural": true, "self_contained": true}`, fake search records calls):
  - `test_unanswerable_items_shape`: n=6 → 6 items, 3 en / 3 it, `type == "unanswerable"`,
    `expected_provisions == []`, `reference_answer == ABSTAIN[lang]`, notes contain `from=`.
  - `test_unanswerable_judge_sees_search_passages`: search returns `["PASSAGE-A"]`; every judge prompt contains `PASSAGE-A`; search called with `(question, lang)`.
  - `test_unanswerable_rejected_when_answered`: judge `"answered": true` → `[]`; judge missing `answered` → `[]`.
  - `test_unanswerable_with_no_passages`: search returns `[]` → items kept, judge prompt contains `(no passages)`.
  - `test_used_provisions_reads_expected_and_seed`: an answerable item with `expected_provisions=["aia/art_1/par_1"]` and an unanswerable one with `notes="...; from=aia/art_2/par_1; ..."` → `{("en","aia/art_1/par_1"), ("it","aia/art_2/par_1")}` (langs as given).
  - `test_unanswerable_validates`: output passes `validate_golden(items, ids)` with no errors.
- [ ] **Step 2: Run** `uv run pytest tests/golden/test_generate.py -v` — new tests FAIL.
- [ ] **Step 3: Implement.** Writer prompt: given the provision, write ONE question in
  `{language}` that a company could plausibly ask on this topic but that this text and the AI
  Act do not settle (a figure, procedure, deadline, national detail or case the text is silent
  on); not about GDPR, NIS2, Italian law or other laws; no article numbers; JSON
  `{"question": "..."}`. Judge prompt: question + numbered passages (or `(no passages)`); JSON
  `{"answered": true|false, "natural": ..., "self_contained": ...}`; keep only
  `answered is False` and the other two `True`.
- [ ] **Step 4: Run** `uv run pytest tests/golden -v` and ruff — PASS.
- [ ] **Step 5: Commit** (author's OK) `feat(golden): generate unanswerable items checked against search`.

### Task 3: CLI, validation, freeze with fast subset, synthetic label in the report

**Files:**
- Modify: `backend/navigator/golden/cli.py`, `backend/navigator/golden/schema.py`, `backend/navigator/eval/report.py`
- Test: `backend/tests/golden/test_schema.py`, `backend/tests/eval/test_report.py`

**Interfaces:**
- Consumes: `generate`, `generate_unanswerable`, `used_provisions`, `Search`, `AUTO_NOTE`.
- Produces:
  - `schema.mark_fast(items: list[GoldenItem], n: int = 40) -> list[GoldenItem]` — eligible =
    `approved`, not `unanswerable`, `split == "test"`; ranked by `sha256(id)`; first `n` get
    `fast=True`, every other item `fast=False`.
  - `validate_golden` also reports `"{id}: approved item has no reference answer"`.
  - `FROZEN.json` gains `"human_reviewed": bool` (false if any approved item's notes contain
    `AUTO_NOTE`) and `"by_origin"`.
  - `report.SYNTHETIC_NOTE = "Golden set: synthetic — questions, answers and judgments by local models, not reviewed by a person."`;
    `render_report(runs, notes, synthetic: bool = False)`; `write_report` reads
    `results_dir.parent / "golden" / "FROZEN.json"` and passes `synthetic = not human_reviewed`.

- [ ] **Step 1: Write tests:**
  - `test_mark_fast_picks_n_test_answerable_approved`: 120 mixed items → exactly 40 fast, all eligible; deterministic across two calls.
  - `test_mark_fast_with_few_eligible`: 5 eligible → 5 fast, no error.
  - `test_approved_without_reference_answer`: error string as above; drafts without it → no error.
  - `test_report_says_synthetic`: `render_report({}, "", synthetic=True)` contains `SYNTHETIC_NOTE`; default does not.
  - `test_write_report_reads_frozen_flag(tmp_path)`: `golden/FROZEN.json` with `"human_reviewed": false` → README contains `SYNTHETIC_NOTE`.
- [ ] **Step 2: Run** `uv run pytest tests/golden tests/eval -v` — new tests FAIL.
- [ ] **Step 3: Implement.** `golden generate` options: `--n 230` (answerable attempts),
  `--unanswerable 50` (attempts), `--approve/--draft` (default approve), existing writer/judge/
  seed/think. It loads existing items, passes `exclude=used_provisions(existing)`, builds a
  `Retriever` (embedded DB, settings embedder, `mode="hybrid"`, `k=8`) only when
  `--unanswerable > 0`, and passes `search = lambda q, lang: [h.text for h in retriever.search(q, lang, mode="hybrid", k=8).hits]`.
  It prints kept/attempted per kind. `golden freeze` runs `mark_fast` and saves before hashing.
- [ ] **Step 4: Run** `uv run pytest` and ruff — PASS.
- [ ] **Step 5: Commit** (author's OK) `feat(golden): auto pipeline CLI, fast subset, synthetic label`.

### Task 4: Docs — synthetic golden set, Langfuse deferred

**Files:**
- Modify: `CLAUDE.md`, `README.md`, `docs/STATUS.md`, `docs/SETUP.md`, `eval/golden/README.md`,
  `docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md`

- [ ] **Step 1: Edit.**
  - Main design §9: hand-written part, human review and judge validation against author labels
    are deferred; the golden set is synthetic (point to the new design). §10: tracing deferred
    to a machine with Docker. §12 1b: drop "Langfuse locally; `docker compose up` for the whole stack".
  - README: drop "tracing (Langfuse)" and "LLM judge validated against human labels" from the
    goals; state the golden set is synthetic in the evaluation plan.
  - CLAUDE.md "Honest numbers": the golden set is synthetic and labelled so; still frozen before tuning.
  - `eval/golden/README.md`: describe the automatic pipeline (answerable, unanswerable, auto-approval, fast subset at freeze).
  - SETUP: `qwen3:30b` status; STATUS: Task 10 is now automatic, steps for the runs.
- [ ] **Step 2: Verify** `grep -rn -i langfuse README.md CLAUDE.md docs/STATUS.md` → only
  "deferred" mentions.
- [ ] **Step 3: Commit** (author's OK) `docs: synthetic golden set; tracing deferred`.

### Task 5: Local runs (operational, no code)

- [ ] **Step 1:** `ollama list` shows `qwen3:30b`.
- [ ] **Step 2: Smoke** with `EVAL_DIR=<scratchpad>/eval` (settings field `eval_dir`):
  `uv run navigator golden generate --n 6 --unanswerable 4`; read the items by eye.
  Expected: some items of each kind kept, with sensible answers; `eval/golden/` untouched.
- [ ] **Step 3: Full run:** `uv run navigator golden generate` (index must exist:
  `navigator index build --embedder e5-base`). If fewer than ~200 approved or ~35 unanswerable,
  re-run with another `--seed` and smaller counts.
- [ ] **Step 4:** `uv run navigator golden validate` → exit 0; `uv run navigator golden freeze`.
- [ ] **Step 5:** `uv run navigator eval retrieval --split dev --mode hybrid_rerank` (and
  `dense`, `lexical`, `hybrid`), `uv run navigator eval report`; update STATUS.
- [ ] **Step 6:** Commit (author's OK) `data(golden): synthetic golden set, frozen` and
  `data(eval): first retrieval runs`.
- [ ] **Step 7:** Start `uv run navigator corpus contextualize` (overnight, ~10 h).
