# Status

Where the project stands, what was measured, and what comes next.
Update this file whenever a milestone step lands.

Last update: 2026-12-28 (static showcase on GitHub Pages; the second answer-context candidate fails, the defaults stay at 8 passages; `test` re-run with the current configuration) · branch `showcase`, merged into `main` through a pull request

## To review (author) — showcase, 2026-12-28

Asked by the author: a static showcase from the real UI, MIT licence, published to `main`
the same day. Design `docs/superpowers/specs/2026-12-28-showcase-design.md`.

- [ ] The showcase: https://asidual.github.io/ai-act-navigator/ (nine recorded sessions, an
      Architecture tab as recorded, a Results tab from the `test` run files).
- [ ] `test` with the current configuration (golden v5, 173 questions, `50481c2`): recall@5
      0.795, 147 of 155 answered, 17 of 18 refused, precision 0.671, p50 12.9 s
      (`test-e5-base-hybrid_rerank-c50-answered-k8.json`, `test-gemma4-26b-c50-xpin3.json`).
      On the 130 questions shared with the first run: same recall, three more refusals.
- [ ] README rewritten: only the AI Act and the Q&A are presented as working.
- [ ] Still to do, by a person: a 2-minute video; a review of a sample of the golden set.
- [ ] Call made alone: the confirmation rule on `test` (`context-gate --rule test`), written
      before the `dev` verdict and not used, since the candidate failed on `dev`.

## To review (author) — golden v5, 2026-12-21

Asked by the author ("si, va bene, procedi con il golden v5"); ledger
`.superpowers/sdd/2026-12-21-golden-v5/progress.md`.

- [ ] Golden v5 (`eval/golden/README.md`, version 5): 13 recital questions in `dev` (7 it,
      6 en) of 60 generated; audit by Claude agents only; `rc-0058` rejected after the final
      review (it restated `test` item `qa-0174`); `tr-mh-0116` fixed from the Italian text.
- [ ] Verdict (`eval/results/notes.md`): the candidate (12 passages, at most 2 recitals)
      **fails** the recital rule fixed before the runs: `rc-0038` loses recital 31, the
      third recital in its list (the candidate still shows Art. 5(1)(c)). Elsewhere 16 items
      gain. Defaults unchanged.
- [x] Second candidate (12 passages without a cap), closed 2026-12-28: passes the retrieval
      rule, **fails** the answer rule (citation recall +0.020, interval −0.020 to +0.058).
      The defaults stay at 8 passages. `eval/results/notes.md`.
- [ ] Calls made alone: 60 candidates instead of 36 (low yield of v1 recital items); 14
      then 13 approved instead of about 20; audit prompts rewritten (the v3 ones were not
      kept); the recital rule implemented as approved although "no item lost" already
      implies its recital clause.
- [ ] Deferred minors of the final review: a fix decision could change an existing item's
      labels silently; the recital rule does not refuse runs filtered by language; `--out`
      keeps prefix `qa` unless `--prefix rc` is given; the `--out` exclusion drops
      unanswerable seeds; `generate(kinds=set())` raises StopIteration.

## To review (author) — answer context, 2026-12-21

Asked by the author ("Procedi con i punti e tieni traccia"); ledger
`.superpowers/sdd/2026-12-21-answer-context/progress.md`.

- [ ] Gap analysis by Fable: `docs/gap-analysis-2026-12-21.md`, evidence in
      `eval/results/gap-analysis/` (search, not the answer model, limits the answers).
- [ ] Answer context (design `docs/superpowers/specs/2026-12-21-answer-context-design.md`):
      12 passages with at most 2 recitals pass both `dev` rules (retrieval: shown recall
      0.751 → 0.818, 16 gained, none lost; answers, 3 runs a side: citation recall over all
      answerable 0.732 → 0.787, 9 of 12 unanswerable refused instead of 10). Settings
      `ANSWER_PASSAGES`, `SEARCH_MAX_RECITALS`; defaults unchanged. `eval/results/notes.md`.
