# Italian Diagnosis on Translated Pairs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Find where and why Italian retrieval loses against English, on `dev` items translated into the other language, and try `bge-m3` under a rule fixed before its single `test` run.

**Architecture:** Golden v4 adds a translation of every answerable `dev` item (`tr-<id>`, same provisions). `eval retrieval --stages` records where each expected provision sits in the dense, lexical, fused and reranked lists; `eval lang-pairs` compares the two sides of each pair stage by stage. `eval lang-gate` codes the `dev` gate and the `test` adoption rule before any run they judge.

**Tech Stack:** Python 3.13 (uv), Typer, Pydantic, psycopg + pgvector (pgembed), sentence-transformers, LiteLLM + Ollama (`gemma4:26b`), pytest.

**Spec:** `docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`

## Global Constraints

- Zero cost: local models through LiteLLM/Ollama with thinking off; `bge-m3` is free (MIT, ~2.3 GB).
- No Docker: `DATABASE_URL=embedded`. All commands run from `backend/` unless stated.
- Translator: `ollama_chat/gemma4:26b`, temperature 0, `think=False`.
- Translated items: id `tr-<source id>`, `origin` `translated`, `translation_of` = source id, split = the source's split; type, `pair`, expected and acceptable provisions copied from the source.
- Baseline runs: mode `hybrid_rerank`, 50 candidates, reranker `bge-reranker-v2-m3-bf16` (the default), index `e5-base`, no expansion.
- `dev` gate: Italian net recall@5 change summed over all answerable Italian `dev` items ≥ +2.0; over the 21 original Italian items ≥ 0; English gross loss (summed drops of the English items that fell) ≤ 1.0.
- `test` adoption rule, per language: the paired bootstrap 95 % interval of that language's recall@5 change has lower bound > 0, and the other language's gross loss ≤ 1.0.
- `test` is run at most twice, at the same commit (baseline and final configuration); the rule is committed to `eval/results/notes.md` before the first `test` run.
- Honest numbers: every number from a committed file in `eval/results/`; every table says the set is synthetic and marks translated items as translations, audited by Claude agents, not a person.
- Repository content in English, LF line endings. Conventional Commits with the scopes of `CLAUDE.md`; commit only with the author's OK (ask once when execution starts), never push without it.
- Keep docs current in the task that changes them: `CLAUDE.md` commands, `docs/SETUP.md` and `docs/MODELS.md` (bge-m3), `eval/golden/README.md`, `eval/results/notes.md`, `docs/STATUS.md`.

## Review Focus

- A pair whose translation (or source) is not approved, or was not scored in the run: dropped from the paired tables and listed as skipped, never a crash or a half pair (Task 6).
- `eval lang-pairs` on a run made without `--stages`: a clear error that says to rerun with `--stages` (Task 6).
- A translator reply that is empty or not JSON: that item is reported as failed and the others are kept; rerunning the command resumes from the calls file (Task 2).
- Stored runs and the CI baseline written before this work (no `stages` field) still load, rescore and gate (Task 5).
- Stage ranks follow the recall matching rule: an intro chunk or a `~2` part of a split leaf does not cover a provision below it (Task 5).

---

### Task 1: Golden schema holds translations

**Files:**
- Modify: `backend/navigator/golden/schema.py`
- Test: `backend/tests/golden/test_schema.py`

**Interfaces:**
- Produces: `GoldenItem.origin: Literal["hand", "generated", "translated"]`; `GoldenItem.translation_of: str | None = None`; `split_for("tr-<id>") == split_for("<id>")`; `validate_golden` reports translation errors.

- [ ] **Step 0: Branch and design**

```bash
git checkout -b italian-diagnosis main
git add docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md docs/superpowers/plans/2026-12-20-italian-diagnosis.md
git commit -m "docs: Italian diagnosis design and plan"
```

- [ ] **Step 1: Write the failing tests**

```python
def test_translation_takes_the_split_of_its_source():
    for source in ("qa-0017", "mh-0065", "qa-0001"):
        assert split_for(f"tr-{source}") == split_for(source)

def test_older_items_parse_without_translation_of():
    line = '{"id":"qa-0001","lang":"en","question":"q","type":"factual","expected_provisions":["aia/art_5"],"origin":"generated","status":"approved","split":"test"}'
    assert GoldenItem.model_validate_json(line).translation_of is None

def test_validate_accepts_a_faithful_translation():
    src = item("qa-0001", lang="en")            # helper: approved factual, aia/art_5/par_1
    tr = translation(src, lang="it")            # helper: id tr-qa-0001, origin translated, same labels
    assert validate_golden([src, tr], {"aia/art_5/par_1"}) == []

@pytest.mark.parametrize("change, message", [
    ({"lang": "en"}, "same language as its source"),
    ({"expected_provisions": ["aia/art_6"]}, "labels differ from its source"),
    ({"translation_of": "qa-0002"}, "id must be tr-qa-0002"),
])
def test_validate_flags_bad_translations(change, message): ...
    # assert any(message in e for e in validate_golden([src, tr.model_copy(update=change)], ids))

def test_validate_flags_a_missing_source(): ...   # "source qa-0001 not in the set"
def test_validate_flags_translation_of_on_another_origin(): ...  # "translation_of on a generated item"
```

