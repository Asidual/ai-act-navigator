# Phase D: latency of the cited answer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a faster reranker with the same quality (chosen by a benchmark and a rule fixed in
advance), a provisional passage list and live progress in the Ask tab, and the perceived
latency measured.

**Architecture:** reranker variants become keys of `RERANKERS` (same model, other precision,
runtime, batch or threads); `navigator eval rerank-bench` scores the same fused candidates
with every variant, interleaved per question; `Retriever.search` gets a `progress` hook that
the answer graph turns into `candidates` and `stage` SSE events and into latency marks
(`marks_ms`) stored per answer; the Ask tab shows the provisional list, the step and a
seconds counter.

**Tech Stack:** Python 3.13 / uv, sentence-transformers 6.3 `CrossEncoder` (torch 2.15 CPU,
optional ONNX Runtime via `sentence-transformers[onnx]`), LangGraph, FastAPI SSE, React 19 +
TypeScript + Vitest.

**Spec:** `docs/superpowers/specs/2026-12-10-latency-design.md`

## Global Constraints

- Quality is not traded for speed: no fewer candidates (stay 50), no other reranker model, no skipped rerank.
- PyTorch stays CPU-only; the reranker never goes on the iGPU.
- Zero cost, no Docker, local models only; the ONNX model is exported locally from `BAAI/bge-reranker-v2-m3`, never downloaded from a third party.
- Honest numbers: every number in a README comes from a committed file in `eval/results/`; the golden set is synthetic, audited by Claude agents, not a person, and every table says so.
- Tune on `dev`; `test` is looked at **once**; the adoption rule is committed in `notes.md` before any quality run and not changed afterwards.
- Adoption rule (verbatim from the spec): candidates ≥ **20 % faster than fp32 at p50**, score for "What is the capital of France?" **below 0.05**; fastest candidate adopted only if on `dev` **no item loses recall@5** and the paired MRR interval contains 0; `dev` answers (only if some top 8 changes) no lower than the **lower of two fp32 runs minus one item each**, citation precision/recall intervals overlapping; then once on `test`: lost ≤ gained recall@5, MRR interval contains 0. Failure on `test` → fp32 stays.
- `timings_ms` values are summed into total latency: the new marks never go there.
- SSE events added: `candidates` `{"hits": [...]}` and `stage` `{"stage": "rerank"|"expand"|"grade"|"generate", "t_ms": float}`; existing events unchanged.
- Repository content in English; LF endings; Conventional Commits (`feat(retrieval)`, `feat(eval)`, `feat(answer)`, `feat(api)`, `feat(ui)`, `data(eval)`, `docs`), with the trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Never push.
- `docs/SETUP.md` and `docs/MODELS.md` updated for the new extra and the exported model files.

## Review Focus

- A question whose fused list has fewer than 8 hits (few matching words): the `candidates` event carries what exists, nothing crashes. → Task 3 test `test_progress_reports_short_fused_list`.
- An ONNX key chosen before the model is exported: a clear error naming `navigator index export-reranker`, not an optimum stack trace. → Task 1 test `test_onnx_key_without_export_names_the_command`.
- A threads variant whose `predict` raises: torch's thread count is restored. → Task 1 test `test_threads_are_restored_after_an_error`.
- An answer abstaining through the marker streams no token: `first_token_ms` is absent and the p50 is computed over the items that have it, never with zeros. → Task 4 test `test_first_token_metrics_skip_items_without_a_token`.
- Run files written before this phase (no `marks_ms`) still load, rescore and render with "–". → Task 4 test `test_report_shows_dash_for_runs_without_marks`.

---

### Task 1: Reranker variants as keys, ONNX export

**Files:**
- Modify: `backend/navigator/retrieval/rerank.py`
- Modify: `backend/navigator/config.py` (add `models_dir`)
- Modify: `backend/navigator/index/cli.py` (command `export-reranker`)
- Modify: `backend/pyproject.toml` (optional extra `onnx`)
- Create: `backend/tests/retrieval/test_rerank.py`

