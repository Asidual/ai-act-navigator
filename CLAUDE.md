# CLAUDE.md — AI Act Navigator

Guidance for Claude Code (and any contributor) working in this repository. Keep it current:
update it in the same commit as any change to rules, commands, layout or setup.

## What this is

A portfolio project: an assistant over EU AI and data regulation (AI Act as amended by the
Digital Omnibus on AI, later GDPR, NIS2, Italian Law 132/2025). Cited Q&A with abstention, and
a guided AI Act assessment with human confirmation. Quality, cost and latency are measured.

- Design (approved): `docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md`
- Current design: `docs/superpowers/specs/2026-12-28-showcase-design.md` (static showcase on
  GitHub Pages: the real UI replaying recorded answers). Before:
  `2026-12-21-golden-v5-design.md` (recital questions in `dev`) and
  `2026-12-21-answer-context-design.md` (12 passages with or without a recital cap: both
  candidates failed, the defaults stay at 8; from `docs/gap-analysis-2026-12-21.md`).
  Before: `docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md` (Italian
  diagnosis on translated `dev` pairs; paused at its checkpoint for the author). Interview
  demo: `2026-12-17-demo-transparency-design.md`, run sheet `docs/DEMO.md`. Last plan: `docs/superpowers/plans/2026-12-21-golden-v5.md` (answer context: `2026-12-21-answer-context.md`, Italian diagnosis: `2026-12-20-italian-diagnosis.md`, phase D: `2026-12-11-phase-d-latency.md`, phase C: `2026-12-08-phase-c-english-multi-hop.md`, 1b: `2026-12-03-m1b-cited-answers.md`, 1a: `2026-12-02-m1a-ai-act-retrieval.md`)
- Status and next steps: `docs/STATUS.md`
- Roadmap (path so far, weak points, next phases): `docs/ROADMAP.md`
- Setup on a new machine, every download listed: `docs/SETUP.md`
- Models used, their characteristics and measured speed: `docs/MODELS.md`

## Rules

- **Zero cost (phase 1):** no paid APIs, no paid hosting, no account with a payment method.
  Models run locally; hosted models only on free tiers after checking limits and terms.
- **No Docker on the author's machine.** Postgres + pgvector runs embedded via `pgembed`
  (`DATABASE_URL=embedded`, data in `.pgdata/`). `docker-compose.yml` exists for others/CI but
  is never started here.
- **Sources:** official texts only, fetched from the Publications Office Cellar API (never
  scrape eur-lex.europa.eu). Raw files are committed byte-exact; `corpus/manifest.json` holds
  their sha256.
- **No employer or client material** (code, data, prompts, names) anywhere in the repo.
- **Honest numbers:** every number in a README comes from a committed file in `eval/results/`.
  The golden set is frozen before tuning; tune on `dev`, report on `test`. The golden set is
  synthetic (written and judged by local models, not reviewed by a person) and every
  results table says so.
- **No Langfuse for now:** it needs Docker; it is added later on another machine. Until
  then `TRACE_LOG=<file>` makes the API append one JSON line per answer (off by default).
- **Language:** repository content in English; conversation with the author in Italian.
- **Git:** commit only with the author's OK; never push, force-push or rewrite history
  without explicit OK. The history was rewritten once (2026-12-18) to remove a third-party
  PDF; commit ids recorded before then map to the current ones in `eval/results/commit-map.md`.
- **Keep docs current:** when you download a model, add a tool or a dataset, update
  `docs/SETUP.md` (and `docs/MODELS.md` for a model); when a milestone step lands, update `docs/STATUS.md`.

## Commit messages (Conventional Commits)

`<type>(<scope>): <summary>` in English, imperative, ≤ 72 chars, body optional.

| Type | Use for |
|---|---|
| `feat` | new behaviour or capability |
| `fix` | bug fix |
| `refactor` | code change with no behaviour change |
| `test` | tests only |
| `docs` | documentation only (README, CLAUDE.md, docs/) |
| `data` | corpus, golden set, eval results, baselines |
| `chore` | tooling, dependencies, config, repo housekeeping |
| `ci` | GitHub Actions |
| `perf` | performance |