- [ ] **Step 2: Run them and see them fail**

Run: `uv run pytest tests/golden/test_schema.py -v`
Expected: FAIL (`translated` not a valid origin; no `translation_of`)

- [ ] **Step 3: Implement in `schema.py`**

`split_for`: an id starting `tr-` returns `split_for(id[3:])`. `validate_golden` adds, for `origin == "translated"`: `translation_of` set and `id == f"tr-{translation_of}"`; the source present in the same list; `lang` differs from the source's; `type`, `pair`, `expected_provisions`, `acceptable_provisions` equal the source's (one message "labels differ from its source"). For any other origin, `translation_of` must be `None`. Messages contain the phrases the tests assert.

- [ ] **Step 4: Run the tests and see them pass**

Run: `uv run pytest tests/golden -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/golden/schema.py backend/tests/golden/test_schema.py
git commit -m "feat(golden): translated items with translation_of and the source's split"
```

### Task 2: Translator and `golden translate`

**Files:**
- Create: `backend/navigator/golden/translate.py`, `backend/navigator/golden/prompts/translate.md`
- Modify: `backend/navigator/golden/generate.py` (`litellm_complete`), `backend/navigator/golden/cli.py`, `CLAUDE.md` (commands)
- Test: `backend/tests/golden/test_translate.py`

**Interfaces:**
- Consumes: Task 1 schema; `generate.Complete`, `generate._json_object`, `generate.cached_complete`, `multihop.passage`.
- Produces: `translation_sources(items: list[GoldenItem], split: str = "dev") -> list[GoldenItem]`; `translate_items(sources: list[GoldenItem], provisions: list[Provision], complete: Complete, model: str) -> tuple[list[GoldenItem], list[str]]` (drafts, ids that failed); CLI `navigator golden translate`.

- [ ] **Step 1: Write the failing tests** (a fake `complete` returning fixed replies)

```python
def test_sources_are_the_approved_answerable_items_of_the_split():
    # approved dev factual and multi_hop kept; test split, unanswerable, rejected, translated dropped
    assert [i.id for i in translation_sources(items, "dev")] == ["qa-0001", "mh-0003"]

def test_a_draft_copies_the_labels_and_names_its_source():
    [d], failed = translate_items([src_en], provisions, fake('{"question": "Domanda?", "answer": "Risposta."}'), "m")
    assert failed == []
    assert (d.id, d.lang, d.origin, d.status, d.translation_of) == ("tr-qa-0001", "it", "translated", "draft", "qa-0001")
    assert d.question == "Domanda?" and d.reference_answer == "Risposta."
    assert (d.type, d.pair, d.expected_provisions, d.acceptable_provisions) == (src_en.type, src_en.pair, src_en.expected_provisions, src_en.acceptable_provisions)
    assert d.split == split_for("qa-0001")
    assert "translated by m from qa-0001" in d.notes

def test_the_prompt_shows_the_target_language_text_only():
    seen = []
    translate_items([src_en], provisions, recording_fake(seen), "m")
    assert ITALIAN_TEXT in seen[0] and ENGLISH_TEXT not in seen[0]

@pytest.mark.parametrize("reply", ["", "not json", '{"question": ""}'])
def test_a_bad_reply_fails_that_item_only(reply):
    drafts, failed = translate_items([src_en, src_it], provisions, by_item_fake(reply), "m")
    assert failed == ["qa-0001"] and [d.id for d in drafts] == ["tr-qa-0002"]
```

- [ ] **Step 2: Run them and see them fail**

Run: `uv run pytest tests/golden/test_translate.py -v`
Expected: FAIL (module `navigator.golden.translate` not found)

- [ ] **Step 3: Implement**

- `litellm_complete` gains `temperature: float = 0.3` (passed through; existing callers unchanged).
- `prompts/translate.md`, placeholders `{source_language}`, `{target_language}`, `{question}`, `{answer}`, `{provisions}`. Rules it states: translate the question and the answer faithfully and naturally; use the official terms of the target-language texts shown (e.g. Italian keeps "deployer"); do not add words or details from the texts that the source question does not contain or imply; reply with one JSON object `{"question": ..., "answer": ...}`.
- `translate_items`: target = the other language; texts = `multihop.passage(p)` of each expected provision in the target language, numbered `[1]`, `[2]`, each cut at 4,000 characters; a failed call, a non-JSON reply or an empty field puts the id in `failed`. Notes: `f"translated by {model} from {source.id}; candidate for golden v4, audited before use"`.
- CLI `golden translate --split dev --model ollama_chat/gemma4:26b --out <eval/golden/candidates-v4.jsonl>`: skips sources whose `tr-` id is already in `out`; calls `litellm_complete(model, prompt, max_tokens=1024, timeout=240, temperature=0.0)` through `cached_complete(..., out.with_suffix(".calls.jsonl"))`; saves `out`; prints kept and failed counts and the failed ids.
- `CLAUDE.md`: add `uv run navigator golden translate --split dev   # golden v4 candidates: dev items in the other language (gemma4); resumable`.