**Interfaces:**
- Produces:
  - `RerankerSpec` (frozen pydantic model): `model_id: str`, `backend: Literal["torch", "onnx"] = "torch"`, `dtype: Literal["fp32", "bf16"] = "fp32"`, `onnx_file: str | None = None`, `batch_size: int = 16`, `threads: int | None = None`.
  - `RERANKERS: dict[str, RerankerSpec]` with keys `bge-reranker-v2-m3` (reference: fp32, batch 16, torch default threads), `bge-reranker-v2-m3-b32`, `bge-reranker-v2-m3-b50`, `bge-reranker-v2-m3-t24` (threads 24), `bge-reranker-v2-m3-bf16`, `bge-reranker-v2-m3-onnx` (`onnx_file="onnx/model.onnx"`), `bge-reranker-v2-m3-onnx-int8` (`onnx_file="onnx/model_qint8_avx512_vnni.onnx"`).
  - `ONNX_EXPORT = "bge-reranker-v2-m3-onnx"`: folder name under `Settings.models_dir`.
  - `load_cross_encoder(spec: RerankerSpec, models_dir: Path)` → `CrossEncoder`, cached on `(model_id, backend, dtype, onnx_file)` so the b32/b50/t24 keys share the fp32 weights in one process.
  - `CrossEncoderReranker(spec: RerankerSpec, name: str, model=None)`; `.score(query, texts) -> list[float]` (unchanged contract), `.spec`.
  - `get_reranker(name: str, models_dir: Path | None = None) -> Reranker | None` (`models_dir` defaults to `get_settings().models_dir`).
  - `export_onnx(models_dir: Path) -> Path`: writes `<models_dir>/bge-reranker-v2-m3-onnx/` with `onnx/model.onnx` (fp32) and `onnx/model_qint8_avx512_vnni.onnx`; returns the folder.
  - `Settings.models_dir: Path = Path.home() / ".cache" / "navigator" / "models"` (outside the repo, so nothing to git-ignore).

- [ ] **Step 1: Write the failing tests** in `backend/tests/retrieval/test_rerank.py`

```python
import pytest
import torch

from navigator.retrieval.rerank import RERANKERS, CrossEncoderReranker, get_reranker


class FakeModel:
    def __init__(self, fail=False):
        self.fail, self.seen = fail, []

    def predict(self, pairs, batch_size, show_progress_bar):
        self.seen.append((batch_size, torch.get_num_threads()))
        if self.fail:
            raise RuntimeError("boom")
        return [0.5] * len(pairs)


def test_variants_share_the_model_and_differ_only_in_how_it_runs():
    ref = RERANKERS["bge-reranker-v2-m3"]
    assert (ref.backend, ref.dtype, ref.batch_size, ref.threads) == ("torch", "fp32", 16, None)
    assert {s.model_id for s in RERANKERS.values()} == {"BAAI/bge-reranker-v2-m3"}
    assert RERANKERS["bge-reranker-v2-m3-b50"].batch_size == 50
    assert RERANKERS["bge-reranker-v2-m3-t24"].threads == 24
    assert RERANKERS["bge-reranker-v2-m3-onnx-int8"].onnx_file == "onnx/model_qint8_avx512_vnni.onnx"


def test_batch_size_and_threads_reach_predict():
    model = FakeModel()
    before = torch.get_num_threads()
    rr = CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3-t24"], "t24", model=model)
    assert rr.score("q", ["a", "b"]) == [0.5, 0.5]
    assert model.seen == [(16, 24)]
    assert torch.get_num_threads() == before


def test_threads_are_restored_after_an_error():
    before = torch.get_num_threads()
    rr = CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3-t24"], "t24", model=FakeModel(True))
    with pytest.raises(RuntimeError):
        rr.score("q", ["a"])
    assert torch.get_num_threads() == before


def test_onnx_key_without_export_names_the_command(tmp_path):
    with pytest.raises(FileNotFoundError, match="navigator index export-reranker"):
        get_reranker("bge-reranker-v2-m3-onnx-int8", models_dir=tmp_path)


def test_none_and_unknown_keys():
    assert get_reranker("none") is None
    with pytest.raises(KeyError):
        get_reranker("nope")
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run pytest tests/retrieval/test_rerank.py -v`
Expected: FAIL (`RERANKERS` values are strings; `CrossEncoderReranker` has no `model=` / spec).

