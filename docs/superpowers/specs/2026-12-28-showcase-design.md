# Static showcase: the real UI, replaying recorded answers

Short design, 2026-12-28. The author chose, in conversation: a static showcase on GitHub
Pages (not an online demo), built from the real interface, MIT licence, published to `main`
the same day.

## Why

The repository is public but there is nothing to open: seeing an answer needs an 18 GB model
and a local setup. A visitor should see in two minutes how a cited answer is made, how long
each step takes and what the measurements say.

## Approaches

| Approach | Trade-off |
|---|---|
| **The real UI replaying recorded sessions (chosen)** | Shows the graph, the times, the citations and the trace with the product's own components; no free questions |
| A plain page with text and screenshots | Quicker, but shows results instead of the mechanism, and ages apart from the product |
| An online demo | Needs hosting, a hosted model measured again, limits and a privacy notice; phase 2, may cost money |

## What is built

- `navigator showcase record` asks a running local API every scenario of
  `demo/scenarios.json` and stores the Server-Sent Events as they arrive, with their times,
  in `frontend/showcase/sessions/`; it also stores `/v1/system` and a few provisions.
- `navigator showcase results` writes `frontend/showcase/results.json` from committed run
  files; no number is typed by hand.
- `npm run build:showcase` builds the UI in the mode `showcase`: a replay answers the UI's
  `/v1` calls from those files, at the recorded pace. The components are the product's.
- In this mode: no free question, no fault switches, no search explorer; a notice says that
  the answers are recorded, when and on what; a button skips the wait; a Results tab.
- A GitHub Actions workflow publishes it to Pages from `main`.

## Honesty rules

Recorded answers are never edited. The page says "recorded", with the date. The synthetic
golden set is named next to every number. "Informational, not legal advice" stays on every
page. EU texts keep their attribution. The weak cases stay in (the Italian miss, the faults).

## Non-goals

Free questions, any server, analytics, the guided assessment, other laws.
