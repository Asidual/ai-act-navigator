# Phase C (English): multi-hop items, cross-reference expansion, parent articles — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** About 60 new audited English multi-hop items (golden v3), two retrieval options (cross-reference expansion, parent-article merging) tuned on `dev` English, and one `test` English run judged by a rule written down before it.

**Architecture:** Pair planning and generation live in a new `golden/multihop.py` (writer qwen3, judge gemma4); candidates are audited by Claude agents and appended to the set by an extended `apply-audit`. The retrieval options are pure functions (`retrieval/expand.py`, `retrieval/parent.py`) called from `Retriever.search` after the rerank; the eval records them in `meta`, the file name, `by_pair` and `chars@5`.

**Tech Stack:** Python 3.13, uv, pydantic, typer, lxml, psycopg + pgvector (embedded via pgembed), sentence-transformers cross-encoder, LiteLLM → Ollama, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-08-phase-c-english-multi-hop-design.md`

## Global Constraints

- Zero cost; local models through Ollama with thinking off (`litellm_complete(..., think=False)`).
- No Docker; database `DATABASE_URL=embedded`.
- Honest numbers: every number in a README or notes table comes from a committed file in `eval/results/`; the golden set is synthetic and audited by Claude agents, not a person, and every table says so.
- Tune on `dev` only; `test` English is run only after the adoption rule is committed to `eval/results/notes.md`.
- Commits only with the author's OK (CLAUDE.md); never push. Conventional Commits, scopes `golden`, `retrieval`, `eval`, `corpus`.
- Files with LF endings; never `\n` escapes in shell heredocs piped into Python (use files / Edit / Write).
- Docs current in the same commit as the change: `docs/STATUS.md`, `eval/golden/README.md`, `CLAUDE.md` commands, `eval/results/notes.md`.
- Italian: untouched; no Italian items, runs or tuning.

## Review Focus

1. **A pair one chunk answers** (two points of one paragraph, a paragraph and its own point): must never be planned; `plan_pairs` test with such provisions.
2. **A reference to a point inside a paragraph chunk** (`aia/art_5/par_1/pt_h` when only `aia/art_5/par_1#en` exists): expansion must resolve to the ancestor chunk, not to nothing; `pick_for_ref` test.
3. **Parent merge when the article is too long or is an annex/recital**: hits stay as they are; `merge_parents` test.
4. **Expansion or parent asked without a reranker / in a non-rerank mode / without article texts**: a clear `ValueError` before any search; `Retriever` test.
5. **Old run files and the archived v2 set load unchanged** (no `pair`, no `by_pair`, no `chars@5`): defaults keep them valid; tests on loading a v2 line and an old run JSON.

---

### Task 1: Golden schema for v3 (`pair`, `mh-` split)

**Files:**
- Modify: `backend/navigator/golden/schema.py`
- Test: `backend/tests/golden/test_schema.py`

**Interfaces:**
- Produces: `PairKind = Literal["xref", "same_article", "same_section"]`; `GoldenItem.pair: PairKind | None = None`; `split_for(item_id)` — ids starting `mh-` → `"dev"` when `int(sha256(id), 16) % 10 < 5`, others unchanged (30/70); `validate_golden` adds errors `"{id}: pair on a {type} item"` (pair set, type ≠ multi_hop) and `"{id}: multi-hop item needs two provisions"` (approved multi_hop with fewer than 2 expected).

- [ ] **Step 1: Write the failing tests**