- [ ] **Step 3: Implement** in `rerank.py`. Loading: torch → `CrossEncoder(model_id, max_length=512, device="cpu", model_kwargs={"torch_dtype": torch.bfloat16})` for bf16 (no kwargs for fp32); onnx → check `<models_dir>/bge-reranker-v2-m3-onnx/<onnx_file>` exists first (else `FileNotFoundError("... run `uv run navigator index export-reranker` (needs `uv sync --extra onnx`)")`), then `CrossEncoder(str(folder), backend="onnx", max_length=512, model_kwargs={"file_name": onnx_file})`. `score`: when `spec.threads` is set, `torch.set_num_threads(spec.threads)` in a `try/finally` that restores the previous value. `export_onnx`: `CrossEncoder(model_id, backend="onnx", model_kwargs={"export": True})`, `.save_pretrained(folder)`, then `sentence_transformers.backend.export_dynamic_quantized_onnx_model(model, "avx512_vnni", str(folder))`. Callers of `get_reranker(name)` keep working unchanged.

- [ ] **Step 4: Add the extra and the command.** `pyproject.toml`: `[project.optional-dependencies] onnx = ["sentence-transformers[onnx]>=6.3"]`. Run `uv sync --extra onnx` and check with `uv pip list` that `torch` (2.15.0+cpu), `transformers` and `sentence-transformers` versions did not change; if they did, stop and report. `index/cli.py`: `export-reranker` command calling `export_onnx(get_settings().models_dir)` and printing the folder and file sizes.

- [ ] **Step 5: Run the tests, lint, and export once**

Run: `uv run pytest tests/retrieval/test_rerank.py -v && uv run pytest && uv run ruff check . && uv run ruff format --check .`
Expected: all pass.
Run: `uv run navigator index export-reranker` (minutes; ONNX files above 2 GB use external data). If the int8 quantisation fails on this machine, the `-onnx-int8` key is dropped from the bench and the reason goes in `notes.md`.
Then: `uv run navigator search "Who must carry out a fundamental rights impact assessment?" --reranker bge-reranker-v2-m3-onnx-int8 --no-expand` prints 8 hits.

- [ ] **Step 6: Docs and commit.** `docs/SETUP.md` §2/§3: `uv sync --extra onnx` (optional) and `uv run navigator index export-reranker`, folder `~/.cache/navigator/models/bge-reranker-v2-m3-onnx/`, its size. `docs/MODELS.md` reranker section: the variant keys and that ONNX files are exported locally.

```bash
git add backend/navigator/retrieval/rerank.py backend/navigator/config.py backend/navigator/index/cli.py backend/pyproject.toml backend/uv.lock backend/tests/retrieval/test_rerank.py docs/SETUP.md docs/MODELS.md
git commit -m "feat(retrieval): reranker variants by precision, runtime, batch, threads"
```

---

### Task 2: The rerank benchmark and `eval compare --key mrr`

**Files:**
- Create: `backend/navigator/eval/rerank_bench.py`
- Modify: `backend/navigator/eval/cli.py` (command `rerank-bench`)
- Modify: `backend/navigator/eval/retrieval.py` (`paired_change` accepts `key="mrr"`)
- Create: `backend/tests/eval/test_rerank_bench.py`
- Modify: `backend/tests/eval/test_retrieval_eval.py`

