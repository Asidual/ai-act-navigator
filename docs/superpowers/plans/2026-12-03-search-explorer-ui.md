# Search Explorer UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A one-page React app that runs a question against two retrieval configurations
side by side, showing each source's relevance %, backed by `/v1/search` extended with
`contextual`, `candidates` and `relevance`.

**Architecture:** FastAPI keeps one `Retriever` per index (`e5-base`, `e5-base+ctx`) sharing
embedder, reranker and connection; `/v1/search` picks one by `contextual` and answers 409
when that index has no embeddings. `frontend/` is a Vite + React + TypeScript app; the Vite
dev server forwards `/v1/*` to `http://127.0.0.1:8000`. Pure logic (API client, error text,
cross-column matching, stale-response guard) lives in small `.ts` modules tested with
Vitest; components stay thin.

**Tech Stack:** Python 3.13, FastAPI, pytest · Node 24, npm, Vite, React, TypeScript,
Vitest, plain CSS.

**Spec:** `docs/superpowers/specs/2026-12-03-search-explorer-ui-design.md`

## Global Constraints

- Zero cost; no Docker; nothing hosted. Runs next to `uv run uvicorn navigator.api.main:app` on `:8000`.
- Repository content and UI text in English; questions may be Italian or English.
- Ranks, scores and timings are shown as returned — no rounding beyond display formatting
  (scores 3 decimals, timings whole ms), no hiding.
- Legal notice text: `Informational, not legal advice`. Corpus version: `02024R1689-20260727`
  (AI Act as amended by the Digital Omnibus on AI).
- No component library, no router, no state library.
- Git: every commit needs the author's OK (CLAUDE.md). Before Task 1, the pending work from
  `docs/STATUS.md` (lexical fix, contexts, `+ctx` runs, docs) is committed first, with OK.
- Files with LF line endings (`.gitattributes`).

## Review Focus

- `+ctx` index not built: a column with contexts on must show the 409 message naming the
  build command, not an empty list → API test in Task 1, error-text test in Task 2.
- API not running: the Vite proxy answers 5xx with an empty body or `fetch` throws; the
  column must say how to start the API → `describeError` tests in Task 2.
- A slow `hybrid_rerank` response arriving after a newer question was sent must not overwrite
  the newer results → `createLatest` test in Task 2, used by every column in Task 3.
- Blank or whitespace-only question: lexical search turns it into an empty tsquery; the UI
  must not send it → `canSearch` test in Task 2.
- Relevance off, or lexical mode with a missing dense index: `relevance`/`cosine` are
  `null`; the card shows `—`, never `0 %` or `NaN %` → `formatRelevance` test in Task 2.
- A query with no hits (e.g. lexical on stop words only): the column says `No results`
  instead of staying blank → covered by the manual check in Task 3 Step 4.

---

### Task 1: `/v1/search` with `contextual`, `candidates`, relevance and a 409 for a missing index

**Files:**
- Modify: `backend/navigator/index/db.py` (add `has_embeddings`)
- Modify: `backend/navigator/retrieval/search.py` (add `Retriever.has_index`)
- Modify: `backend/navigator/api/routes_search.py`
- Test: `backend/tests/test_api_search.py`, `backend/tests/index/test_db.py`

**Interfaces:**
- Produces: `has_embeddings(conn: psycopg.Connection, model: str) -> bool` (any row in
  `embeddings` with that `model`).
- Produces: `Retriever.has_index(self) -> bool` → `has_embeddings(self.conn, self.index_model)`.
- Produces: `Hit.relevance: float | None = None` (reranker score, 0-1) and
  `Hit.cosine: float | None = None` (`1 - (embedding <=> query vector)` under
  `index_model`; `None` when the chunk has no embedding there).
- Produces: `Retriever.search(..., relevance: bool = False)`. In `hybrid_rerank`,
  `relevance` = the rerank score whatever the flag. Otherwise, when the flag is set and a
  reranker exists, score the top `k` hits' texts with it (timing key `relevance`) without
  reordering. `cosine` is filled for all modes when the index has embeddings (one query
  over the `k` ids; embed the question if the mode did not). Defaults keep eval runs as
  they are. The CrossEncoder applies a sigmoid for this single-label model, so scores are
  already 0-1.
- Produces: `get_retriever(contextual: bool = Query(False)) -> Retriever` — the FastAPI
  dependency; builds embedder, reranker and connection once (cached helper) and caches one
  `Retriever` per `contextual` value with `index_model=f"{settings.embedder}+ctx"` when true.