- [ ] **Step 4: Run the tests and see them pass**

Run: `uv run pytest tests/golden -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/golden backend/tests/golden/test_translate.py CLAUDE.md
git commit -m "feat(golden): translate dev items into the other language"
```

### Task 3: Audit decisions for translations

**Files:**
- Modify: `backend/navigator/golden/audit.py`, `backend/navigator/golden/cli.py` (help text of `apply-audit`)
- Test: `backend/tests/golden/test_audit.py`

**Interfaces:**
- Consumes: Task 1 schema.
- Produces: `AuditDecision.question: str | None = None`; `apply_audit` applies it; `add_audited(items, candidates, decisions, version)` accepts translated candidates.

- [ ] **Step 1: Write the failing tests**

```python
def test_a_corrected_question_replaces_the_question():
    [new] = apply_audit([golden()], {"qa-0001": decision(question="Fixed?", changes=["question"])}, "v4")
    assert new.question == "Fixed?" and "audit v4 by Claude agents (sonnet): question" in new.notes

def test_a_translated_factual_candidate_is_added():
    items = add_audited([src], [tr_candidate], {tr.id: decision_for(tr)}, "v4")
    assert items[-1].id == "tr-qa-0001" and items[-1].status == "approved"

def test_a_translated_candidate_cannot_change_its_labels():
    with pytest.raises(ValueError, match="keeps its source's labels"):
        add_audited([src], [tr_candidate], {tr.id: decision_for(tr, expected_provisions=["aia/art_6"])}, "v4")

def test_generated_candidates_still_need_two_provisions():  # the v3 rule is unchanged
    ...
```

- [ ] **Step 2: Run them and see them fail**

Run: `uv run pytest tests/golden/test_audit.py -v`
Expected: FAIL

- [ ] **Step 3: Implement**

`AuditDecision.question` (optional corrected question); `apply_audit` uses `d.question or item.question`. In `add_audited`, the two-provision multi-hop check applies to candidates with `origin != "translated"`; an approved decision on a translated candidate must keep the candidate's `type`, `expected_provisions` and `acceptable_provisions`, else `ValueError(f"{id}: a translation keeps its source's labels")`. `apply-audit --help` mentions v4 (`--add candidates-v4.jsonl --archive v3 --version v4`).

- [ ] **Step 4: Run the tests and see them pass**

Run: `uv run pytest tests/golden -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/golden backend/tests/golden/test_audit.py
git commit -m "feat(golden): audit decisions for translated candidates"
```

### Task 4: Build golden v4 (translate, audit, freeze)

**Files:**
- Create: `eval/golden/candidates-v4.jsonl`, `eval/golden/candidates-v4.calls.jsonl`, `eval/golden/audit-v4.jsonl`, `eval/golden/v3/` (archive)
- Modify: `eval/golden/qa.jsonl`, `eval/golden/FROZEN.json`, `eval/golden/README.md`, stored runs under `eval/results/` (rescored), `eval/baselines/retrieval_fast.json`, `backend/navigator/eval/cli.py` (`rescore --file`), `eval/results/notes.md`
- Test: `backend/tests/eval/test_retrieval_eval.py` (rescore of one file)

**Interfaces:**
- Consumes: Tasks 1-3.
- Produces: golden v4 (frozen), the set every later task runs on; `eval rescore --file PATH`.

- [ ] **Step 1: Translate** (Ollama running)

Run: `uv run navigator golden translate --split dev`
Expected: `kept 74`, `failed 0`. With failures, rerun the same command (resumes); after two reruns, list the remaining failures in `notes.md` and go on.

- [ ] **Step 2: Audit by Claude agents**

Batches of 10 candidates, one Sonnet agent per batch. Each agent gets, per candidate: the source item (lang, question, reference answer), the translation (question, reference answer), and the target-language texts of the expected provisions. It returns, per item, JSON: `same_meaning`, `natural`, `official_terms`, `no_added_hint`, `reference_faithful` (each `ok` / `problem` / `unsure`), `verdict` (`approved` / `fix` / `rejected`), `question_fixed` and `reference_fixed` when `fix`, `note`. One Opus agent decides every `fix` and every item with an `unsure` check. Write one `AuditDecision` per candidate to `eval/golden/audit-v4.jsonl`: labels copied from the candidate, `question` / `reference_answer` only when corrected, `decided_by`, `changes` (`question`, `reference`, `rejected`), `note`, every agent's output under `reviews`.