**Interfaces:**
- Consumes: `RERANKERS`, `load_cross_encoder`, `CrossEncoderReranker` (Task 1); `Retriever.search(mode="hybrid", k=50, candidates=50)` (fused order, `Hit.passage` is the text the reranker scores); `recall_at_k`, `reciprocal_rank` from `eval/metrics.py`.
- Produces:
  - `FIXED_QUESTIONS = [("What is the capital of France?", "en"), ("Who must carry out a fundamental rights impact assessment?", "en"), ("Quali pratiche di IA sono vietate?", "it")]`
  - `bench_order(n_questions: int, variants: list[str]) -> list[list[str]]`: for question `i`, the variants rotated by `i` (every variant is first equally often).
  - `agreement(ref: list[float], other: list[float], set_k: int = 8, order_k: int = 5) -> dict` with `spearman` (float), `same_top8` (bool), `same_top5_order` (bool); ranks from numpy (`argsort` of `argsort`).
  - `ranked_provisions(provision_ids: list[str], scores: list[float]) -> list[str]` (stable sort by descending score).
  - `summarize(variant: str, ref_scores: list[list[float]], scores: list[list[float]], ms: list[float], expected: list[list[str]], provision_ids: list[list[str]], ref_p50: float) -> dict` with `n`, `p50_ms`, `p95_ms`, `speedup_p50` (fp32 p50 / variant p50), `spearman_mean`, `same_top8_share`, `same_top5_order_share`, `recall@5`, `mrr`.
  - CLI `navigator eval rerank-bench --split dev --variants <comma list, default all keys> [--limit N]` writes `eval/results/rerank-bench/<split>-candidates.json` (per item: id, lang, question, expected, chunk_ids, provision_ids) and `eval/results/rerank-bench/<split>-<key>.json` (`meta`: git sha, golden sha, split, variants, torch threads, cpu capability, process peak memory; `load_s`, `rss_load_mb`; `summary`; `fixed`: top score per fixed question; `items`: id, ms, scores), and prints one table row per variant.
  - `paired_change(a, b, key="mrr")` uses `ItemResult.rr`.

- [ ] **Step 1: Write the failing tests**

```python
from navigator.eval.rerank_bench import agreement, bench_order, ranked_provisions, summarize


def test_bench_order_rotates_so_no_variant_is_always_first():
    order = bench_order(3, ["a", "b", "c"])
    assert order == [["a", "b", "c"], ["b", "c", "a"], ["c", "a", "b"]]


def test_agreement_same_order_and_swapped_tail():
    ref = [float(50 - i) for i in range(50)]
    assert agreement(ref, ref) == {"spearman": 1.0, "same_top8": True, "same_top5_order": True}
    swapped = ref.copy()
    swapped[3], swapped[4] = swapped[4], swapped[3]  # order inside the top 5 changes
    a = agreement(ref, swapped)
    assert a["same_top8"] is True and a["same_top5_order"] is False and a["spearman"] < 1.0
    out = ref.copy()
    out[7], out[8] = out[8], out[7]  # a different chunk enters the top 8
    assert agreement(ref, out)["same_top8"] is False


def test_ranked_provisions_and_summary():
    assert ranked_provisions(["x", "y", "z"], [0.1, 0.9, 0.5]) == ["y", "z", "x"]
    s = summarize("v", ref_scores=[[0.9, 0.1]], scores=[[0.8, 0.2]], ms=[100.0],
                  expected=[["x"]], provision_ids=[["x", "y"]], ref_p50=200.0)  # fmt: skip
    assert s["recall@5"] == 1.0 and s["mrr"] == 1.0
    assert s["speedup_p50"] == 2.0 and s["same_top8_share"] == 1.0
```

and in `test_retrieval_eval.py`, `test_paired_change_on_mrr` (two runs of two items with `rr` 1.0/0.5 vs 1.0/1.0: `b - a == 0.25`, `gained == 1`, `lost == 0`).

- [ ] **Step 2: Run them to see them fail**

Run: `uv run pytest tests/eval/test_rerank_bench.py tests/eval/test_retrieval_eval.py -v`
Expected: FAIL (module missing; `KeyError: 'mrr'`).

