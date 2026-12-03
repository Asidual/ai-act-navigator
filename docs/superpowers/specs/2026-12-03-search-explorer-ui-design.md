# Search explorer UI — design (short)

Date: 2026-12-03 · Status: approved by the author (relevance added the same day)

## Intent

The first piece of the portfolio web UI (spec section 6: TypeScript + React). For now a
simple page to explore retrieval by hand: type a question and see which provisions come
back, comparing two retrieval configurations side by side. Right now the main use is to see
how dense search with contexts compares with hybrid + rerank, the question the contextual
ablation left open. The detailed UI (chat, answers with citations, provision viewer,
assessment flow) comes later and grows from this code.

## Goals

- One page: a question, a language (EN/IT), the number of results `k`, and two result
  columns. Each column has its own mode (`dense`, `lexical`, `hybrid`, `hybrid_rerank`),
  contexts on/off, and number of candidates.
- Each result shows rank, provision id, heading, score and chunk text (long texts clamped,
  click to expand), plus a marker when the same chunk is also in the other column, with its
  rank there.
- Each result shows a **relevance %**: the cross-encoder (`bge-reranker-v2-m3`) score of
  the question against the chunk, 0-100 %. In `hybrid_rerank` it is the rerank score; in the
  other modes it is computed for the `k` shown results only (it does not reorder them) and
  can be switched off per column (~2 s for 8 results on CPU). Next to it, the raw **cosine
  similarity** of the question and chunk embeddings (in the column's index), labelled as
  raw, not a percentage.
- Each column shows its timings (`embed`, `dense`, `lexical`, `fuse`, `rerank`, total) and
  its own loading state: `hybrid_rerank` takes 5-13 s, the other modes well under 1 s.
- The page shows the legal notice ("Informational, not legal advice") and the corpus
  version (`02024R1689-20260727`, AI Act as amended by the Digital Omnibus on AI).

Why relevance and not cosine as the percentage (measured 2026-12-03, top 5 per question):
the e5 cosine is 0.85-0.88 for questions the corpus answers and still 0.73-0.74 for "What is
the capital of France?", so as a percentage it would read "73 % similar" for nonsense; the
reranker gives 0.73-0.99 against 0.00 for the same questions.

## Non-goals (for now)

Generated answers and citations (milestone 1b), opening the full text of a provision,
a relevance judgment by an LLM (the author's idea for a later intermediate layer: a local
model such as `gemma4:26b` grading each source against the question, between retrieval and
the answer; it also feeds abstention in milestone 1b),
saving or sharing queries, a component library or design system, deployment to GitHub
Pages, any authentication.

## Anti-goals

- Hiding or prettifying the numbers: ranks, scores and timings stay visible as they are.
- Anything that needs Docker, a paid service or a hosted model.

## Constraints

- Zero cost; runs locally next to `uv run uvicorn navigator.api.main:app` on `:8000`.
- Repository content in English, so the UI text is in English; questions can be in
  Italian or English.

## Approaches

| Approach | Trade-off | Verdict |
|---|---|---|
| Vite + React + TypeScript in `frontend/`, plain CSS; the Vite dev server forwards `/v1/*` to FastAPI | Small, static build (fits the GitHub Pages showcase later), no CORS setup in development | **Chosen** |
| Next.js | Server rendering not needed here; static export for GitHub Pages adds friction | Dropped |
| Static HTML page served by FastAPI, no React | Not part of the portfolio UI; would be thrown away | Dropped |

Layout chosen by the author: **two columns side by side** (each with its own settings),
rather than a single column you re-run.

## Decided

- Backend: `/v1/search` gains `contextual: bool = False` (search the `<embedder>+ctx`
  index) and `candidates: int = 50` (5-100). One `Retriever` per index, sharing the
  embedder, the reranker and the connection.
- Frontend in `frontend/` (Vite + React + TypeScript, npm, plain CSS), one page, no router.
- `Hit` gains `relevance: float | None` (0-1) and `cosine: float | None`; `/v1/search`
  gains `relevance: bool = True`. `Retriever.search(..., relevance=False)` keeps the eval
  runs unchanged.
- Defaults: left column `hybrid_rerank`, 50 candidates, no contexts; right column `dense`
  with contexts.

## Builder's calls (Claude's proposals, open to correction)

- If the `+ctx` index is missing, the API answers 409 with a message naming the
  `index build --contexts` command, instead of returning an empty list; the column shows it.
- The two columns are requested in parallel. They share one CPU, so timings can be a little
  higher than in the eval runs.
- Checks: a backend API test for `contextual`/`candidates` and the 409 case; on the
  frontend, `tsc` + `vite build` and a few Vitest unit tests for the pure logic
  (cross-column matching, total time). CI gets a `frontend` job running
  `npm ci && npm run build && npm test`.
- Docs: `docs/SETUP.md` (Node 24 / npm, how to start the UI), `CLAUDE.md` (commands,
  layout), `frontend/README.md`, `docs/STATUS.md`.
