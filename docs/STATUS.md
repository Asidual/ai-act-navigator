# Status

Where the project stands, what was measured, and what comes next.
Update this file whenever a milestone step lands.

Last update: 2026-12-02 · branch `m1a-ai-act-retrieval` (local, not pushed)

## Milestone 1a — AI Act retrieval (plan: `docs/superpowers/plans/2026-12-02-m1a-ai-act-retrieval.md`)

| Task | What | State |
|---|---|---|
| 1 | Backend skeleton (uv, FastAPI `/health`, CLI, pytest markers, ruff) | done |
| 2 | Fetch official texts from Cellar, manifest with sha256 | done |
| 3 | Parse consolidated text (provenance markers) and OJ recitals | done |
| 4 | Recitals of the AI Act and of the Digital Omnibus on AI | done |
| 5 | Cross-references (EN/IT), resolved to existing provisions | done |
| 6 | Structure-aware chunker | done |
| 7 | Postgres schema, embedders, index build (embedded Postgres, no Docker) | done |
| 8 | Dense + lexical search, RRF fusion, cross-encoder rerank, `/v1/search` | done |
| 9 | Golden-set schema, writer + blind-judge generator, review CLI | done |
| 10 | Golden set written and reviewed by the author, then frozen | **waiting for the author** |
| 11 | Retrieval metrics, eval harness, report, regression gate, CI workflow | code done; benchmark and baseline wait for Task 10 |
| 12 | Contextual retrieval: context generator, `+ctx` index, eval flag | code done; contexts run and ablation wait (see below) |

## Facts measured so far

- Corpus: AI Act consolidated text `02024R1689-20260727` (as amended by Regulation (EU)
  2026/1744, the Digital Omnibus on AI) plus recitals of both acts, English and Italian.
  1375 article and annex provisions per language (1602 with recitals), same ids in both;
  14 annexes (Annex XIV added by 2026/1744).
- Cross-references: 1299/1375 provisions have identical EN and IT reference sets; the rest
  differ only in granularity.
- Chunks: 2583 (en 1276, it 1307), median 138 tokens, max 397 including the heading.
- Index: e5-base embeddings on CPU in 129 s (+35 s model load).
- Rerank: 50 candidates with bge-reranker-v2-m3 on CPU take ~12.5 s — too slow for an
  interactive answer; the Task 11 benchmark varies the number of candidates.

- Context generation (Task 12) with `gemma4:26b` via Ollama, thinking off: 14.8 s per chunk
  on a 10-chunk sample (Annex I, long prompts) → roughly 10 hours for all 2583 chunks.
  Long articles (Art. 3, Art. 5, IT Art. 57) are shown to the model as their beginning plus a
  window around the passage (51 of 206 chunks in such articles); each context stores the
  sha256 of its chunk text, so contexts for changed chunks are regenerated, never reused.
- gemma4 with thinking on: ~4x slower and sometimes an empty answer; all local calls now
  turn thinking off by default (`--think` re-enables it for `golden generate`).

These are engineering facts, not quality numbers. Quality numbers come only from
`eval/results/` once the golden set is frozen.

## Known weak cases (to watch in the benchmark)

- Italian "sistemi di riconoscimento delle emozioni" in `hybrid` mode ranks the Annex XIV
  code table first (lexical noise from long lists).

## What the author needs to do (Task 10)

1. `ollama pull qwen3:30b` (judge model, ~19 GB).
2. Write by hand in `eval/golden/qa.jsonl`: at least 30 answerable questions (at least 10
   multi-hop) and at least 15 unanswerable ones, half Italian, half English
   (see `eval/golden/README.md`).
3. `uv run navigator golden generate`, then `uv run navigator golden review` until at least
   120 items are approved.
4. `uv run navigator golden validate`, then `uv run navigator golden freeze`; commit.
5. The CI baseline (`eval/baselines/retrieval_fast.json`) is taken from the `retrieval-fast`
   artifact of a CI run, not from this machine: embeddings and reranker scores differ slightly
   between Windows and Linux CPU builds.

## Long local run to schedule (Task 12, no golden set needed)

`uv run navigator corpus contextualize` (from `backend/`, Ollama running) writes
`corpus/contexts/ollama_chat_gemma4-26b.jsonl`; about 10 hours, resumable (re-run the same
command after an interruption). Then commit the file, build the `+ctx` index with
`navigator index build --embedder e5-base --contexts ../corpus/contexts/ollama_chat_gemma4-26b.jsonl`
and, once the golden set is frozen, compare `eval retrieval` with and without `--contextual`.
Contexts become the default only if `dev` recall@5 improves by at least 0.02.

## Open items needing the author's explicit OK

- Remove `documents/Rapporto-Annuale-2024.pdf` (third-party) from files and git history
  (history rewrite + force push).
- Any push of this branch.

## Next milestones

From spec section 12: 1b Q&A with citations, citation check and abstention · 1c GDPR, NIS2,
Italian Law 132/2025 · 2 guided assessment (LangGraph, human confirmation) · 3 cheap/strong
routing with cost and latency, MCP tool server · 4 red-team pass, static showcase on GitHub
Pages · 5 README write-up, 2-minute video. Online demo: phase 2, not scheduled.