- [x] Decision: adopt it after recital questions in `dev` (golden v5, done 2026-12-21): the
      candidate failed there, so it is not adopted (see golden v5 above).
- [ ] Calls made alone: the design written and followed without a separate approval round;
      the gate's thresholds as shares; the review's fixes to the gate (rounding, comparable
      runs) applied after the runs and before the verdict.
- [ ] Deferred minors of the final review: the cap is soft with short candidate lists or
      `SEARCH_PARENT`; no test that a pinned recital counts against the cap; a grouped
      interval over one question is a point; `--as-answered` files record `expand: null`;
      `--as-answered` accepts `--contextual`; `context-gate` errors name `--b`.
- [ ] Next from the gap analysis: "exact detail" refusals and `[NO_ANSWER]` inside a
      sentence (A1, the price paid here on `qa-0188`), sub-question search for multi-hop
      (G3), lists split into points (G4).

## To review (author) — work done alone on 2026-12-20

Everything below was decided or left open while the author was away. Tick an item once
reviewed; the record of each step is in the git-ignored ledgers
`.superpowers/sdd/2026-12-20-italian-diagnosis/progress.md` and
`.superpowers/sdd/request-traces/progress.md`.

Decisions only the author can take:

- [x] Italian follow-up: **closed by the author on 2026-12-21.** With the question held
      fixed Italian is not measurably weaker; the text-search causes are small and
      `bge-m3` failed the `dev` gate. The text-search addendum and a reranker change are
      not pursued.
- [x] Branches `request-traces` and `answer-context`: merged into `main` by fast-forward
      on 2026-12-21 at the author's request, both deleted; `main` pushed on 2026-12-24.
- [x] Golden item `tr-mh-0116` (checked 2026-12-20; fixed in golden v5, 2026-12-21): the English and Italian official
      texts of Article 49(4)(a) differ (OJ 2024 and consolidated); `mh-0116` is right for
      English, its translation repeats the English list against the Italian text. Fix in a
      golden v5 (Italian reference answer), and check whether an Italian corrigendum
      exists (`eval/results/notes.md`, golden v4).
- [x] Reading the Italian `test` questions: dropped with the Italian work (2026-12-21).
- [ ] GitHub Support ticket to purge the old PDF (drafted 2026-12-19), if not sent yet.

Calls made alone, to confirm or overturn:

- [ ] Golden v4 audit by Claude agents only (54 approved by Sonnet, 20 fixed by Opus);
      `eval/golden/audit-v4.jsonl`.
- [ ] The CI baseline rescored on v4 instead of re-taken from a CI run (same numbers).
- [ ] Commits on the new branch `request-traces` without an explicit OK.
- [ ] Trace log design: off by default, keeps the question but not the answer, chunk ids for
      the passages shown, answers the client abandons are not traced.

Deferred minor findings of the two final reviews (fixed 2026-12-20 after the author's
go-ahead, each with a test that failed first; review the commit `fix(eval): deferred
review findings of the Italian diagnosis`):

- [ ] Fixed: `eval lang-pairs` counts losses on the final top 5 (after any expansion),
      refuses runs without fused and rerank lists or scored on another golden set, lists
      pairs the audit left out as skipped, and takes the run's candidate window.
- [ ] Fixed: `golden translate` records a reply with no JSON but asks again on a rerun.
- [ ] Fixed: `eval rescore --file` leaves a run already on the current set alone.
- [ ] Fixed: `eval lang-gate` refuses runs on a different golden set or corpus manifest.
- [ ] Fixed: `/v1/search` leaves out the eval trace (`stages`).
- [ ] Still open: the trace log has the source check's time but no token counts (the
      grader returns text only; changing that touches the source check; off by default).

## Milestone 1b — cited answers (plan: `docs/superpowers/plans/2026-12-03-m1b-cited-answers.md`)

