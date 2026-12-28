# Frontend

The web UI of AI Act Navigator: Vite + React + TypeScript, plain CSS, no component library.

Three tabs.

**Architecture**: the pipeline as clickable blocks, with live figures from `GET /v1/system`,
and one provision as it is stored (embedded text, vector, full-text lexemes, cross-references).

**Ask**: a question (English or Italian) gets an answer written by the local model only
from the retrieved provisions. The answer streams in; every citation is a chip that opens
the provision's text in the list of retrieved provisions (cited ones marked, recitals marked
not binding, each with its relevance). When the provisions do not answer, the tab says so
and why (no relevant provision, the model found no answer, or the citation check failed).
With the source check on (`ANSWER_GRADE=filter` or `partial` for the API), provisions it found unhelpful
are dimmed and marked "Not used", and an answer that covers only part of the question says
what the provisions do not say.
While the answer is prepared, a live view shows the LangGraph nodes (the active one
highlighted, each finished one with its time) and the steps inside them, each with one line
on what happens there and the facts the stream carries (candidates scored, references
followed, whether the model had to be loaded, chunks streamed); it never predicts a
duration. Once the answer is done it folds into the path the graph took.
Errors name the fix: API not running, or Ollama not running.

**Search explorer**: a question runs against two retrieval configurations side by side (mode, contexts on/off, number of
candidates), so their results can be compared. Each result shows:

- **relevance %**: the cross-encoder (`bge-reranker-v2-m3`) score of the question against
  the passage. In `hybrid_rerank` it is the score the results are ranked by; in the other
  modes it is computed for the shown results only and does not reorder them.
- **cosine**: raw similarity of the question and passage embeddings. Not a percentage:
  with e5, questions the corpus cannot answer still score about 0.73.
- the rank score of the mode, the provision id, the heading and the passage (click to
  expand), and `↔ B #n` when the other column returned the same passage.

Each column shows how long every step took. The assessment flow comes later and grows
from this code.

## Run

```
cd backend && uv run uvicorn navigator.api.main:app     # API on :8000
cd frontend && npm install && npm run dev               # http://localhost:5173
```

The Vite dev server forwards `/v1/*` to the API. Columns with contexts on need the
`e5-base+ctx` index (see `docs/SETUP.md`).

## Code

- `src/api.ts`: types and the `GET /v1/search` client (`ApiError` for failures).
- `src/ask.ts`: the `POST /v1/ask` Server-Sent Events client and pure helpers (event
  parsing, citation splitting, abstention reasons); `src/AskView.tsx`: the Ask tab.
- `src/logic.ts`: pure helpers (error text, cross-column ranks, timings, formatting, the
  guard that drops stale responses), unit-tested in `src/*.test.ts`.
- `src/ArchitectureView.tsx`, `src/architecture.ts`, `src/system.ts`: the Architecture tab.
- `src/LiveProgress.tsx`, `src/TracePanel.tsx`: the live view and the trace under an answer.
- `src/App.tsx` (tabs), `src/SearchExplorer.tsx`, `src/SearchColumn.tsx`,
  `src/ResultCard.tsx`, `src/styles.css`: the pages.

`npm test` runs the unit tests; `npm run build` type-checks and builds to `dist/`.

## Static showcase

`npm run build:showcase` builds the same UI for GitHub Pages, into `dist-showcase/`. There is
no API behind it: `src/replay.ts` answers the `/v1` calls from the files in `showcase/`,
recorded by `navigator showcase record`, and sends each recorded event at the time it
arrived. The free question, the fault switches and the search explorer are left out; a
Results tab (`src/ResultsView.tsx`) shows the numbers of `navigator showcase results`.