```python
def test_mh_ids_split_half_and_half():
    ids = [f"mh-{n:04d}" for n in range(1, 401)]
    dev = sum(split_for(i) == "dev" for i in ids)
    assert 170 <= dev <= 230
    assert split_for("qa-0001") == split_for("qa-0001")  # old rule untouched
    assert sum(split_for(f"qa-{n:04d}") == "dev" for n in range(1, 401)) < 150

def test_an_item_line_without_pair_still_loads():
    line = '{"id":"qa-0001","lang":"en","question":"q","type":"factual","expected_provisions":["aia/art_1"],"origin":"generated","status":"approved","split":"test"}'
    assert GoldenItem.model_validate_json(line).pair is None

def test_pair_only_on_multi_hop_and_two_provisions_needed():
    # item(...) is the module's existing helper; build a factual item with pair="xref"
    # and an approved multi_hop item with one expected provision
    assert "pair on a factual item" in " ".join(validate_golden([factual_with_pair], ids))
    assert "needs two provisions" in " ".join(validate_golden([mh_with_one], ids))
```

- [ ] **Step 2: Run** `uv run pytest tests/golden/test_schema.py -q` — Expected: the three new tests FAIL.
- [ ] **Step 3: Implement** in `schema.py` (field after `notes`, so old lines and dumps keep their key order up to it).
- [ ] **Step 4: Run** `uv run pytest tests/golden -q` — Expected: all pass.
- [ ] **Step 5: Commit** (author's OK): `feat(golden): pair kind and a half split for new multi-hop ids`

### Task 2: Chapter and section of each article

**Files:**
- Create: `backend/navigator/corpus/structure.py`
- Test: `backend/tests/corpus/test_structure.py`

**Interfaces:**
- Produces: `article_groups(raw: bytes, act: str = "aia") -> dict[str, str]` — maps `"aia/art_9"` → `"cpt_III.sct_2"`: the id of the innermost `div` whose id starts `cpt_` around the `div id="art_…"`; articles outside any chapter are absent.

- [ ] **Step 1: Write the failing tests** — an inline XHTML string with `cpt_I` (art_1, art_2), `cpt_III` > `cpt_III.sct_2` (art_9) → `{"aia/art_1": "cpt_I", "aia/art_2": "cpt_I", "aia/art_9": "cpt_III.sct_2"}`; and a `@pytest.mark.corpus` test on the real `corpus/raw/aia-consolidated.en.xhtml`: `groups["aia/art_9"] == "cpt_III.sct_2"`, `groups["aia/art_5"] == "cpt_II"`, at least 100 articles.
- [ ] **Step 2: Run** `uv run pytest tests/corpus/test_structure.py -m "corpus or not corpus" -q` — Expected: FAIL (module missing).
- [ ] **Step 3: Implement** with `lxml.html` (as `parse_consolidated` does): for each `div` with id matching `^art_\w+$`, walk ancestors to the first id starting `cpt_`.
- [ ] **Step 4: Run** the same command — Expected: PASS.
- [ ] **Step 5: Commit** (author's OK): `feat(corpus): chapter and section of each article`

### Task 3: Pair planning and multi-hop generation

**Files:**
- Create: `backend/navigator/golden/multihop.py`, `backend/navigator/golden/prompts/multihop_judge.md`
- Modify: `backend/navigator/golden/cli.py` (command `generate-multihop`)
- Test: `backend/tests/golden/test_multihop.py`

**Interfaces:**
- Consumes: `PairKind`, `split_for` (Task 1); `article_groups` (Task 2); `_json_object`, `used_provisions`, `litellm_complete`, `PROMPTS` from `golden/generate.py`; `writer.md`.
- Produces:
  - `MIN_CHARS = 80`, `MAX_CHARS = 4000`
  - `passage(p: Provision) -> str` — `f"{p.lead_in}\n{p.text}"` when `p.lead_in`, else `p.text`.
  - `paragraph_of(pid: str) -> str` — the first three `/` segments (`aia/art_5/par_1/pt_a` → `aia/art_5/par_1`); shorter ids unchanged.
  - `refers(a: Provision, target: str) -> bool` — some `r` in `a.cross_refs` with `r == target`, `r.startswith(target + "/")` or `target.startswith(r + "/")`.
  - `plan_pairs(provisions, groups: dict[str, str], n: int, rng: random.Random, exclude: set[tuple[str, str]]) -> list[tuple[PairKind, Provision, Provision]]` — English only; members are `kind == "article"` provisions at `paragraph` or `point` level with `MIN_CHARS <= len(text) <= MAX_CHARS`, not in `exclude`, each used once; `paragraph_of(a) != paragraph_of(b)` always. Quotas `n // 3` for `same_article` and `same_section`, the rest `xref`; a kind short of candidates yields fewer pairs (no refill).
    - `xref`: `b` is a provision `a` refers to (any level/kind except recital, within the char bounds).
    - `same_article`: both `paragraph` level, same article, `not refers(a, b.id) and not refers(b, a.id)`.
    - `same_section`: different articles with the same `groups[article]`, and neither refers to the other's article (`refers(a, art_b)`, `refers(b, art_a)` false).
    - Deterministic: candidates sorted by id, then `rng.shuffle`.
  - `generate_multihop(provisions, groups, n, complete, writer, judge, seed, start_id=1, exclude=None) -> list[GoldenItem]` — all writer calls, then all judge calls; kept when the judge returns true for `answerable`, `natural`, `self_contained`, `answer_supported`, `needs_both`; item: id `f"mh-{k:04d}"`, `type="multi_hop"`, `expected_provisions=[a.id, b.id]`, `status="draft"`, `split=split_for(id)`, `pair=kind`, `origin="generated"`, `notes=f"writer={writer}; judge={judge}; pair={kind}; candidate for golden v3, audited before use"`.
  - Writer `type_rule`: `"- The question must need BOTH texts below: an answer from only one of them would be incomplete. Do not ask two separate questions joined by 'and'."`
  - `multihop_judge.md`: `judge.md` plus `- needs_both: neither text alone answers the question; both are needed.` and the key in the JSON line.
  - CLI `golden generate-multihop --n 90 --seed 11 --writer ollama_chat/qwen3:30b-a3b-instruct-2507-q4_K_M --judge ollama_chat/gemma4:26b --out ../eval/golden/candidates-v3.jsonl`: appends to `--out`; `exclude = used_provisions(set ∪ candidates)`; next id after the highest `mh-` id in `--out`; groups from `raw_path(corpus_dir, "aia-consolidated", "en")`; prints counts per pair kind.

- [ ] **Step 1: Write the failing tests** (fakes as in `tests/golden/test_generate.py`):
  - `test_pairs_are_english_and_of_three_kinds_in_quota` — corpus with refs, two-paragraph articles and a two-article section; `n=9` → 3 of each kind, all `en`.
  - `test_no_pair_lies_in_one_paragraph` — provisions `aia/art_5/par_1/pt_a`, `…/pt_b` (point refers to sibling) and `aia/art_5/par_1` → no pair with equal `paragraph_of`.
  - `test_same_article_and_same_section_pairs_do_not_refer_to_each_other` — a paragraph referring to its sibling never forms `same_article`; an article referring to another of its section never forms `same_section` with it.
  - `test_a_kind_short_of_candidates_yields_fewer_pairs`.
  - `test_point_texts_carry_their_lead_in` — writer prompt contains the lead-in.
  - `test_judge_must_confirm_needs_both` — judge returns `needs_both: false` → no item.
  - `test_kept_items_are_drafts_with_mh_ids_pair_and_their_split` — ids `mh-0001…`, `status == "draft"`, `pair` set, `split == split_for(id)`, `validate_golden` reports nothing.
  - `test_writer_calls_come_before_judge_calls`.
- [ ] **Step 2: Run** `uv run pytest tests/golden/test_multihop.py -q` — Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `multihop.py`, the prompt and the CLI command.
- [ ] **Step 4: Run** `uv run pytest tests/golden -q && uv run ruff check . && uv run ruff format --check .` — Expected: PASS, clean.
- [ ] **Step 5: Commit** (author's OK): `feat(golden): English multi-hop pairs of three kinds, writer qwen3, judge gemma4`

### Task 4: Appending audited candidates (`apply-audit --add`)

**Files:**
- Modify: `backend/navigator/golden/audit.py`, `backend/navigator/golden/cli.py`
- Test: `backend/tests/golden/test_audit.py`

**Interfaces:**
- Produces:
  - `apply_audit(items, decisions, version: str = "v2")` — note text `f"audit {version} by Claude agents ({decided_by}): {what}"` (v2 output byte-identical with the default).
  - `add_audited(items, candidates, decisions, version="v3") -> list[GoldenItem]` — `items + apply_audit(candidates, decisions, version)`; `ValueError` when a candidate id is already in `items`, a candidate has no decision, a decision names an id that is not a candidate, or an approved decision is not `multi_hop` with ≥ 2 expected provisions. `pair` is kept from the candidate.
  - CLI `golden apply-audit --audit … --archive v2 --add ../eval/golden/candidates-v3.jsonl`: archives as today, then `add_audited`; without `--add`, behaviour unchanged.

- [ ] **Step 1: Write the failing tests** — `test_v2_notes_are_unchanged_by_the_version_argument`, `test_added_candidates_keep_their_pair_and_get_the_v3_note`, `test_an_approved_candidate_must_stay_multi_hop_with_two_provisions`, `test_add_refuses_an_id_already_in_the_set`, `test_add_needs_a_decision_per_candidate_and_no_other`.
- [ ] **Step 2: Run** `uv run pytest tests/golden/test_audit.py -q` — Expected: the new tests FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `uv run pytest tests/golden -q` — Expected: PASS.
- [ ] **Step 5: Commit** (author's OK): `feat(golden): append audited candidates to the set`

### Task 5: Golden v3 (data: generate, audit, freeze, rescore)

**Files:**
- Create: `eval/golden/candidates-v3.jsonl`, `eval/golden/audit-v3.jsonl`, `eval/golden/v2/` (archive)
- Modify: `eval/golden/qa.jsonl`, `eval/golden/FROZEN.json`, `eval/golden/README.md`, `eval/results/*.json` (rescored), `eval/results/README.md`, `docs/STATUS.md`, `CLAUDE.md`

**Interfaces:**
- Consumes: Tasks 1–4.
- Produces: golden v3 (frozen sha in `FROZEN.json`, `version: 3`, `audit: eval/golden/audit-v3.jsonl`), ≥ 60 approved `mh-` items, every stored run rescored on it.

- [ ] **Step 1: Generate.** Ollama running (no index needed): `uv run navigator golden generate-multihop --n 90 --seed 11` (background, ~1 h). Expected: a count per pair kind; ≥ 60 candidates in total.
- [ ] **Step 2: Audit with Claude agents**, method of v2 (scripts kept in the session scratchpad `…/scratchpad/audit/`: batching, `merge_audit.py`, Opus on doubts). Per candidate: one Sonnet agent on the question and reference answer (correct, natural, self-contained, and *needs both texts*); one Sonnet agent listing the provisions required and acceptable (official text in `corpus/processed/chunks.jsonl`). Automatic decision when both agree, confidence is not low, and ≥ 2 provisions are required; otherwise Opus decides. A candidate that one provision answers is `rejected`. Output: `eval/golden/audit-v3.jsonl`, one `AuditDecision` per candidate.
- [ ] **Step 3: Check the yield.** Expected: ≥ 60 approved, each kind ≥ 15. If fewer: `generate-multihop --seed 12` with the shortfall, audit only the new candidates (append to `audit-v3.jsonl`), repeat this step.
- [ ] **Step 4: Build and freeze.** `uv run navigator golden apply-audit --audit ../eval/golden/audit-v3.jsonl --archive v2 --add ../eval/golden/candidates-v3.jsonl`, `uv run navigator golden validate` (Expected: no errors), `uv run navigator golden freeze --version 3 --audit eval/golden/audit-v3.jsonl`.
- [ ] **Step 5: Rescore** `uv run navigator eval rescore` and `uv run navigator eval report`. Expected: every run's `golden_sha256` is v3; `mh-` items in `meta.not_retrieved`.
- [ ] **Step 6: Docs.** `eval/golden/README.md`: a "Version 3" section (pairs, roles swapped, audit, 50/50 split, counts by kind and split); `CLAUDE.md`: the two new golden commands and "Current plan" pointing at this plan; `docs/STATUS.md`: phase C step 1.
- [ ] **Step 7: Commit** (author's OK): `data(golden): golden set v3, English multi-hop items audited by Claude agents`

### Task 6: Cross-reference expansion

**Files:**
- Create: `backend/navigator/retrieval/expand.py`
- Modify: `backend/navigator/retrieval/search.py`
- Test: `backend/tests/retrieval/test_expand.py`, `backend/tests/retrieval/test_search_db.py`

**Interfaces:**
- Produces:
  - `class Expand(BaseModel)`: `top: int = 5`, `max_added: int = 20`, `placement: Literal["rerank", "pin"] = "rerank"`; `label` property → `f"x{placement}{top}"`.
  - `pick_for_ref(ref: str, rows: list[tuple[str, str]]) -> list[str]` — rows are `(chunk_id, provision_id)` in one language; returns chunks whose provision is `ref` or below it; if none, the chunks of the longest ancestor of `ref`; else `[]`. Order: by chunk id.
  - `added_chunks(sources: list[tuple[str, list[str]]], resolve: Callable[[str], list[str]], exclude: set[str], max_added: int) -> list[tuple[str, str]]` — `(source_chunk, added_chunk)` for the given sources in rank order, refs in order, chunks from `resolve(ref)`; skips chunks in `exclude`, the source itself, and repeats; stops at `max_added`.
  - `pin(ranked: list[str], best_ref: dict[str, str], top: int, k: int) -> list[str]` — walks `ranked`; after each of the first `top` ranked chunks that has a `best_ref` not yet placed, inserts it; no duplicates; cut at `k`.
  - `Retriever.search(..., expand: Expand | None = None)` — only in `hybrid_rerank` (else `ValueError("expansion needs mode 'hybrid_rerank'")`); after the rerank: sources = top `expand.top` hits with their `cross_refs` (`_rows` also selects `cross_refs`); resolve with one query per search (`provision_id = ANY(prefixes) OR provision_id LIKE ref || '/%'`, same `lang`); chunks not yet scored are scored by the reranker; `rerank` merges all scores and sorts; `pin` takes, per source, its best-scored added chunk. Timing key `"expand"`.

- [ ] **Step 1: Write the failing tests** — `test_a_ref_to_a_point_resolves_to_its_paragraph_chunk`, `test_a_ref_to_an_article_resolves_to_its_chunks`, `test_added_chunks_skip_shown_and_repeats_and_stop_at_the_cap`, `test_pin_places_each_reference_after_its_source`, `test_pin_does_not_duplicate_a_chunk_already_ranked`; db test `test_expansion_needs_rerank_mode` and `test_expansion_adds_a_referenced_chunk` (a query whose top hit refers to a provision absent from the plain top 8, `placement="pin"`).
- [ ] **Step 2: Run** `uv run pytest tests/retrieval -m "db or not db" -q` — Expected: new tests FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** the same — Expected: PASS; existing search tests unchanged.
- [ ] **Step 5: Commit** (author's OK): `feat(retrieval): cross-reference expansion after the rerank (off by default)`

### Task 7: Parent-article merging

**Files:**
- Create: `backend/navigator/retrieval/parent.py`
- Modify: `backend/navigator/retrieval/search.py`
- Test: `backend/tests/retrieval/test_parent.py`, `backend/tests/retrieval/test_search_db.py`

**Interfaces:**
- Consumes: `Hit` (`search.py`); `heading` from `corpus/chunk.py`.
- Produces:
  - `PARENT_MAX_CHARS = 4000`
  - `article_of(provision_id: str) -> str | None` — `"aia/art_5/par_1/pt_a"` → `"aia/art_5"`; `None` for annexes, recitals and article-level ids.
  - `class ArticleText(BaseModel)`: `heading: str`, `text: str`.
  - `article_texts(provisions: list[Provision]) -> dict[tuple[str, str], ArticleText]` — `(lang, article id)` for `level == "article"`, `kind == "article"`, `len(text) <= PARENT_MAX_CHARS`.
  - `merge_parents(ranked: list[Hit], texts, lang: str, k: int) -> list[Hit]` — among the top `k`, each article with ≥ 2 hits and a text becomes one hit at its best rank: `chunk_id=f"{article}#{lang}@article"`, `provision_id=article`, its heading and text, `passage=f"{heading}\n{text}"`, best score and relevance; its other hits leave; the list is filled from `ranked[k:]`, skipping hits under a merged article; ranks renumbered from 1; one pass.
  - `Retriever(..., articles: dict | None = None)`; `search(..., parent: bool = False)` — `ValueError("parent merging needs article texts")` without `articles`; applied last (after expansion); timing key `"parent"`.

- [ ] **Step 1: Write the failing tests** — `test_two_paragraphs_of_a_short_article_become_the_article`, `test_a_long_article_or_an_annex_is_left_alone`, `test_freed_places_fill_from_the_next_hits_but_not_from_the_merged_article`, `test_ranks_are_renumbered`; db test `test_parent_needs_article_texts`.
- [ ] **Step 2: Run** `uv run pytest tests/retrieval -m "db or not db" -q` — Expected: new tests FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** the same — Expected: PASS.
- [ ] **Step 5: Commit** (author's OK): `feat(retrieval): merge hits of one short article into the article (off by default)`

### Task 8: Eval: language filter, options, `by_pair`, `chars@5`, paired change

**Files:**
- Modify: `backend/navigator/eval/retrieval.py`, `backend/navigator/eval/cli.py`
- Test: `backend/tests/eval/test_retrieval_eval.py`

**Interfaces:**
- Consumes: `Expand` (Task 6), `article_texts` (Task 7), `GoldenItem.pair` (Task 1), `paired_bootstrap_diff` (`eval/stats.py`).
- Produces:
  - `select_items(items, split, fast, lang: str | None = None)`.
  - `ItemResult.pair: str | None = None`, `ItemResult.chars5: float = 0.0` (mean `len(passage)` of the top 5 hits); `_aggregate` adds `"chars@5"`; `EvalRun.by_pair: dict[str, dict[str, float]] = {}` over multi-hop items, key `pair or "v1"`. `rescore` fills `pair` from the golden set and recomputes `by_pair`.
  - `run_retrieval_eval(..., expand: Expand | None = None, parent: bool = False)`; meta gets `"lang"`, `"expand"` (`Expand.model_dump()` or `None`), `"parent"`.
  - `paired_change(a: EvalRun, b: EvalRun, key: str = "recall@5", type: str | None = None, pair: str | None = None) -> dict` — over the item ids present in both: `{"n", "a", "b", "change", "ci": (lo, hi), "lost", "gained"}` (`lost`/`gained`: items whose value fell/rose).
  - CLI `eval retrieval`: `--lang`, `--expand-top`, `--expand-max 20`, `--expand-placement rerank|pin`, `--parent`; file name `f"{split}{'-fast' if fast else ''}{'-' + lang if lang else ''}-{embedder}{ctx}-{mode}-c{candidates}{'-' + expand.label if expand else ''}{'-parent' if parent else ''}.json"`; provisions loaded only with `--parent`.
  - CLI `eval compare --a X.json --b Y.json [--type multi_hop] [--pair xref]` prints `paired_change` as JSON.

- [ ] **Step 1: Write the failing tests** — `test_select_items_by_language`, `test_by_pair_groups_multi_hop_items_with_old_ones_as_v1`, `test_chars_at_5_is_the_mean_passage_length`, `test_options_are_recorded_in_meta`, `test_an_old_run_file_without_the_new_fields_loads`, `test_rescore_fills_pair_and_by_pair`, `test_paired_change_counts_lost_and_gained_items_on_shared_ids`.
- [ ] **Step 2: Run** `uv run pytest tests/eval -q` — Expected: new tests FAIL.
- [ ] **Step 3: Implement**; `CLAUDE.md` commands: `--lang`, `--expand-*`, `--parent`, `eval compare`.
- [ ] **Step 4: Run** `uv run pytest -q && uv run ruff check . && uv run ruff format --check .` — Expected: all pass; `uv run navigator eval report` still renders.
- [ ] **Step 5: Commit** (author's OK): `feat(eval): language filter, expansion and parent options, by_pair, chars@5`

### Task 9: Grid on `dev` English and the adoption rule

**Files:**
- Create: `eval/results/dev-en-e5-base-hybrid_rerank-c50*.json` (7 runs)
- Modify: `eval/results/notes.md`, `eval/results/README.md`, `docs/STATUS.md`

- [ ] **Step 1: Run the grid** (background; ~10 min each): off; `--expand-placement rerank --expand-top 3`; `rerank 5`; `pin 3`; `pin 5`; `--parent`; `--parent` with the best expansion (chosen by the rule in Step 2). All `--split dev --lang en`. Expected: 7 files; each `meta.golden_sha256` is v3.
- [ ] **Step 2: Choose**, by the rule in the spec: the best multi-hop recall@5 among configurations whose factual recall@5 loses at most one item against off (`eval compare --type factual`); ties go to the cheaper one (lower p50 latency, then lower `chars@5`). If none beats off on multi-hop, record that, skip Task 10's option run, and go to Task 10 Step 4.
- [ ] **Step 3: Write `notes.md`**, section "Phase C on `dev` (English)": the grid table (recall@5 by type and by pair, `chars@5`, p50 latency; synthetic set, audited by Claude agents), the choice, and the **adoption rule for `test`** copied from the spec, dated, before any `test` run.
- [ ] **Step 4: Commit** (author's OK) before Task 10: `data(eval): phase C grid on dev English and the rule for test`

### Task 10: One `test` English run, decision, docs

**Files:**
- Create: `eval/results/test-en-e5-base-hybrid_rerank-c50.json`, `eval/results/test-en-…-<chosen>.json`
- Modify: `eval/results/notes.md`, `eval/results/README.md`, `docs/STATUS.md`, `docs/ROADMAP.md`; if adopted also `backend/navigator/config.py`, `backend/navigator/api/routes_search.py`, `backend/navigator/answer/graph.py` with tests

- [ ] **Step 1: Run** off and the chosen configuration on `--split test --lang en`. Expected: two files on v3.
- [ ] **Step 2: Apply the rule** with `eval compare --type multi_hop` (interval excludes 0) and `--type factual` (lost − gained ≤ 1); also per pair kind. Expected: a yes/no written down as measured.
- [ ] **Step 3: If adopted:** settings `search_expand: str | None` (e.g. `"pin:3"`) and `search_parent: bool`, used by the search API and the answer graph's retriever; tests that the defaults reach `Retriever.search`. If not adopted: nothing changes in code.
- [ ] **Step 4: Docs.** `notes.md` "Phase C on `test` (English)": result per type and pair kind, latency and `chars@5`, the circularity caveat for `xref`/`v1` and for `parent` on `same_article`; `eval report`; `docs/STATUS.md`; `docs/ROADMAP.md` phase C rows updated with what landed.
- [ ] **Step 5: Run** `uv run pytest -q && uv run ruff check . && uv run ruff format --check .` — Expected: pass.
- [ ] **Step 6: Commit** (author's OK): `data(eval): phase C on test English` (plus `feat(retrieval): …` if adopted).