- Produces HTTP: `GET /v1/search?q&lang&mode&k&contextual=false&candidates=50&relevance=true`,
  `candidates` in 5..100; response `SearchResult` unchanged; `409 {"detail": "..."}` when
  `mode != "lexical"` and `not retriever.has_index()`. Detail text:
  `Index '<index_model>' has no embeddings. Build it with: uv run navigator index build --embedder <embedder>` followed by
  ` --contexts ../corpus/contexts/ollama_chat_gemma4-26b.jsonl` when contextual.

- [ ] **Step 1: Write the failing tests** in `tests/test_api_search.py`. Make the stub take
  `contextual` and record calls; override with
  `app.dependency_overrides[get_retriever] = lambda contextual=False: StubRetriever(contextual, has_index=...)`.
  - `test_search_passes_candidates`: `candidates=20` → stub's `search` got `candidates == 20`.
  - `test_search_contextual_uses_ctx_retriever`: `contextual=true` → stub built with `contextual is True`.
  - `test_search_rejects_bad_candidates`: `candidates=4` and `candidates=101` → 422.
  - `test_search_409_when_index_missing`: stub `has_index=False`, `mode=dense`,
    `contextual=true` → 409, `"index build" in detail` and `"--contexts" in detail`.
  - `test_lexical_ignores_missing_index`: stub `has_index=False`, `mode=lexical` → 200.
  - `test_search_passes_relevance`: default → stub got `relevance is True`; `relevance=false` → `False`.
- [ ] **Step 1b: Write the failing db tests** in `tests/retrieval/test_search_db.py`
  (marker `db`, `hash-64` embedder, a stub reranker returning `0.25` per text):
  - `test_relevance_scores_shown_hits_without_reordering`: `mode="dense", relevance=True`
    → every hit has `relevance == 0.25`, ranks/order identical to `relevance=False`, and
    `"relevance" in timings_ms`.
  - `test_relevance_off_leaves_none`: `relevance=False`, `mode="hybrid"` → all `relevance is None`.
  - `test_cosine_filled_and_bounded`: `mode="lexical"` → every hit has `-1 <= cosine <= 1`.
  - `test_rerank_mode_relevance_is_rerank_score`: `mode="hybrid_rerank"` → `relevance == score`.
  Existing tests keep passing with the new stub.
- [ ] **Step 2: Write the failing db test** `test_has_embeddings` in `tests/index/test_db.py`
  (marker `db`): after storing one embedding under `"hash-64"`,
  `has_embeddings(conn, "hash-64") is True` and `has_embeddings(conn, "hash-64+ctx") is False`.
- [ ] **Step 3: Run** `uv run pytest tests/test_api_search.py -q` → FAIL (unknown params / no 409).
- [ ] **Step 4: Implement** `has_embeddings`, `Retriever.has_index`, `Hit.relevance`/`cosine`,
  the `relevance` flag in `Retriever.search`, the new `get_retriever` and the route
  parameters (`candidates: int = Query(50, ge=5, le=100)`, `relevance: bool = True`),
  raising `HTTPException(409, detail)` before searching.
- [ ] **Step 5: Run** `uv run pytest -q` and `uv run pytest -m db tests/index/test_db.py -q`
  → PASS; `uv run ruff check . && uv run ruff format --check .` → clean.
- [ ] **Step 6: Smoke** with uvicorn running:
  `curl "localhost:8000/v1/search?q=emotion%20recognition&lang=en&mode=dense&contextual=true"`
  → 200 with hits, each with `relevance` and `cosine`.
