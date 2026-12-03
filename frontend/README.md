# Frontend

The web UI of AI Act Navigator: Vite + React + TypeScript, plain CSS, no component library.

For now it is one page, the **search explorer**: a question (English or Italian) runs
against two retrieval configurations side by side (mode, contexts on/off, number of
candidates), so their results can be compared. Each result shows:

- **relevance %**: the cross-encoder (`bge-reranker-v2-m3`) score of the question against
  the passage. In `hybrid_rerank` it is the score the results are ranked by; in the other
  modes it is computed for the shown results only and does not reorder them.
- **cosine**: raw similarity of the question and passage embeddings. Not a percentage:
  with e5, questions the corpus cannot answer still score about 0.73.
- the rank score of the mode, the provision id, the heading and the passage (click to
  expand), and `↔ B #n` when the other column returned the same passage.

Each column shows how long every step took. The detailed UI (answers with citations,
provision viewer, assessment) comes later and grows from this code.

## Run

```
cd backend && uv run uvicorn navigator.api.main:app     # API on :8000
cd frontend && npm install && npm run dev               # http://localhost:5173
```

The Vite dev server forwards `/v1/*` to the API. Columns with contexts on need the
`e5-base+ctx` index (see `docs/SETUP.md`).

## Code

- `src/api.ts`: types and the `GET /v1/search` client (`ApiError` for failures).
- `src/logic.ts`: pure helpers (error text, cross-column ranks, timings, formatting, the
  guard that drops stale responses), unit-tested in `src/*.test.ts`.
- `src/App.tsx`, `src/SearchColumn.tsx`, `src/ResultCard.tsx`, `src/styles.css`: the page.

`npm test` runs the unit tests; `npm run build` type-checks and builds to `dist/`.