- [ ] **Step 3: Implement** the pure functions, `paired_change` for `mrr`, and the CLI. The CLI: approved answerable items of the split (all 74 `dev` items; `--limit` only for a smoke check); fused candidates once via `Retriever(conn, embedder, reranker=None).search(q, lang, mode="hybrid", k=50, candidates=50)`; load each distinct model once, recording load seconds and RSS increase (`psutil.Process().memory_info().rss`); warm-up: score the first item once with every variant, not counted; then for each item, in `bench_order`, time `reranker.score(question, passages)` with `time.perf_counter`; then the three fixed questions (their own fused candidates) once per variant, top score recorded. Recall@5 / MRR in the bench ignore partial-chunk flags, for every variant alike (say so in `meta`). Peak memory: `psutil.Process().memory_info().peak_wset` where present, else `None` (per-variant peak is not separable in one interleaved process; the per-model load RSS is reported instead).

- [ ] **Step 4: Run tests and a smoke bench**

Run: `uv run pytest && uv run ruff check . && uv run ruff format --check .`
Expected: all pass.
Run: `uv run navigator eval rerank-bench --split dev --limit 2 --variants bge-reranker-v2-m3,bge-reranker-v2-m3-bf16` → files written, two table rows; then delete those smoke files.

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/eval/rerank_bench.py backend/navigator/eval/cli.py backend/navigator/eval/retrieval.py backend/tests/eval/test_rerank_bench.py backend/tests/eval/test_retrieval_eval.py
git commit -m "feat(eval): rerank benchmark of reranker variants; compare on MRR"
```

---

### Task 3: Progress hook, `candidates` and `stage` events, latency marks

**Files:**
- Modify: `backend/navigator/retrieval/search.py` (`Retriever.search(..., progress=None)`)
- Modify: `backend/navigator/answer/graph.py` (state `t0`, `marks`; events; `AnswerResult.marks_ms`)
- Modify: `backend/navigator/api/routes_ask.py` (SSE for the two events; module docstring)
- Modify: `backend/navigator/answer/cli.py` (print first passages / first token)
- Modify: `backend/tests/answer/test_graph.py`, `backend/tests/test_api_ask.py`, `backend/tests/retrieval/test_search_db.py`

**Interfaces:**
- Produces:
  - `Retriever.search(..., progress: Callable[[dict], None] | None = None)`: in `hybrid_rerank` only, after fusion: `progress({"candidates": [Hit, ...]})` with the fused top `k` (`relevance=None`, `score` = RRF score, rank 1..), then `progress({"stage": "rerank"})`; before the expansion `progress({"stage": "expand"})`.
  - Graph: `retrieve` sets `t0 = time.perf_counter()` in state and passes `progress=` to the retriever; it writes `{"candidates": hits}` and `{"stage": name, "t_ms": ms_since_t0}` to the stream writer; `grade` and `generate` write `{"stage": "grade"|"generate", "t_ms": ...}` when they start.
  - Marks (ms since `t0`, rounded to 2 decimals) in state `marks`: `first_candidates_ms` (on `candidates`), `first_passages_ms` (when `passages` is written), `first_token_ms` (first emitted delta of the first attempt that emits one). `AnswerResult.marks_ms: dict[str, float] = {}`.
  - `stream_answer` yields `{"event": "candidates", "hits": [...]}` and `{"event": "stage", "stage": str, "t_ms": float}`.
  - SSE: `event: candidates` data `{"hits": [hit.model_dump()...]}`; `event: stage` data `{"stage", "t_ms"}`.

- [ ] **Step 1: Write the failing tests.** In `test_graph.py` the `StubRetriever.search` calls `options.get("progress")` when given (candidates = its 8 hits with `relevance=None`, then stage `rerank`), and records options without `progress`. Update the two existing option tests to compare options minus `progress`. New tests:

```python
def test_stream_shows_candidates_and_stages_before_passages():
    graph = build_answer_graph(StubRetriever(0.9), StubModel("Deployers must do it [2]."), threshold=0.1)
    names = [e["event"] for e in stream_answer("Who?", "en", graph)]
    assert names[:4] == ["candidates", "stage", "passages", "stage"]
    stages = [e for e in stream_answer("Who?", "en", graph) if e["event"] == "stage"]
    assert [s["stage"] for s in stages] == ["rerank", "generate"]
    assert all(s["t_ms"] >= 0 for s in stages)