- [ ] **Step 3: Build, validate, freeze**

```bash
uv run navigator golden apply-audit --audit ../eval/golden/audit-v4.jsonl --add ../eval/golden/candidates-v4.jsonl --archive v3 --version v4
uv run navigator golden validate
uv run navigator golden freeze --version 4 --audit eval/golden/audit-v4.jsonl
```
Expected: `validate` exits 0; `FROZEN.json` has `"version": 4` and `by_origin.translated` equal to the approved translations.

- [ ] **Step 4: Write the failing test for `rescore --file`**, then implement it

Test (CLI runner, a tmp run file): `eval rescore --file <tmp>` rewrites that file with the current `golden_sha256` and `rescored_from_golden` set, and touches nothing else. Implement the option in `eval/cli.py` (no archive copy for `--file`: git keeps the old one).

Run: `uv run pytest tests/eval -v` — Expected: PASS

- [ ] **Step 5: Rescore stored runs and the CI baseline**

```bash
uv run navigator eval rescore --archive golden-v3
uv run navigator eval rescore --file ../eval/baselines/retrieval_fast.json
```
Expected: no metric of an existing run changes (translated items are new and only listed in `not_retrieved`); the baseline's 40 `fast` items are unchanged, so its numbers do not move and the CI gate accepts v4.

- [ ] **Step 6: Document v4**

`eval/golden/README.md`: a "Version 4: translated `dev` pairs" section (what, how many approved / fixed / rejected, translator, audit by Claude agents, not a person; translated questions are not written from scratch). `notes.md`: the same counts. `CLAUDE.md`: `apply-audit ... --archive v3 --version v4` line and `eval rescore --file`.

- [ ] **Step 7: Commit**

```bash
git add eval/golden eval/results eval/baselines backend/navigator/eval/cli.py backend/tests/eval CLAUDE.md
git commit -m "data(golden): golden set v4 with translated dev pairs"
```

### Task 5: Stage trace in search and `eval retrieval --stages`

**Files:**
- Modify: `backend/navigator/retrieval/search.py`, `backend/navigator/eval/metrics.py`, `backend/navigator/eval/retrieval.py`, `backend/navigator/eval/cli.py`, `CLAUDE.md`
- Test: `backend/tests/eval/test_metrics.py`, `backend/tests/eval/test_retrieval_eval.py`, `backend/tests/retrieval/test_search_db.py`

**Interfaces:**
- Produces: `SearchResult.stages: dict[str, list[str]] | None = None` (chunk ids in rank order, keys `dense`, `lexical`, `fused`, `rerank`, only the stages the mode computes; `rerank` is the reranked candidates before any expansion); `Retriever.search(..., trace: bool = False)`; `stage_ranks(chunk_ids: list[str], expected: list[str], partial: set[str]) -> dict[str, int | None]`; `ItemResult.stages: dict[str, dict[str, int | None]] | None = None`; `run_retrieval_eval(..., stages: bool = False)` (adds `meta["stages"]`); CLI `eval retrieval --stages` (file name suffix `-stages`).

- [ ] **Step 1: Write the failing tests**

```python
def test_stage_ranks_follow_the_recall_rule():
    ids = ["aia/art_9#it", "aia/art_5/par_1#it~2", "aia/art_5#it", "aia/art_5/par_1/pt_a#it"]
    partial = {"aia/art_5/par_1#it~2", "aia/art_5#it"}   # a split-leaf part and an intro chunk
    assert stage_ranks(ids, ["aia/art_5/par_1/pt_a", "aia/art_5/par_1", "aia/art_10"], partial) == {
        "aia/art_5/par_1/pt_a": 4, "aia/art_5/par_1": 2, "aia/art_10": None}

def test_run_records_stages_when_asked():   # FakeRetriever returns stages when trace=True
    run = run_retrieval_eval([item(1)], FakeRetriever(..., stages=...), "hybrid_rerank", stages=True)
    assert run.items[0].stages["fused"] == {"aia/art_6/par_2": 3} and run.meta["stages"] is True
    # and the retriever received trace=True

def test_a_run_without_stages_still_loads():
    old = EvalRun.model_validate_json(Path(".../eval/baselines/retrieval_fast.json").read_text())
    assert all(r.stages is None for r in old.items)

# tests/retrieval/test_search_db.py (db marker)
def test_trace_gives_every_stage(retriever):
    r = retriever.search("biometric identification", "en", mode="hybrid_rerank", k=5, candidates=10, trace=True)
    assert set(r.stages) == {"dense", "lexical", "fused", "rerank"}
    assert sorted(r.stages["rerank"]) == sorted(r.stages["fused"])
    assert [h.chunk_id for h in r.hits] == r.stages["rerank"][:5]

def test_trace_in_dense_mode_has_only_dense(retriever):
    assert set(retriever.search("biometric", "en", mode="dense", k=3, trace=True).stages) == {"dense"}

def test_no_trace_by_default(retriever):
    assert retriever.search("biometric", "en", mode="hybrid", k=3).stages is None
```