Design: `docs/superpowers/specs/2026-12-03-m1b-cited-answers-design.md`.

| Task | What | State |
|---|---|---|
| 1 | Citation labels (EN/IT), answer prompt, answer parsing and citation check | done |
| 2 | LangGraph answer graph (retrieve, relevance gate, generate, check, one rewrite), `navigator ask` | done |
| 3 | `POST /v1/ask`, Server-Sent Events; stops the model when the client goes away | done |
| 4 | "Ask" tab in the web UI: streaming answer, citation chips that open the provision | done |
| 5 | Answer eval on `dev`, gate tuning (`eval tune-gate`), report table, docs | done (`dev`, then `test`: `eval/results/answers/test-gemma4-26b-c50.json`) |

Measured on `dev` (63 questions, synthetic golden set; details in `eval/results/notes.md`):
all 50 answerable questions answered, 10 of 13 unanswerable refused (the other 3 are
partial answers), every citation valid on the first draft, citation recall 0.75 and
precision 0.47, p50 18.4 s per question (rerank ~11 s on CPU, writing ~7.4 s). The
relevance gate defaults to off: on `dev` it only turned answerable questions into
abstentions.

Source check (one LLM call grading the passages before the answer; design
`docs/superpowers/specs/2026-12-03-source-grading-design.md`, plan
`docs/superpowers/plans/2026-12-03-source-grading.md`): built and measured on `dev`. It
flags all 13 unanswerable questions (8 refused, 5 answered as explicitly partial) but marks
some answerable ones partial too; strict abstention fell 10 → 8 and `balanced` 0.885 →
0.798, so by the rule fixed before the run it is off by default (`--grade partial`,
`ANSWER_GRADE=partial`). Costs ~6 s per question. Details in `eval/results/notes.md`.
The `filter` mode (refuse on "none", drop unhelpful passages, no partial instruction)
passed the same rule: 11 of 13 unanswerable refused, 49 of 50 answerable answered,
`balanced` 0.913, precision 0.489, p50 18.6 s, and became the default on 2026-12-03.

Reported on `test` (158 questions, 2026-12-04, at `9778573`): retrieval recall@5 0.857,
MRR 0.702 (multi-hop recall@5 0.50). Answers without the source check: 125 of 126
answerable answered, 26 of 32 unanswerable refused, `balanced` 0.902, every citation
valid, precision 0.517, recall 0.852, p50 19.0 s. With `filter`: `balanced` 0.871,
precision 0.558; it refused 5 answerable questions, 3 multi-hop. The `dev` gain did not
hold, so the default is back to `off`.

Roadmap phase A, in progress: the report gives 95 % intervals and paired comparisons
(Wilson, bootstrap, McNemar); the README reports precision and the per-language split.
A2 done: 40 `test` answers labelled by Claude agents (not a person) on a review sheet;
the report counts the labels per group (`eval/results/notes.md`, 2026-12-07).
A3: an answer judge (`eval judge`, qwen3) is built; against those labels it is not
validated (kappa 0.15 / 0.31, bar 0.6), so its numbers are withheld (notes, 2026-12-08).
Judge on `dev` (48 answers labelled by Claude agents): the judge and the reviewers had
seen cited points without their lead-in; fixed, 3 "unsupported" labels corrected (1 `dev`,
2 `test`). Three rubrics (`--rubric v1|v2|v3`): the sentence check reaches kappa 0.63, the
answer verdict at best 0.47, so the judge stays unvalidated and `test` was not used again.
Golden set v2 (roadmap phase B, first step): all 221 items audited by Claude agents (two
Sonnet per item, Opus on 71 doubtful ones; not a person), decisions in
`eval/golden/audit-v2.jsonl`, built with `golden apply-audit`, v1 kept in `eval/golden/v1/`.
205 approved, 16 rejected, 8 unanswerable items became answerable; new field
`acceptable_provisions` counts for citation precision. Stored runs rescored without new
model calls (`eval rescore`, originals in `eval/results/golden-v1/`), then `test`
retrieval run again on v2 (130 items, same hits on the 122 already searched): recall@5
0.840, MRR 0.690; citation precision 0.673 (was 0.517), unanswerable refused 17 of 18.