def test_answer_records_marks_in_order():
    result, _ = run(0.9, "Deployers must do it [2].")
    m = result.marks_ms
    assert m["first_candidates_ms"] <= m["first_passages_ms"] <= m["first_token_ms"]
    assert set(result.timings_ms) == {"rerank", "generate"}  # marks are not timings


def test_no_first_token_when_the_model_abstains():
    result, _ = run(0.9, "NO_ANSWER")
    assert "first_token_ms" not in result.marks_ms and "first_passages_ms" in result.marks_ms
```

In `test_api_ask.py`: the stub calls `progress` too; `test_ask_streams_candidates_and_stages` asserts the SSE sequence starts `candidates`, `stage` (`{"stage": "rerank", ...}`), `passages`, and that `final` carries `marks_ms` with `first_passages_ms`. In `test_search_db.py` (marker `db`): `test_progress_reports_candidates_then_rerank` (hybrid_rerank on the test index: first call has `candidates` with `len <= 8` and every `relevance is None`; second is `{"stage": "rerank"}`) and `test_progress_reports_short_fused_list` (a query matching few chunks, e.g. `"zzzz qqqq"`, with `k=8`: no exception, `candidates` length equals the fused count).

- [ ] **Step 2: Run to see them fail**

Run: `uv run pytest tests/answer/test_graph.py tests/test_api_ask.py -v`
Expected: FAIL (no `candidates` events, no `marks_ms`).

- [ ] **Step 3: Implement** as in Interfaces. `Hit` objects for candidates reuse `rows` already loaded for the fused top `candidates`. `stream_answer` maps the new custom-stream chunks (`"candidates"`, `"stage"`) like the existing ones. `navigator ask` prints `first passages X s, first token Y s` (or `no answer text`) after the timings.

- [ ] **Step 4: Run all tests**

Run: `uv run pytest -m "db or corpus or not (db or corpus)" && uv run ruff check . && uv run ruff format --check .`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/retrieval/search.py backend/navigator/answer/graph.py backend/navigator/api/routes_ask.py backend/navigator/answer/cli.py backend/tests
git commit -m "feat(answer): provisional candidates, step events and latency marks"
```

---

### Task 4: Marks in answer runs and in the report

**Files:**
- Modify: `backend/navigator/eval/answers.py` (`AnswerItemResult.marks_ms`, metrics)
- Modify: `backend/navigator/eval/report.py` (two cells in the answer table)
- Modify: `backend/tests/eval/test_answers.py`, `backend/tests/eval/test_report.py`

**Interfaces:**
- Consumes: `AnswerResult.marks_ms` (Task 3).
- Produces: `AnswerItemResult.marks_ms: dict[str, float] = Field(default_factory=dict)`; `answer_metrics` adds `first_candidates_p50_ms`, `first_candidates_p95_ms`, `first_passages_p50_ms`, `first_passages_p95_ms`, `first_token_p50_ms`, `first_token_p95_ms`, each over the items that have the mark, `None` when none has it. Report answer table: columns `first passages s (p50/p95)` and `first token s (p50/p95)` after `p95 s`, cell `"11.8 / 13.0"` or `–`.

- [ ] **Step 1: Write the failing tests**

```python
def test_first_token_metrics_skip_items_without_a_token():
    a = item("a1").model_copy(update={"marks_ms": {"first_passages_ms": 100.0, "first_token_ms": 300.0}})
    b = item("a2").model_copy(update={"marks_ms": {"first_passages_ms": 200.0}})
    m = answer_metrics([a, b], 0.0)
    assert m["first_token_p50_ms"] == 300.0
    assert m["first_passages_p50_ms"] == 150.0


def test_runs_without_marks_load_and_report_none():
    m = answer_metrics(ITEMS, 0.0)
    assert m["first_token_p50_ms"] is None and m["first_candidates_p95_ms"] is None
```

In `test_report.py`: `test_report_shows_dash_for_runs_without_marks` (the existing answer-run fixture renders `–` in both new cells) and one with marks present rendering `"0.1 / 0.2"`-style cells.