Scopes in use: `corpus`, `index`, `retrieval`, `answer`, `golden`, `eval`, `api`, `cli`, `ui`.

## Layout

```
backend/navigator/   Python package (uv project in backend/)
  corpus/            fetch (Cellar), parsers, cross-references, chunker, build
  index/             Postgres schema, embedders, indexing (pgembed or any Postgres URL)
  retrieval/         dense + lexical search, RRF fusion, cross-encoder rerank, expansion, recital cap
  answer/            cited answers: LangGraph graph, source grader, prompt, citation check, labels, trace log
  golden/            golden-set schema, writer + blind-judge generator, translation, audit, review
  eval/              retrieval and answer metrics, eval runs, report, regression gate, language pairs
  showcase.py        records sessions and writes the results for the static showcase
  api/               FastAPI app (/v1/search, /v1/ask as Server-Sent Events, /v1/system, /v1/provision)
backend/tests/       pytest; markers: db (needs Postgres), corpus (needs raw files)
frontend/            web UI: Vite + React + TypeScript (Architecture, Ask with trace, search explorer)
  showcase/          recorded sessions and results the static showcase replays (never edited by hand)
demo/                curated demo scenarios (dev questions and labelled faults)
corpus/              raw official texts + manifest (committed); processed/ is generated
eval/                golden set, results, baselines, review (sheets filled in by a person)
docs/                design, plans, setup, status
.github/workflows/   pages: publishes the showcase from main; CI: lint-test, frontend; retrieval-gate (test fast subset vs eval/baselines/retrieval_fast.json)
```

## Commands (run from `backend/`)