Roadmap phase C (English multi-hop; design
`docs/superpowers/specs/2026-12-08-phase-c-english-multi-hop-design.md`, plan
`docs/superpowers/plans/2026-12-08-phase-c-english-multi-hop.md`), in progress. Built, off
by default: cross-reference expansion of the search (`--expand-top`, rerank or pin) and
parent-article merging (`--parent`); `eval compare` gives the paired change with its 95 %
interval. Golden set v3 (2026-12-09): 54 new English multi-hop items (28 `xref`, 26
`same_article`; 29 `dev`, 25 `test`) from 158 candidates written by qwen3 and judged by
gemma4, audited by Claude agents (not a person); the `same_section` kind was dropped (0 of
22 passed). English multi-hop items now number 60. `dev` grid (2026-12-10, seven
configurations, `eval/results/notes.md`): reranking the added passages changes nothing;
pin top 3 is chosen (multi-hop recall@5 0.517 → 0.552, factual 0.868 → 0.847, one item
each way; intervals include 0). The adoption rule for `test` was committed first. `test`
English (2026-12-10): multi-hop recall@5 0.522 → 0.573 (interval +0.008 to +0.105),
factual one item lost, so **pin top 3 is adopted**, in English only (`search_expand`,
`search_expand_langs`), for the search API, `navigator search`, `ask` and `eval answers`.
The gain sits only in questions built from cross-references (`xref`, old `v1`);
`same_article` pairs do not move; search p50 +1.3 s. Answers with it are not measured
yet. Next in phase C: Italian diagnosis, source check v2, paragraph-level citation.

Roadmap phase D (latency; design `docs/superpowers/specs/2026-12-10-latency-design.md`, plan
`docs/superpowers/plans/2026-12-11-phase-d-latency.md`), **done 2026-12-17**. The fused
candidates stream to the UI in ~0.05 s and the Ask tab shows the current step and a seconds
counter. Reranker variants (same weights, same 50 candidates) were benchmarked on `dev`;
by the rule committed before the runs, `onnx-int8` (1 item lost) and `int8` (4 lost) failed,
`bf16` lost none, gave the same answers on `dev` (10 of 12 refused, 72 of 74 answered,
overlapping citation intervals against two fp32 runs) and passed `test` once (recall@5
0.791 both, lost 0 / gained 0; MRR 0.672 → 0.673). **`bge-reranker-v2-m3-bf16` is the
default**: rerank p50 10.7 s → 4.3 s on `test`; `dev` answers p50 19.0-20.3 s → 12.2 s,
first token 17.5-18.4 s → 10.6 s (`eval/results/notes.md`, phase D).

Interview demo (2026-12-17, design `docs/superpowers/specs/2026-12-17-demo-transparency-design.md`,
run sheet `docs/DEMO.md`), chosen by the author before phase E: an Architecture tab with
live figures from `GET /v1/system` and one provision as stored (`GET /v1/provision/{id}`);
under every answer a trace (stage waterfall, LLM calls with the tokens Ollama reports,
time to first token, cold or warm model, diagnostics); nine scenarios (`demo/scenarios.json`:
five real `dev` questions, four provoked faults) and the faults `bad_citation`,
`no_rerank`, `cold_model`, `model_down`, allowed only with `DEMO_FAULTS=true`. Reviewed by
an independent agent; its five findings were fixed (among them `/v1/provision` failing on
pgvector values and ~1 s per model call lost to `localhost` resolving to IPv6 first).

API connection pool (2026-12-18): `open_pool` in `index/db.py` (`psycopg_pool`, at most 4,
autocommit, checked on checkout); the retriever borrows a connection for each query, so none
is held during the rerank, and a connection the server dropped is replaced instead of
failing every later request until a restart.