- [ ] **Step 2: Run to see them fail**

Run: `uv run pytest tests/eval/test_answers.py tests/eval/test_report.py -v`
Expected: FAIL.

- [ ] **Step 3: Implement**; `run_answer_eval` copies `result.marks_ms` into each item.

- [ ] **Step 4: Run all tests**, then `uv run navigator eval report` and check `git diff eval/results/README.md` only adds the two columns (old runs show `–`).

Run: `uv run pytest && uv run ruff check . && uv run ruff format --check .`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add backend/navigator/eval/answers.py backend/navigator/eval/report.py backend/tests/eval eval/results/README.md
git commit -m "feat(eval): time to first passages and first token in answer runs"
```

---

### Task 5: Ask tab — provisional list, current step, seconds counter

**Files:**
- Modify: `frontend/src/ask.ts` (event types, `Stage`, `stageText`, `marks_ms`)
- Modify: `frontend/src/AskView.tsx`
- Modify: `frontend/src/styles.css`
- Modify: `frontend/src/ask.test.ts`

**Interfaces:**
- Consumes: SSE `candidates` `{hits}`, `stage` `{stage, t_ms}`, `final.marks_ms` (Task 3).
- Produces: `type Stage = "rerank" | "expand" | "grade" | "generate"`; `AskEvent` gains `{ event: "candidates"; data: { hits: Hit[] } }` and `{ event: "stage"; data: { stage: Stage; t_ms: number } }`; `AnswerResult.marks_ms?: Record<string, number>`; `stageText(stage: Stage | null): string` → `null` "Finding the relevant provisions", `rerank` "Re-ranking the passages", `expand` "Following cross-references", `grade` "Checking the sources", `generate` "Writing the answer".

- [ ] **Step 1: Write the failing tests** in `ask.test.ts`: `stageText` for all five inputs (exact strings above); `ask` delivers `candidates`, `stage`, `passages`, `final` in order from an SSE body containing them.

- [ ] **Step 2: Run to see them fail**

Run: `cd frontend && npm test`
Expected: FAIL (`stageText` missing).

- [ ] **Step 3: Implement.** AskView: state `provisional: boolean`, `stage: Stage | null`, `startedAt` (ref, set on submit) and a 100 ms interval updating `elapsed` while `busy`, cleared on `done`/`error`/unmount/new question. `candidates` → `setHits(hits)`, `setProvisional(true)`; `passages` → `setHits`, `setProvisional(false)`; `stage` → `setStage`. While busy and no answer text: status line `{stageText(stage)}… {seconds(elapsed)}` (keeps `MODEL_HINT` text for `generate` with a grader). Sources panel while provisional: a note "Provisional order — re-ranking…" above the list, list class `provisional` (dimmed, `opacity: .55`), no relevance, no "Cited"/"Not used" tags; citation chips stay disabled until `passages`. Final timings line adds "Passages after **X s**" from `marks_ms.first_passages_ms` when present. Abort guard (`own.signal.aborted`) covers the new events like the old ones.

- [ ] **Step 4: Run tests and build**

Run: `npm test && npm run build`
Expected: all pass, type-check clean.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/ask.ts frontend/src/AskView.tsx frontend/src/styles.css frontend/src/ask.test.ts
git commit -m "feat(ui): provisional passages, current step and elapsed time in Ask"
```

---

### Task 6: Rule, benchmark, quality runs, adoption, docs

Long machine runs go in the background; Ollama models are unloaded (`ollama stop gemma4:26b`) before timing runs that do not need them. Every run is from a clean tree (committed code), so `git_sha` has no `-dirty`.

- [ ] **Step 1: Commit the rule.** Append to `eval/results/notes.md` "## Phase D: the rule for a faster reranker (fixed 2026-12-11, before any run)" with the rule of the spec §2 verbatim, plus: `dev` and `test` retrieval runs are without expansion, both languages, fp32 and the variant run fresh at the same commit (stored runs predate golden v3 items); answer runs use the product settings (expansion pin 3 in English). `git commit -m "data(eval): phase D adoption rule for the reranker, before the runs"`.