```
uv sync                                   # install
uv run pytest                             # fast tests (no db, no corpus)
uv run pytest -m "db or corpus or not (db or corpus)"   # everything
uv run ruff check . && uv run ruff format --check .
uv run navigator corpus fetch             # re-download (fails if upstream changed; --update)
uv run navigator corpus build             # -> corpus/processed/chunks.jsonl
uv run navigator index build --embedder e5-base
uv run navigator corpus contextualize      # ~1 h on the iGPU (Ollama running); resumable
uv run navigator index build --embedder e5-base --contexts ../corpus/contexts/<model>.jsonl
uv run navigator search "question" --lang en --mode hybrid_rerank
uv run navigator golden generate          # ~1-2 h; needs Ollama and the index
uv run navigator golden validate && uv run navigator golden freeze
uv run navigator golden apply-audit --audit ../eval/golden/audit-v2.jsonl  # v1 -> v2 (v1 kept in eval/golden/v1/)
uv run navigator golden freeze --version 2 --audit eval/golden/audit-v2.jsonl
uv run navigator golden generate-multihop --n 120 --seed 13 --kinds xref,same_article  # English multi-hop candidates (qwen3 writes, gemma4 judges); resumable
uv run navigator golden translate --split dev   # golden v4 candidates: dev items in the other language (gemma4); resumable
uv run navigator golden apply-audit --audit ../eval/golden/audit-v3.jsonl --archive v2 --add ../eval/golden/candidates-v3.jsonl  # v2 -> v3
uv run navigator golden apply-audit --audit ../eval/golden/audit-v4.jsonl --add ../eval/golden/candidates-v4.jsonl --archive v3 --version v4  # v3 -> v4 (translated dev pairs)
uv run navigator golden freeze --version 4 --audit eval/golden/audit-v4.jsonl
uv run navigator golden generate --kinds recital --prefix rc --n 60 --unanswerable 0 --seed 21 --out ../eval/golden/candidates-v5.jsonl  # golden v5 candidates (dev only); resumable
uv run navigator golden apply-audit --audit ../eval/golden/audit-v5.jsonl --add ../eval/golden/candidates-v5.jsonl --archive v4 --version v5  # v4 -> v5 (recital items; fixes tr-mh-0116)
uv run navigator golden freeze --version 5 --audit eval/golden/audit-v5.jsonl
uv run navigator eval rescore             # stored runs on the current golden set, no model calls
uv run navigator eval rescore --file ../eval/baselines/retrieval_fast.json   # one run file in place (the CI baseline)
uv run navigator eval retrieval --split dev --mode hybrid_rerank   # -> eval/results/*.json
uv run navigator eval retrieval --split dev --contextual           # the '+ctx' index
uv run navigator eval retrieval --split dev --lang en --expand-top 3 --expand-placement pin [--parent]  # phase C options
uv run navigator eval retrieval --split dev --stages   # also each expected provision's rank in the dense, lexical, fused and reranked lists
uv run navigator eval lang-pairs --run ../eval/results/X-stages.json   # English vs Italian on the translated dev pairs, by stage
uv run navigator eval ts-check --run ../eval/results/X-stages.json   # Italian lexical misses token by token (needs the index)
uv run navigator eval lang-gate --rule dev|adoption [--lang it] --a BASE.json --b NEW.json   # Italian work: dev gate / test rule, fixed in code
uv run navigator eval compare --a A.json --b B.json --type multi_hop [--pair xref] [--key mrr] [--lang it] [--by-question]  # paired change, 95 % interval (--by-question: a translation goes with its source)
uv run navigator eval retrieval --split dev --as-answered   # search as the answer path does (expansion per language, ANSWER_PASSAGES, SEARCH_MAX_RECITALS); recall@shown
uv run navigator eval context-gate --rule retrieval|recitals|answers|test --a BASE.json [--a ...] --b NEW.json [--b ...]   # answer-context gate (designs 2026-12-21; recitals: golden v5)
uv sync --extra onnx && uv run navigator index export-reranker  # ONNX reranker keys (~2 min, files in ~/.cache/navigator/models)
uv run navigator eval rerank-bench --split dev   # every reranker key on the same candidates, ~70 min -> eval/results/rerank-bench/
uv run navigator eval report              # regenerates eval/results/README.md
uv run navigator eval review-sheet --run ../eval/results/answers/X.json --out ../eval/review/X.md
uv run navigator eval review-status --sheet ../eval/review/X.md   # a person ticks the boxes
uv run navigator eval judge --run ../eval/results/answers/X.json [--only-reviewed ../eval/review/X.md] [--rubric v1|v2|v3]  # qwen3; resumable
uv run navigator ask "question" --lang en  # cited answer or abstention (Ollama running)
uv run navigator eval answers --split dev [--originals]  # ~23 min on the 86 original items (--originals leaves out the translated pairs) -> eval/results/answers/*.json (--grade off|filter|partial); resumable
uv run navigator eval tune-gate --run ../eval/results/answers/dev-gemma4-26b-c50.json
uv run navigator eval gate --run X.json --baseline ../eval/baselines/retrieval_fast.json
uv run navigator showcase record --machine "..."   # re-record the showcase (API running with DEMO_FAULTS=true)
uv run navigator showcase results --retrieval ../eval/results/X.json --answers ../eval/results/answers/Y.json  # its Results tab, test runs only
uv run uvicorn navigator.api.main:app     # API on :8000
DEMO_FAULTS=true uv run uvicorn navigator.api.main:app   # interview demo: faults allowed (docs/DEMO.md)
TRACE_LOG=logs/traces.jsonl uv run uvicorn navigator.api.main:app   # one JSON line per /v1/ask answer
```

Frontend (run from `frontend/`, API running): `npm install`, `npm run dev` (UI on :5173,
`/v1` forwarded to :8000), `npm test`, `npm run build` (type-check + build),
`npm run build:showcase` (static showcase -> `dist-showcase/`).

Local models: call them with thinking off (`litellm_complete(..., think=False)`, the default);
gemma4 otherwise reasons ~1500 tokens per call, is ~4x slower and can return empty answers.

Windows notes: write files with LF (`.gitattributes` enforces it); avoid `\n` escapes inside
shell heredocs that pipe into Python — use files instead.