Demo feedback (2026-12-18): a dark, blue theme for the whole UI; **Inside the answer**, a
live view of the LangGraph nodes (`node` events from LangGraph's task stream) and the steps
inside them while an answer runs; the answer model stays loaded 30 minutes after an API
answer (`ANSWER_KEEP_ALIVE`), and the API loads the search models, the database pool and
the answer model when it starts (`API_PRELOAD`), so the first question no longer waits
~13 s for the search models and ~30-35 s for gemma4. Checked live: a provoked citation shows check rejecting the
draft and the graph going back to generate; a cold model shows its loading step.

History rewrite (2026-12-18, with the author's OK): a third-party PDF added by an early
commit was removed from the files and from every commit (`git filter-repo`, then a force
push of `main`). Commit ids changed; the ids recorded in run files and notes before that day
are mapped in `eval/results/commit-map.md`. Old commits stay reachable on GitHub through the
pull requests opened before the rewrite until GitHub removes them.

Italian diagnosis (roadmap phase C; design
`docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`, plan
`docs/superpowers/plans/2026-12-20-italian-diagnosis.md`), 2026-12-20: golden v4 adds a
translation of every answerable `dev` item into the other language (74 pairs, `gemma4`,
audited by Claude agents, not a person; `golden translate`); `eval retrieval --stages`
records where each expected provision sits in the dense, lexical, fused and reranked
lists; `eval lang-pairs` compares the two sides of each pair; `eval lang-gate` holds the
gate and the adoption rule. Result (`eval/results/notes.md`): with the question held
fixed, Italian is not measurably weaker (recall@5 −0.020, interval −0.074 to +0.027).
Candidates are about as good in Italian overall, but Italian dense search finds less on
multi-hop pairs (dense@50 −0.078, interval −0.144 to −0.017). Of the 8 expected
provisions Italian loses, 5 are reranked below the top 5 and 3 never reach the
candidates. The `test` factual gap (0.827 against 0.945, different questions) points to
the Italian `test` questions more than to the language. After the checkpoint, on the
author's go-ahead: the text-search check (`eval ts-check`) found two small causes (Italian
question words kept as terms, verb/noun stems), and `bge-m3` failed the `dev` gate
(Italian recall@5 0.694 → 0.691; it finds more multi-hop and fewer factual provisions);
`e5-base` stays, no `test` run. Pin top 3 does not help Italian on `dev`. The CI baseline was rescored on v4,
with the same numbers.

Request traces (roadmap phase F, branch `request-traces`, stacked on `italian-diagnosis`,
2026-12-20): `TRACE_LOG=<file>` makes the API append one JSON line per `/v1/ask` answer
(`navigator/answer/tracelog.py`; settings, prompt sha, chunks shown, provisions cited,
step timings, answer-model calls with the tokens Ollama reported, diagnostics, errors).
Off by default; reviewed (two fixes: any trace failure is dropped, `TRACE_LOG=off` means off); checked once against the real API and gemma4 (cold start, 1937 prompt and 133
completion tokens reported).

The Italian work was closed by the author on 2026-12-21: no further change for Italian.

Next: phase E (the guided assessment), or the rest of phase C (source
check v2, paragraph-level citation). The answer judge needs more negative examples or a
thinking model before another try. Deferred review minors are listed in the final review notes of the branch.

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
| 10 | Golden set generated by local models (synthetic, auto-approved), then frozen | done: 221 items, frozen |
| 11 | Retrieval metrics, eval harness, report, regression gate, CI workflow | done; the CI gate runs on every pull request since 2026-12-18 |
| 12 | Contextual retrieval: context generator, `+ctx` index, eval flag | done: 2583 contexts, `+ctx` index, dev ablation (not the default, see below) |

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
  on CPU (10-chunk sample) → ~10 hours; on the iGPU (ROCm) 6.1 s per chunk → ~4 hours.
  Full run (2026-12-03): 2583 contexts, none empty; the last 549 took 877 s (1.6 s each).
  The overnight run stopped at 2034 when the PC shut down uncleanly; it resumed from there,
  and embedded Postgres recovered on its own at the next start (the first `pg_ctl start`
  timed out after 10 s while recovery waited on its own `log` file; the retry worked).
- `+ctx` index (`e5-base+ctx`, contexts prepended to the embedded text): 2583 chunks
  embedded in 177 s on CPU. Only dense vectors change: lexical search and the reranker
  still read the chunk text.
- Ollama on the iGPU: 50-60 tokens/s for `gemma4:26b` and the judge; the two do not fit in
  GPU memory together, and a model switch costs 25-180 s, so the golden generator groups
  its calls by model.
- Golden generation (2026-12-03): answerable 176 kept of 180 attempts (~15 min);
  unanswerable 45 kept of 70 (~8 min). Frozen set: 221 items (63 dev, 158 test, 40 fast),
  sha256 `6d33a208…`; en 111 / it 110; 133 factual, 15 multi-hop, 28 recital,
  45 unanswerable. Unanswerable questions are repetitive ("the exact procedure / form").
  Long articles (Art. 3, Art. 5, IT Art. 57) are shown to the model as their beginning plus a
  window around the passage (51 of 206 chunks in such articles); each context stores the
  sha256 of its chunk text, so contexts for changed chunks are regenerated, never reused.
- gemma4 with thinking on: ~4x slower and sometimes an empty answer; all local calls now
  turn thinking off by default (`--think` re-enables it for `golden generate`).

- Scores (2026-12-03, top 5 for three questions): the e5 cosine is 0.85-0.88 for questions
  the corpus answers and still 0.73-0.74 for "What is the capital of France?"; the reranker
  gives 0.73-0.99 against 0.00. So the explorer shows the reranker score as relevance % and
  the cosine only as a raw number. Scoring the 8 shown hits with the reranker takes
  0.8-3.2 s on CPU.

These are engineering facts, not quality numbers. Quality numbers come only from
`eval/results/` once the golden set is frozen.

## Known weak cases (to watch in the benchmark)

- Fixed (2026-12-03, tuned on `dev`): lexical search ranked with unnormalised
  `ts_rank_cd`, which favoured long list chunks, and pulled `hybrid` below `dense` alone
  (R@5 0.29 vs 0.51). It now ranks with `ts_rank(tsv, query, 1)` (divided by
  1 + log length): lexical R@5 0.14 → 0.49, hybrid 0.29 → 0.61, hybrid_rerank c20
  0.73 → 0.77, c50 0.79 → 0.81. BM25 (tried in a scratch script) scored about the same on
  the 50-candidate pool and would need an in-memory index, so it was not adopted.
- Italian "sistemi di riconoscimento delle emozioni" in `hybrid` mode used to rank the
  Annex XIV code table first; with the fix the Art. 3(39) definition comes first and
  Annex XIV is fourth.

## Contextual retrieval ablation (dev, 2026-12-03)

Recall@5 on the 50 answerable `dev` items (one item = 0.02), without → with contexts
(`eval/results/dev-e5-base*-c*.json`):

| mode | without | with `+ctx` | change |
|---|---|---|---|
| dense | 0.51 | 0.65 | +0.14 (R@1 0.29 → 0.45) |
| lexical | 0.49 | 0.49 | 0 (same text) |
| hybrid (c50) | 0.61 | 0.63 | +0.02 |
| hybrid_rerank c20 | 0.77 | 0.77 | 0 |
| hybrid_rerank c50 | 0.81 | 0.79 | −0.02 (IT 0.76 → 0.72) |

- Contexts help dense search a lot, mostly on factual items (0.53 → 0.70) and Italian
  (0.50 → 0.67). With contexts, dense alone beats hybrid, so lexical fusion stops adding.
- Once the cross-encoder reranks the candidates, contexts make no difference: the changes
  are one item either way, within noise on 50 items.
- Rule set in advance: contexts become the default only if `dev` recall@5 improves by at
  least 0.02. For the best configuration (hybrid_rerank c50) it does not, so the default
  stays without contexts. Still open for the author: whether the fast mode without a
  reranker (~40 ms instead of 5-11 s) should be dense `+ctx` (R@5 0.65) rather than
  hybrid (0.61).

## Change of course (2026-12-02)

The project is a demo of the mechanism, not a rigorous benchmark
(`docs/superpowers/specs/2026-12-02-synthetic-golden-set-design.md`, plan
`docs/superpowers/plans/2026-12-02-synthetic-golden-set.md`):

- the golden set is fully synthetic: questions, reference answers and unanswerable items are
  written by `gemma4:26b`, judged by `qwen3:30b-a3b-instruct-2507-q4_K_M` and approved automatically; no hand-written
  items, no human review; reports say so;
- Langfuse and the full Docker stack are out of the repository for now; they will be shown
  later on a machine with Docker.

## Local runs, in order (from `backend/`, Ollama running)

Golden generation and context generation both use Ollama: never run them at the same time.

1. Done: `golden generate`, `validate`, `freeze`; dev runs for dense, lexical, hybrid and
   hybrid_rerank (20 and 50 candidates); `eval report`.
2. Done: length-normalised lexical ranking, tuned on `dev`, dev runs repeated.
3. Done: contexts, `+ctx` index, contextual ablation on `dev` (five runs); decision in
   `eval/results/notes.md`.
   Next: commit the lexical fix, then re-run the `dev` runs so their recorded commit matches
   the code (all current runs say `aeeaf45`, but were made with the uncommitted
   `ts_rank(tsv, query, 1)` change); then `test` runs for the chosen configuration.
4. Done (not committed yet): the search explorer, the first piece of the React UI
   (`frontend/`, design `docs/superpowers/specs/2026-12-03-search-explorer-ui-design.md`).
   Two configurations side by side; each result shows its relevance % (cross-encoder) and
   raw cosine. `/v1/search` gained `contextual`, `candidates` and `relevance`.
   Later: the detailed UI; an LLM relevance grader between retrieval and answer (the
   author's idea, feeds abstention in milestone 1b).
5. The CI baseline (`eval/baselines/retrieval_fast.json`) is taken from the `retrieval-fast`
   artifact of a CI run, not from this machine: embeddings and reranker scores differ slightly
   between Windows and Linux CPU builds. _Done 2026-12-18:_ from the run on pull request #2
   (Linux, fp32 reranker, the 40 `test` items marked fast): recall@5 0.867, MRR 0.693. A pull
   request fails if either drops by more than 0.025 (one item in 40).

## Contextual run (Task 12, done 2026-12-03)

`uv run navigator corpus contextualize` (from `backend/`, Ollama running) writes
`corpus/contexts/ollama_chat_gemma4-26b.jsonl`, resumable (re-run the same command after an
interruption). `navigator index build --embedder e5-base --contexts ../corpus/contexts/ollama_chat_gemma4-26b.jsonl`
builds the `+ctx` index; `eval retrieval --contextual` searches it. The contexts file is
to be committed with the ablation runs.

## Open items needing the author's explicit OK

- The retrieval runs at `c764f82` are marked `-dirty` because the runs rewrote the
  tracked result files while they ran; the dirty check now ignores `eval/results/`.
  Re-running them (~1 h) would clear the mark.

## Next milestones

From spec section 12: 1b (in progress, above) · 1c GDPR, NIS2,
Italian Law 132/2025 · 2 guided assessment (LangGraph, human confirmation) · 3 cheap/strong
routing with cost and latency, MCP tool server · 4 red-team pass, static showcase on GitHub
Pages · 5 README write-up, 2-minute video. Online demo: phase 2, not scheduled.