- [ ] **Step 2: Bench.** `uv run navigator eval rerank-bench --split dev` (all keys; ~70 min). Write the table in `notes.md` "## Phase D: reranker benchmark on dev": per variant p50/p95 ms, speed-up, load s, load RSS, Spearman, same top 8, same top 5 order, recall@5, MRR, the three fixed-question top scores; list the candidates by the rule (≥ 1.20 speed-up, France < 0.05), fastest first. Commit `data(eval): rerank benchmark on dev` with `eval/results/rerank-bench/`.

- [ ] **Step 3: If no candidate**, write "fp32 stays" in `notes.md`, skip to Step 7 (the two fp32 answer runs are still made for the latency before/after).

- [ ] **Step 4: Dev retrieval.** `uv run navigator eval retrieval --split dev --out ../eval/results/phase-d/dev-fp32.json` and `... --reranker <key> --out ../eval/results/phase-d/dev-<key>.json`; `eval compare` with `--key recall@5` and `--key mrr`. Count items whose top 8 differs (content or order) from the two files. Fail → next candidate, same step.

- [ ] **Step 5: Dev answers.** Two fp32 runs: `uv run navigator eval answers --split dev --out ../eval/results/answers/dev-gemma4-26b-c50-xpin3.json` and `--out ...-xpin3-run2.json`. If Step 4 found any changed top 8: `RERANKER=<key> uv run navigator eval answers --split dev --out ...-xpin3-<key>.json`; apply the rule (counts against the lower fp32 run minus one; Wilson / bootstrap intervals of citation precision and recall overlap both fp32 runs).

- [ ] **Step 6: Test, once.** `eval retrieval --split test` fp32 and the variant (`eval/results/phase-d/test-*.json`); `eval compare` on recall@5 (lost ≤ gained) and MRR (interval contains 0). Pass → `Settings.reranker` default becomes the key (comment cites `notes.md`); if the key is ONNX, `docs/SETUP.md` makes the extra and the export part of the setup, and CI is unchanged because fast tests never load a reranker and the retrieval gate is not active (write that in `notes.md`). Fail → fp32 stays, reported as measured.

- [ ] **Step 7: Latency before/after.** If a variant was adopted, one `dev` answer run with it as default (it is the Step 5 variant run when one was made). `notes.md` table: first candidates, first passages, first token, total (p50 / p95) for fp32 (both runs) and the adopted default. `uv run navigator eval report`.

- [ ] **Step 8: Docs.** `docs/STATUS.md` (phase D outcome, last update), `docs/ROADMAP.md` (phase D done rows), `docs/MODELS.md` (measured speed of the default), `README.md` latency line only from the committed runs, `CLAUDE.md` (commands `index export-reranker`, `eval rerank-bench`, `eval compare --key mrr`; current plan pointer). `uv run pytest` and `npm test` green.

```bash
git add eval/results docs README.md CLAUDE.md backend/navigator/config.py
git commit -m "data(eval): phase D runs; reranker default and perceived latency"
```

---

### Task 7: End-to-end check and recap for the author

- [ ] **Step 1:** Start Ollama, the API (`uv run uvicorn navigator.api.main:app`) and the UI (`npm run dev`). With `curl -N` on `/v1/ask` (English and Italian questions from the examples, plus "What is the capital of France?"), record the event sequence and `t_ms` of `candidates`, `stage`, `passages`, first `token`, `final`.
- [ ] **Step 2:** Drive the Ask tab once (browser if available, otherwise the curl transcript) and check: provisional list dimmed with its note within ~0.1 s, step label and counter moving, list replaced by the reranked passages, answer streaming, citations clickable, abstention for the France question.
- [ ] **Step 3:** Final whole-branch review by a fresh reviewer; fix what it confirms; tests green.
- [ ] **Step 4:** Recap in Italian for the author: what changed, the bench table, the rule's outcome, the four latencies before/after, what the demo now shows, what is left (guided assessment, MCP server, repo cleanup, Pages + video).