- [ ] **Step 7: Commit (author's OK)** — `feat(api): relevance, +ctx index and candidates in search`.

### Task 2: Frontend skeleton, pure logic and CI job

**Files:**
- Create: `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`,
  `frontend/vite.config.ts`, `frontend/index.html`, `frontend/src/main.tsx`,
  `frontend/src/App.tsx` (placeholder heading only in this task)
- Create: `frontend/src/api.ts`, `frontend/src/logic.ts`
- Test: `frontend/src/logic.test.ts`, `frontend/src/api.test.ts`
- Modify: `.github/workflows/ci.yml` (job `frontend`), `.gitignore` (`frontend/node_modules/`, `frontend/dist/`)
- Modify: `docs/SETUP.md` (Node 24 / npm row in Tools; "Search explorer" run steps)

**Interfaces:**
- Produces (`api.ts`):
  - `type Mode = "dense" | "lexical" | "hybrid" | "hybrid_rerank"`, `type Lang = "en" | "it"`
  - `interface Hit { chunk_id: string; provision_id: string; heading: string; text: string; score: number; rank: number; relevance: number | null; cosine: number | null }`
  - `interface SearchResult { hits: Hit[]; timings_ms: Record<string, number> }`
  - `interface SearchParams { q: string; lang: Lang; k: number; mode: Mode; contextual: boolean; candidates: number; relevance: boolean }`
  - `class ApiError extends Error { status: number | null; body: unknown }`
  - `search(params: SearchParams, signal?: AbortSignal): Promise<SearchResult>` — GET
    `/v1/search` with all params; non-2xx → `ApiError(status, parsed JSON or null)`;
    a `fetch` rejection other than an abort → `ApiError(null, null)`.
- Produces (`logic.ts`):
  - `canSearch(q: string): boolean` — trimmed length 1..1000.
  - `describeError(status: number | null, body: unknown): string`
  - `otherRanks(hits: Hit[], other: Hit[]): Map<string, number>` — chunk_id → rank in `other`.
  - `totalMs(timings: Record<string, number>): number` — sum of values.
  - `createLatest(): { next(): number; isLatest(id: number): boolean }`
  - `formatRelevance(r: number | null): string` — `null` → `"—"`, else whole percent, `0.993` → `"99 %"`.
  - `formatCosine(c: number | null): string` — `null` → `"—"`, else 3 decimals.
- Constants: `API_HINT = "API not reachable. Start it from backend/ with: uv run uvicorn navigator.api.main:app"`.

- [ ] **Step 1: Scaffold** by hand (the folder is not empty, so no `npm create`):
  `npm install react react-dom` and
  `npm install -D vite @vitejs/plugin-react typescript @types/react @types/react-dom vitest`.
  Scripts: `dev` = `vite`, `build` = `tsc --noEmit && vite build`, `test` = `vitest run`.
  `vite.config.ts`: React plugin, `server.proxy` for `/v1` and `/health` →
  `http://127.0.0.1:8000`; `tsconfig` strict, `jsx: react-jsx`, `moduleResolution: bundler`.
- [ ] **Step 2: Write the failing tests** (`logic.test.ts`):
  - `canSearch`: `""`, `"   "` and 1001 chars → false; `"FRIA"` → true.
  - `describeError(null, null)` and `describeError(502, null)` and `describeError(500, null)` → `API_HINT`.
  - `describeError(409, {detail: "Index 'e5-base+ctx' has no embeddings. Build it with: …"})` → that detail string.
  - `describeError(422, {detail: [{msg: "Input should be 'en' or 'it'"}]})` → `"Invalid request: Input should be 'en' or 'it'"`.
  - `describeError(418, {})` → `"HTTP 418"`.
  - `otherRanks([a, b], [b', c])` where `b'` has `b`'s chunk_id and rank 1 → map `{b.chunk_id: 1}`, no entry for `a`.
  - `totalMs({embed: 40, dense: 4.6})` → `44.6`; `totalMs({})` → `0`.
  - `createLatest`: `const g = createLatest(); const a = g.next(); const b = g.next();` → `g.isLatest(a) === false`, `g.isLatest(b) === true`.
  - `formatRelevance(0.993)` → `"99 %"`, `formatRelevance(0)` → `"0 %"`, `formatRelevance(null)` → `"—"`;
    `formatCosine(0.86234)` → `"0.862"`, `formatCosine(null)` → `"—"`.
  `api.test.ts` (stub `globalThis.fetch` with `vi.fn`):
  - sends every param: URL contains `contextual=true` and `candidates=20`.
  - 409 with JSON body → rejects with `ApiError` whose `status === 409` and `body.detail` set.
  - `fetch` rejecting with `TypeError` → `ApiError` with `status === null`.
- [ ] **Step 3: Run** `npm test` → FAIL (modules missing).
- [ ] **Step 4: Implement** `api.ts` and `logic.ts` against the interfaces above.
- [ ] **Step 5: Run** `npm test` → PASS; `npm run build` → no type errors.
- [ ] **Step 6: CI** — job `frontend` in `ci.yml`: `runs-on: ubuntu-latest`,
  `defaults.run.working-directory: frontend`, `actions/setup-node@v4` with
  `node-version: 24`, `cache: npm`, `cache-dependency-path: frontend/package-lock.json`;
  steps `npm ci`, `npm run build`, `npm test`. Validate YAML by eye against the existing jobs.
- [ ] **Step 7: Docs** — `docs/SETUP.md`: Node row (version from `node --version`) and a
  "Search explorer" section: start the API, then `cd frontend && npm install && npm run dev`,
  open `http://localhost:5173`.
- [ ] **Step 8: Commit (author's OK)** — `feat(ui): frontend skeleton with search client`.

### Task 3: Search explorer page

**Files:**
- Create: `frontend/src/SearchColumn.tsx`, `frontend/src/ResultCard.tsx`, `frontend/src/styles.css`
- Modify: `frontend/src/App.tsx`, `frontend/src/main.tsx` (import styles)
- Modify: `frontend/README.md`, `CLAUDE.md` (layout line for `frontend/`, commands
  `npm run dev` / `npm test` / `npm run build`, scope `ui`), `docs/STATUS.md`

**Interfaces:**
- Consumes: everything Task 2 produces.
- Produces: `interface ColumnSettings { mode: Mode; contextual: boolean; candidates: number; relevance: boolean }`;
  `SearchColumn` props `{ query: SubmittedQuery | null; settings: ColumnSettings; onSettings(s: ColumnSettings): void; otherHits: Hit[]; onHits(h: Hit[]): void }`
  where `SubmittedQuery = { q: string; lang: Lang; k: number; seq: number }`;
  `ResultCard` props `{ hit: Hit; otherRank?: number }`.

Behaviour (from the spec, plus the builder's calls marked *):
- Header: title `AI Act Navigator · Search explorer`; question input (Enter submits),
  EN/IT toggle, `k` number input (1..50, default 8), Search button disabled unless `canSearch`.
- Two columns. Defaults: left `{mode: "hybrid_rerank", contextual: false, candidates: 50}`,
  right `{mode: "dense", contextual: true, candidates: 50}`, both `relevance: true`.
  Controls: mode select, `contexts` checkbox, candidates select (20, 50, 100), `relevance`
  checkbox (disabled and on in `hybrid_rerank`, where it comes free).
- A submit runs both columns in parallel. *Changing a column's settings re-runs only that
  column for the last submitted question.* Each run takes an id from that column's
  `createLatest()`; results whose id is not latest are dropped.
- Column states: idle (`Enter a question`), loading (`Searching…`, previous results greyed),
  error (`describeError` text), empty (`No results`), results.
- Timings line: each key in `timings_ms` order as `key N ms`, then `total N ms` (`totalMs`).
- `ResultCard`: rank, `provision_id` (monospace), **relevance %** as the prominent number
  with a thin bar (tooltip: `cross-encoder bge-reranker-v2-m3, question vs this passage`),
  `cosine 0.862` (tooltip: `raw embedding similarity; not a percentage — unrelated
  questions still score ~0.73`), rank score with 3 decimals, heading, text
  clamped to 4 lines with a click to expand/collapse; `↔ #n` badge when `otherRank` is set
  (from `otherRanks`).
- Footer: `Informational, not legal advice · corpus 02024R1689-20260727`.
- Layout: two equal columns side by side at ≥ 900 px, stacked below; system font, no
  external fonts or assets.

- [ ] **Step 1: Implement** `ResultCard`, `SearchColumn`, `App`, `styles.css` as above.
- [ ] **Step 2: Run** `npm run build` → no type errors; `npm test` → PASS.
- [ ] **Step 3: Manual check, happy path** — API on `:8000` (`+ctx` index built), `npm run dev`:
  question `Who must carry out a fundamental rights impact assessment?` (EN): both columns
  fill; left shows a `rerank` timing; `↔` badges appear on shared chunks; switching the right
  column to `hybrid` re-runs only it. Same with an Italian question and IT selected.
- [ ] **Step 4: Manual check, failure modes** — stop uvicorn → both columns show `API_HINT`;
  restart. Question `the of and` in `lexical` → `No results` or hits, never a blank column.
  Submit a question, then a second one before the rerank column finishes → only the second
  question's results remain. (If the `+ctx` index can be dropped safely on a scratch
  database, check the 409 text; otherwise rely on the Task 1 and Task 2 tests.)
- [ ] **Step 5: Docs** — `frontend/README.md` (what the page does, how to run, where the
  logic lives); `CLAUDE.md` layout and commands, scope `ui`; `docs/STATUS.md` (explorer done,
  detailed UI later).
- [ ] **Step 6: Commit (author's OK)** — `feat(ui): side-by-side search explorer`.
