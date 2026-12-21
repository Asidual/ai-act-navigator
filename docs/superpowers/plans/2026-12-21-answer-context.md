# Answer context Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Record and report what the answer model is shown, add an off-by-default recital cap
and passage count, and decide with a gate fixed in code whether 12 passages with at most 2
recitals beats today's 8 passages on `dev`.

**Architecture:** A pure function reorders the reranked (and expanded) list so that at most
N recital chunks sit among the first k; `Retriever.search` applies it before cutting to k,
and `Settings.search_options` passes it on, so the API, `ask`, `eval answers` and
`eval retrieval --as-answered` all search the same way. Answer runs store the passages
shown; metrics and a question-grouped bootstrap read them; `eval context-gate` holds the
rules.

**Tech Stack:** Python 3.12, pydantic-settings, typer, numpy, pytest (no new dependency).

**Spec:** `docs/superpowers/specs/2026-12-21-answer-context-design.md` (evidence:
`docs/gap-analysis-2026-12-21.md`).

## Global Constraints

- Zero cost, local models only, thinking off; `DATABASE_URL=embedded`; no Docker.
- Tune on `dev`; no `--split test` run in this plan.
- Defaults do not change behaviour: `answer_passages = 8`, `search_max_recitals = None`.
- Old run files stay readable: every new field is optional.
- Repository content in English, LF endings, Conventional Commits with the
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` line; no push.
- Every number written in docs names its run file in `eval/results/`.

## Review Focus

1. A run file made before this plan (no `shown` field) must still load, rescore and report;
   `shown_recall` is then None, not 0.
2. `search_max_recitals` with a mode other than `hybrid_rerank` raises, like `expand`.
3. The cap with expansion `pin`: a pinned chunk that is a recital counts against the cap.
4. `SEARCH_MAX_RECITALS=off` (or blank) means no cap, as the other settings read "off".
5. The grouped bootstrap with one group or with items missing from the golden set (an
   item id unknown to the grouping falls back to its own id).

---

### Task 1: The recital cap and the passage count in the search

**Files:**
- Create: `backend/navigator/retrieval/compose.py`, `backend/tests/retrieval/test_compose.py`
- Modify: `backend/navigator/retrieval/search.py` (`Retriever.search`), `backend/navigator/config.py`,
  `backend/navigator/api/routes_ask.py`, `backend/navigator/api/routes_system.py`,
  `backend/navigator/answer/cli.py`, `backend/navigator/eval/cli.py` (`answers`)
- Test: `backend/tests/retrieval/test_compose.py`, `backend/tests/test_config.py` (or the existing settings test), `backend/tests/retrieval/test_search.py` (db)

**Interfaces:**
- Produces: `is_recital(provision_id: str) -> bool` (last path segment starts with `rct_`);
  `cap_recitals(ranked: list[tuple[str, float]], provision: Mapping[str, str], k: int, max_recitals: int) -> list[tuple[str, float]]`;
  `Retriever.search(..., max_recitals: int | None = None)`;
  `Settings.answer_passages: int = 8`, `Settings.search_max_recitals: int | None = None`,
  `Settings.search_options(lang)` adds `"max_recitals"` when set.

- [ ] Tests first: `test_cap_moves_recitals_over_the_cap_after_the_kth` (ranked
  `[r1, a, r2, r3, b, c]`, k=4, cap=2 → `[r1, a, r2, b, r3, c]`); `test_cap_keeps_the_list_when_under_the_cap`;
  `test_cap_with_fewer_entries_than_k`; `test_is_recital` (`aia/rct_12` yes, `aiomni/rct_5` yes,
  `aia/art_3/pt_12` no); settings: `SEARCH_MAX_RECITALS=off` → None, `=2` → 2 and in
  `search_options`; db: `search(max_recitals=1, k=8)` shows at most one recital and the
  same chunk set as before when the cap is not hit; `search(mode="hybrid", max_recitals=1)` raises.
- [ ] Watch them fail; implement; `uv run pytest tests/retrieval tests/test_config.py -q`.
- [ ] Callers pass `k=settings.answer_passages` (API, `ask`, `eval answers`); `routes_system`
  reports `settings.answer_passages` instead of the constant 8.
- [ ] Commit `feat(retrieval): optional recital cap and passage count for answers`.

### Task 2: Answer runs record and report what the model was shown

**Files:**
- Modify: `backend/navigator/eval/answers.py`, `backend/navigator/eval/cli.py` (`answers`)
- Test: `backend/tests/eval/test_answers_eval.py` (the existing answer-eval test file)

**Interfaces:**
- Consumes: `AnswerResult.passages: list[Hit]` (graph), `metrics.partial_chunk_ids`.
- Produces: `AnswerItemResult.shown: list[str] | None` (provision ids in order),
  `AnswerItemResult.shown_partial: list[bool] | None`;
  `run_answer_eval(..., partial: set[str] | None = None)`;
  metrics `shown_recall`, `cited_when_shown`, `citation_recall_all` (None when not computable);
  `eval answers --originals` (skip `origin == "translated"`), meta `passages`,
  `search_max_recitals`, `originals`; file tag `-k<N>` when N ≠ 8, `-rcap<N>` when capped.

- [ ] Tests first: shown recall and cited-when-shown on hand-made items (one expected
  provision shown and cited, one shown not cited, one not shown); a refusal counts 0 in
  `citation_recall_all`; an item with `shown=None` makes `shown_recall` None; a partial
  shown chunk does not cover its parent; `run_answer_eval` with a fake graph stores
  `shown` from `result.passages`.
- [ ] Watch them fail; implement; `uv run pytest tests/eval -q`.
- [ ] Commit `feat(eval): answer runs record the passages shown`.

### Task 3: Retrieval as answered, and intervals over questions

**Files:**
- Modify: `backend/navigator/eval/retrieval.py`, `backend/navigator/eval/stats.py`,
  `backend/navigator/eval/cli.py` (`retrieval`, `compare`)
- Test: `backend/tests/eval/test_retrieval_eval.py`, `backend/tests/eval/test_stats.py`

**Interfaces:**
- Produces: `paired_bootstrap_diff(a, b, seed=SEED, groups: list[str] | None = None)`;
  `question_groups(golden) -> dict[str, str]` (item id → `translation_of` or its own id);
  `paired_change(..., groups: dict[str, str] | None = None)` (also returns
  `n_groups`); `run_retrieval_eval(..., options_for: Callable[[str], dict] | None = None, shown_k: int | None = None)`
  adding `recall["recall@shown"]` and `metrics["recall@shown"]`;
  `eval retrieval --as-answered` (options from `Settings.search_options(lang)`, k =
  `answer_passages`, ks = those of (1, 3, 5, 8) up to k, plus k; file tag `-answered-k<N>[-rcap<N>]`);
  `eval compare --by-question`.

- [ ] Tests first: grouped bootstrap equals the ungrouped one when every group has one
  item; with two identical items in one group the interval is wider than with them as
  two groups; `paired_change` with groups reports `n_groups`; `run_retrieval_eval` with a
  fake retriever and `shown_k=2` stores `recall@shown` and calls the search with
  `options_for(lang)` and `k=2`.
- [ ] Watch them fail; implement; `uv run pytest tests/eval -q`.
- [ ] Commit `feat(eval): retrieval as the answer path searches; intervals over questions`.

### Task 4: The gate, fixed before the runs

**Files:**
- Create: `backend/navigator/eval/context_gate.py`, `backend/tests/eval/test_context_gate.py`
- Modify: `backend/navigator/eval/cli.py` (`context-gate`)

**Interfaces:**
- Produces: `retrieval_rule(base: EvalRun, new: EvalRun, golden) -> dict` (keys `change`,
  `ci`, `lost`, `gained`, `n`, `n_groups`, `passes`); `answer_rule(base: list[AnswerRun], new: list[AnswerRun]) -> dict`
  (keys `citation_recall_all` {a, b, change, ci}, `refused_unanswerable`, `answered_answerable`,
  `citation_precision`, `first_token_p50_ms` {a, b}, `passes`); constants
  `REFUSED_MIN = 9`, `ANSWERED_MIN = 70`, `PRECISION_MIN = 0.60`; both refuse runs on
  different golden sets or manifests (`gate.SAME_INPUTS`) and runs without `recall@shown`.
- [ ] Tests first: a candidate that gains on two questions and loses none passes; one
  that loses an item fails; answer rule passes/fails on each threshold; mismatched
  golden sha raises.
- [ ] Watch them fail; implement; full suite and ruff.
- [ ] Commit `feat(eval): gate for the answer context, fixed before the runs`; ledger the commit id.

### Task 5: The runs and the verdict

- [ ] Retrieval, `dev` (from `backend/`):
  `uv run navigator eval retrieval --split dev --as-answered` (baseline) and
  `ANSWER_PASSAGES=12 SEARCH_MAX_RECITALS=2 uv run navigator eval retrieval --split dev --as-answered`;
  `uv run navigator eval context-gate --rule retrieval --a <baseline> --b <candidate>`.
- [ ] If it passes: three answer runs per side with `--originals` (`--out` names `-run1..3`),
  in the background, one at a time; `eval context-gate --rule answers --a ... --b ...`.
- [ ] Record the verdict in `eval/results/notes.md`; commit `data(eval): ...`.
- [ ] If it fails: stop there; notes say so.

### Task 6: Docs

- [ ] `CLAUDE.md` commands (`--as-answered`, `--originals`, `--by-question`, `context-gate`),
  `docs/STATUS.md`, `docs/ROADMAP.md` (phase C row), `eval/results/README.md` via
  `eval report`; commit `docs: ...`.

Then the final whole-branch review by a fresh reviewer, and the author decides on the
recital questions for `dev` (golden v5) before any adoption or `test` run.