- [ ] **Step 2: Run them and see them fail**

Run: `uv run pytest tests/eval tests/retrieval -m "db or not db" -v`
Expected: FAIL (`stage_ranks` missing, `trace` unknown)

- [ ] **Step 3: Implement**

`stage_ranks`: provision id = chunk id before `#`; whole = chunk id not in `partial`; rank of the first chunk that `covers` each expected provision. `Retriever.search` keeps the lists it already builds and returns them when `trace`. `run_retrieval_eval` passes `trace=True` and stores `stage_ranks` per stage. `CLAUDE.md`: `eval retrieval --split dev --stages` line.

- [ ] **Step 4: Run the tests and see them pass**

Run: `uv run pytest -m "db or corpus or not (db or corpus)"`
Expected: PASS (all)

- [ ] **Step 5: Commit**

```bash
git add backend CLAUDE.md
git commit -m "feat(eval): stage trace of the expected provisions in retrieval runs"
```

### Task 6: Paired language report (`eval lang-pairs`)

**Files:**
- Create: `backend/navigator/eval/langpairs.py`
- Modify: `backend/navigator/eval/cli.py`, `CLAUDE.md`
- Test: `backend/tests/eval/test_langpairs.py`

**Interfaces:**
- Consumes: Task 5 `ItemResult.stages`; `stats.paired_bootstrap_diff(a, b)` (interval of mean a − b), `stats.mcnemar(a, b)`.
- Produces: `LangPair(BaseModel)`: `source: str`, `translation: str`, `direction: Literal["en>it", "it>en"]`; `lang_pairs(golden: list[GoldenItem]) -> list[LangPair]` (approved translations whose source is approved); `pair_report(run: EvalRun, golden: list[GoldenItem], within: int = 50) -> dict`; CLI `eval lang-pairs --run PATH [--out PATH]` (default `eval/results/lang-pairs/<run stem>.json`).

`pair_report` returns `{"n_pairs", "skipped": [pair ids not scored on both sides], "groups": {"all", "en>it", "it>en"}, "losses": [...]}`. Each group: `n`, and for each metric `dense@50`, `lexical@50`, `fused@50` (per item: share of expected provisions with stage rank ≤ `within`), `recall@5`, `mrr`: `{"en", "it", "diff" (it − en), "ci"}`; plus `all5_mcnemar` on "all expected in the top 5". Each loss (Italian recall@5 < English): `en_id`, `it_id`, `direction`, `expected`, both questions, both sides' stage ranks, and `it_lost_at` per expected provision missed by the Italian top 5: `"candidates"` (fused rank absent or > `within`) or `"rerank"`.

- [ ] **Step 1: Write the failing tests** (hand-built golden and `EvalRun` with stages)

```python
def test_pairs_are_approved_translations_with_approved_sources(): ...
    # a rejected translation and a translation of a rejected source give no pair
def test_group_means_and_difference():
    # two pairs: en finds both in top 5, it finds one -> recall@5 en 1.0, it 0.5, diff -0.5
def test_direction_groups_split_the_pairs(): ...
def test_loss_is_classified_by_stage():
    # it side: fused rank None -> "candidates"; fused rank 7, rerank rank 9 -> "rerank"
def test_pair_not_scored_on_both_sides_is_skipped(): ...
def test_run_without_stages_is_refused():
    with pytest.raises(ValueError, match="--stages"): pair_report(run_without_stages, golden)
```

- [ ] **Step 2: Run them and see them fail**

Run: `uv run pytest tests/eval/test_langpairs.py -v` — Expected: FAIL

- [ ] **Step 3: Implement** `langpairs.py` and the CLI (prints one table per group: metric, en, it, diff, interval). `CLAUDE.md`: `eval lang-pairs --run ...` line.

- [ ] **Step 4: Run the tests and see them pass**

Run: `uv run pytest tests/eval -v` — Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend CLAUDE.md
git commit -m "feat(eval): paired English-Italian report by retrieval stage"
```

### Task 7: The `dev` gate and the `test` rule in code (`eval lang-gate`)

**Files:**
- Modify: `backend/navigator/eval/langpairs.py`, `backend/navigator/eval/retrieval.py` (`paired_change`), `backend/navigator/eval/cli.py`, `CLAUDE.md`
- Test: `backend/tests/eval/test_langpairs.py`, `backend/tests/eval/test_retrieval_eval.py`

**Interfaces:**
- Produces: `paired_change(..., lang: str | None = None)`; constants `IT_NET_MIN = 2.0`, `IT_ORIGINALS_NET_MIN = 0.0`, `OTHER_GROSS_LOSS_MAX = 1.0`; `dev_gate(base: EvalRun, new: EvalRun, golden: list[GoldenItem]) -> dict` → `{"it_net", "it_originals_net", "en_gross_loss", "passes"}`; `adoption_rule(base: EvalRun, new: EvalRun, lang: str) -> dict` → `{"lang", "n", "change", "ci", "other_gross_loss", "adopted"}` (not named `test_*`: pytest would collect it); CLI `eval lang-gate --a BASE --b NEW [--rule dev|adoption] [--lang it]` printing the dict.

Both compare recall@5 on the answerable items scored in both runs. Net = sum of per-item changes; gross loss = sum of the drops of the items that fell. Italian originals: Italian items with `origin != "translated"`.

- [ ] **Step 1: Write the failing tests** (boundaries the spec fixes)

```python
def test_gate_passes_at_exactly_two_italian_items(): ...      # it_net == 2.0 -> passes
def test_gate_counts_a_half_multi_hop_gain_as_half(): ...    # 0 -> 0.5 adds 0.5
def test_gate_fails_when_italian_originals_lose(): ...       # translations +3, originals -0.5 -> fails
def test_gate_counts_english_losses_gross():                  # +1 and -1 on English: gross 1.0 passes; two drops of 1 fail
def test_adoption_needs_the_interval_above_zero(): ...       # lower bound 0 or below -> not adopted
def test_adoption_fails_when_the_other_language_loses_more_than_one_item(): ...
def test_paired_change_by_language(): ...                     # lang="it" uses Italian items only
```

- [ ] **Step 2: Run them and see them fail** — `uv run pytest tests/eval -v` — Expected: FAIL

- [ ] **Step 3: Implement** in `langpairs.py` (reusing `paired_change` with `lang`), CLI and `CLAUDE.md` line.

- [ ] **Step 4: Run the tests and see them pass** — `uv run pytest tests/eval -v` — Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend CLAUDE.md
git commit -m "feat(eval): dev gate and test adoption rule for the Italian work"
```

### Task 8: Baseline diagnosis on `dev`, pin top 3 in Italian, checkpoint

**Files:**
- Create: `eval/results/dev-e5-base-hybrid_rerank-c50-stages.json`, `eval/results/lang-pairs/dev-e5-base-hybrid_rerank-c50-stages.json`, `eval/results/dev-it-e5-base-hybrid_rerank-c50-xpin3-stages.json`
- Modify: `eval/results/notes.md`

- [ ] **Step 1: Traced baseline run**

Run: `uv run navigator eval retrieval --split dev --stages`
Expected: `meta.golden_frozen` true, `meta.git_sha` without `-dirty`, 148 answerable items scored (74 originals + 74 translations, fewer if the audit rejected some).

- [ ] **Step 2: Paired report**

Run: `uv run navigator eval lang-pairs --run ../eval/results/dev-e5-base-hybrid_rerank-c50-stages.json`
Expected: 74 pairs (fewer only if the audit rejected some; skipped listed).

- [ ] **Step 3: Pin top 3 in Italian (report only)**

```bash
uv run navigator eval retrieval --split dev --lang it --expand-top 3 --expand-placement pin --stages
uv run navigator eval compare --a ../eval/results/dev-e5-base-hybrid_rerank-c50-stages.json --b ../eval/results/dev-it-e5-base-hybrid_rerank-c50-xpin3-stages.json --type multi_hop
uv run navigator eval compare ... --type factual
```
(repeat with `--pair xref` and `--pair same_article`). `search_expand_langs` does not change.

- [ ] **Step 4: Write the findings** in `notes.md`, section "Italian diagnosis on translated pairs (`dev`, golden v4)": the stage table for `all`, `en>it`, `it>en`; the loss table; what the direction split says (language or translation); pin top 3 in Italian by type and pair kind; the disclosure (synthetic set, translated items audited by Claude agents, not a person).

- [ ] **Step 5: Commit**

```bash
git add eval/results
git commit -m "data(eval): Italian diagnosis on translated dev pairs"
```

- [ ] **Step 6: Checkpoint — stop and report to the author** (in Italian) the findings, and whether the losses sit in the candidates (Tasks 9-10 can help) or in the reranker (they cannot). Continue only on the author's go-ahead.

### Task 9: Text-search check (`eval ts-check`)

**Files:**
- Create: `backend/navigator/eval/tscheck.py`
- Modify: `backend/navigator/eval/cli.py`, `CLAUDE.md`, `eval/results/notes.md`
- Test: `backend/tests/eval/test_tscheck.py` (db marker)

**Interfaces:**
- Consumes: `index.db.TS_CONFIG`, Task 6 `lang_pairs`, Task 5 stages.
- Produces: `lexeme_report(conn, question: str, chunk_ids: list[str], config: str) -> dict` → `{"tokens": [{"token", "alias", "lexemes"}], "query_lexemes": [...], "missing": [...]}` (tokens from `ts_debug`, blanks dropped; missing = query lexemes absent from the union of the chunks' `tsv`); CLI `eval ts-check --run PATH` → `eval/results/lang-pairs/ts-check-<run stem>.json`, for every pair and expected provision where the Italian lexical rank is absent and the English one present, both sides' reports against the expected provision's chunks (`<pid>#<lang>` and its `~n` parts).

- [ ] **Step 1: Write the failing tests** (db; index a two-chunk Italian fixture)

```python
def test_an_elided_article_is_reported_token_by_token(db_conn): ...
    # "Quali obblighi ha il fornitore dell'IA?" -> tokens include "dell" and "ia"
def test_missing_lists_query_lexemes_absent_from_the_chunk(db_conn): ...
def test_present_lexemes_are_not_missing(db_conn): ...
```

- [ ] **Step 2: Run them and see them fail** — `uv run pytest tests/eval/test_tscheck.py -m db -v` — Expected: FAIL

- [ ] **Step 3: Implement**, CLI, `CLAUDE.md` line.

- [ ] **Step 4: Run the tests and see them pass** — Expected: PASS

- [ ] **Step 5: Run the check and write it up**

Run: `uv run navigator eval ts-check --run ../eval/results/dev-e5-base-hybrid_rerank-c50-stages.json`
In `notes.md`: each Italian lexical miss with its cause (elided form, accent, stem, stop word, or a real vocabulary difference).

- [ ] **Step 6: Commit**

```bash
git add backend CLAUDE.md eval/results
git commit -m "feat(eval): text-search check of the Italian lexical misses"
```

- [ ] **Step 7: Decision point.** If one cause explains at least two lost items, stop: write an addendum to this plan for a configuration option (off by default, so baseline and change run at the same commit) and bring it to the author before building it. Otherwise go on.

### Task 10: `bge-m3` on `dev`

**Files:**
- Create: `eval/results/dev-bge-m3-hybrid_rerank-c50-stages.json`, `eval/results/lang-pairs/dev-bge-m3-hybrid_rerank-c50-stages.json`
- Modify: `docs/MODELS.md`, `docs/SETUP.md`, `eval/results/notes.md`

- [ ] **Step 1: Index** (downloads ~2.3 GB to the Hugging Face cache)

Run: `uv run navigator index build --embedder bge-m3` and time it.
Expected: one `bge-m3` embedding per chunk (2,583); the `e5-base` rows untouched.

- [ ] **Step 2: Traced run, report, gate**

```bash
uv run navigator eval retrieval --split dev --embedder bge-m3 --stages
uv run navigator eval lang-pairs --run ../eval/results/dev-bge-m3-hybrid_rerank-c50-stages.json
uv run navigator eval lang-gate --rule dev --a ../eval/results/dev-e5-base-hybrid_rerank-c50-stages.json --b ../eval/results/dev-bge-m3-hybrid_rerank-c50-stages.json
```
Record the resident memory of the run's Python process (`Get-Process python`) once the models are loaded.

- [ ] **Step 3: Docs.** `MODELS.md`: the `bge-m3` section with measured index build time, query embedding p50 (`latency_ms.embed`), memory, and the `dev` result; "candidate, not downloaded" becomes downloaded. `SETUP.md`: the download. `notes.md`: the `dev` comparison and the gate verdict.

- [ ] **Step 4: Commit**

```bash
git add eval/results docs
git commit -m "data(eval): bge-m3 embedder on dev, with the Italian gate"
```

- [ ] **Step 5: If the gate fails**, stop here: no `test` run; `notes.md` says so; go to Task 13.

### Task 11: The `test` runs under the committed rule

**Files:**
- Create: `eval/results/test-e5-base-hybrid_rerank-c50-stages.json`, `eval/results/test-bge-m3-hybrid_rerank-c50-stages.json`
- Modify: `eval/results/notes.md`

- [ ] **Step 1: Commit the rule first.** In `notes.md`, before any `test` run: the adoption rule of the Global Constraints, the two runs' exact commands, and the configuration being judged.

```bash
git add eval/results/notes.md
git commit -m "docs(eval): adoption rule for bge-m3, written before the test run"
```

- [ ] **Step 2: Both runs at that commit**

```bash
uv run navigator eval retrieval --split test --stages
uv run navigator eval retrieval --split test --embedder bge-m3 --stages
```
Expected: same `git_sha` in both, without `-dirty`.

- [ ] **Step 3: Apply the rule**

```bash
uv run navigator eval lang-gate --rule adoption --lang it --a ../eval/results/test-e5-base-hybrid_rerank-c50-stages.json --b ../eval/results/test-bge-m3-hybrid_rerank-c50-stages.json
uv run navigator eval lang-gate --rule adoption --lang en --a ... --b ...
```

- [ ] **Step 4: Report** in `notes.md` whatever the verdict: per language recall@5 and MRR, interval, gross losses, query time, memory.

- [ ] **Step 5: Commit**

```bash
git add eval/results
git commit -m "data(eval): bge-m3 on test under the adoption rule"
```

### Task 12: Adopt per language (only if the rule adopts for some language)

**Files:**
- Modify: `backend/navigator/config.py`, `backend/navigator/retrieval/search.py`, `backend/navigator/api/routes_search.py`, `backend/navigator/api/preload.py`, `README.md`, `docs/MODELS.md`, `CLAUDE.md`
- Test: `backend/tests/retrieval/test_search_db.py`, `backend/tests/test_api_preload.py`, `backend/tests/retrieval/test_search_defaults.py`

**Interfaces:**
- Produces: `Settings.embedder_by_lang: dict[str, str] = {}` (language → embedder key; others use `embedder`), set to the adopted languages (e.g. `{"it": "bge-m3"}`; both languages adopted → change `embedder` instead and leave the map empty); `Retriever(..., by_lang: dict[str, tuple[Embedder, str]] | None = None)` (language → embedder and index model), used by `search` for that language's dense stage.

- [ ] **Step 1: Write the failing tests**

```python
def test_each_language_uses_its_own_embedder(db_conn):   # db: index hash-64 and hash-32
    r = Retriever(db_conn, en_fake, reranker, index_model="hash-64", by_lang={"it": (it_fake, "hash-32")})
    r.search("obblighi", "it", mode="dense", k=3); r.search("duties", "en", mode="dense", k=3)
    assert it_fake.calls == ["obblighi"] and en_fake.calls == ["duties"]

def test_preload_warms_every_embedder(): ...           # both embedders get one warm-up call
def test_default_settings_route_italian_to_the_adopted_embedder(): ...
```

- [ ] **Step 2: Run them and see them fail** — Expected: FAIL

- [ ] **Step 3: Implement**; the API builds `by_lang` from settings and preloads every model in it. `README.md` and `MODELS.md` say which embedder serves which language and why (the rule's numbers).

- [ ] **Step 4: Run every test** — `uv run pytest -m "db or corpus or not (db or corpus)"` — Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend README.md docs CLAUDE.md
git commit -m "feat(retrieval): bge-m3 for the languages where it passed the rule"
```

### Task 13: Close the phase in the docs

**Files:**
- Modify: `docs/STATUS.md`, `docs/ROADMAP.md`, `eval/results/README.md` (regenerated), `README.md` (only if a number it cites changed)

- [ ] **Step 1: Regenerate the report** — `uv run navigator eval report` — Expected: `eval/results/README.md` rewritten, lint clean.
- [ ] **Step 2: STATUS** — the step, its result, and next steps. **ROADMAP** — weak point 6 and the "Why is Italian worse?" row get the measured answer; phase C table marks the Italian diagnosis done.
- [ ] **Step 3: Full check** — `uv run pytest -m "db or corpus or not (db or corpus)"`, `uv run ruff check . && uv run ruff format --check .`, and from `frontend/` `npm test` — Expected: all pass.
- [ ] **Step 4: Commit**

```bash
git add docs eval/results README.md
git commit -m "docs: Italian diagnosis in status and roadmap"
```

- [ ] **Step 5:** Ask the author before pushing the branch and opening the pull request.

## Addendum (2026-12-20, after Task 9): Italian question words — proposal, not built

**Not pursued:** the author closed the Italian work on 2026-12-21, after `bge-m3`
failed the `dev` gate (Task 10). Tasks 11 and 12 were not run.

Task 9 found one cause met by at least two items: Italian question and modal words kept as
query terms (`tscheck.QUESTION_WORDS_IT`). Ranked without them, 2 of the 11 Italian lexical
misses enter the 50 candidates; none of the 7 pairs Italian loses at recall@5 is among
them (`eval/results/notes.md`, text-search check). Proposal for the author:

- A setting `search_drop_words_it` (off by default) that removes those lexemes from the
  Italian lexical query only (`retrieval/search.py`, the `plainto_tsquery` step), so the
  baseline and the change run at the same commit.
- Judged by the existing `dev` gate (`eval lang-gate --rule dev`), then, only if it
  passes, by the `test` adoption rule, as for `bge-m3`.
- A second cause met by two items, not measured: the Italian stemmer keeps verbs and
  their nouns apart (`gest` / `gestion`), where the English one joins them (`manag`). A
  fix would be a dictionary or a prefix match in the Italian configuration, a larger
  change than dropping words; measure its effect on the rank first.
- Expected effect: small (two items reach the candidates, no recall@5 loss recovered);
  the author may prefer to spend the `test` run on `bge-m3` or a reranker instead.

