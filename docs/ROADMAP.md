# Roadmap: from the first commit to a consistent, defensible system

Where the project started, what each step taught, where it stands, and what comes next.
Every number comes from a committed file in `eval/results/`; the golden set is synthetic
(written and judged by local models, not reviewed by a person). Written 2026-12-04, after
the first `test` run; drafted with an independent review by a second model, whose claims
were checked against the run files before they went in.

## 1. The path so far

| Step | What was built | What it taught (decision) |
|---|---|---|
| Design (Dec 2) | Scope, zero-cost and no-Docker rules, honest-numbers rule, milestones | Measure before claiming; tune on `dev`, report on `test` |
| Corpus | AI Act fetched from the Cellar API with a sha256 manifest; parsed into articles, paragraphs, points, annexes, recitals; cross-references extracted | Chunk along the legal structure; keep each point's lead-in, without which "(f) the measures..." means nothing |
| Index and retrieval | Postgres + pgvector embedded; dense, lexical, RRF hybrid, cross-encoder rerank | Hybrid fell below dense until lexical ranking was length-normalised (`ts_rank` fix) |
| Golden set | Writer (gemma4) + blind judge (qwen3); 221 items frozen, `dev` 63 / `test` 158 | Thinking mode made the judge slow and empty; local models are called with thinking off |
| Retrieval ablation (`dev`) | dense 0.51, hybrid 0.61, hybrid + rerank 0.81 recall@5 | The reranker carries the quality |
| Contextual retrieval | A context line per chunk, written by gemma4 (~1 h) | Dense 0.51 → 0.65, but nothing once reranked (0.81 → 0.79): not adopted, by a rule fixed before the run |
| Cited answers (1b) | LangGraph graph, citation check with one rewrite, abstention, SSE streaming, Ask tab | The relevance gate cannot separate the synthetic unanswerables (on-topic "missing detail" questions): gate off |
| Source check | One LLM call grading the passages before the answer; modes `partial` and `filter` | `partial` failed its rule on `dev`; `filter` passed it on `dev` by one item each way |
| First `test` run | Retrieval and answers on 158 items, resumable eval | `filter` lost on `test` (refused multi-hop questions); reported as measured, default back to `off` |

The source-check episode is the project's clearest lesson: a one-item gain on 63 items was
noise, the reporting split showed it, and the result was published rather than hidden.

## 2. Where it stands (test, 158 items)

Strengths: retrieval recall@5 0.857 (MRR 0.702); 125 of 126 answerable questions answered;
26 of 32 unanswerable refused; every citation points to a passage shown; reproducible
sources and runs (manifest, frozen golden sha256, commit id on every run).

Weak points, as an interviewer would probe them:

1. **Circular evaluation.** gemma4 writes the golden questions, answers them and grades the
   sources. Unanswerable items were kept only if our own top-8 search did not answer them,
   so they are selected relative to the retriever under test. Multi-hop items were built
   from the parsed cross-references, so cross-reference expansion would replay the
   generator's recipe.
2. **No correctness or faithfulness metric.** "Citations valid 100 %" means each `[n]` is a
   passage that was shown, not that the passage supports the sentence. The reference
   answers in the golden set are never used.
3. **"Answered" is not "answered right".** 14 of the 125 answers cite none of the expected
   provisions (8 factual, 4 recital, 2 multi-hop; 10 of the 14 in Italian). Either the
   model answers from the wrong provisions or the labels are incomplete; without a human
   look nobody can tell.
4. **Decisions inside the noise.** `dev` has 13 unanswerable items and one multi-hop item;
   one run per configuration at temperature 0.2. 26 of 32 refused has a 95 % interval of
   roughly 0.65–0.91; multi-hop recall@5 0.50 on 14 items, roughly 0.27–0.73.
5. **`test` is no longer untouched.** The default went back to `off` on `test` evidence. A
   new version of anything must be confirmed on a fresh test set.
6. **Italian is weaker and unreported.** Recall@5 0.929 in English, 0.786 in Italian (63
   items each); 9 of the 14 multi-hop items are Italian. _2026-12-20:_ on 74 `dev`
   questions asked in both languages, Italian is not measurably weaker (recall@5 −0.020,
   interval −0.074 to +0.027); the `test` gap points to the Italian questions more than
   to the language, though that gap has its own uncertainty.
7. **Latency.** 19 s per answer (p50), of which ~11.5 s is the CPU reranker; nothing reaches
   the user before the rerank ends. _Phase D, 2026-12-17:_ bfloat16 reranker (rerank p50
   4.3 s on `test`, same ranking), `dev` answers p50 12.2 s, first token 10.6 s, the fused
   candidates on screen in ~0.05 s.
8. **Claims ahead of the code.** The CI retrieval gate has never run (no baseline
   committed); no tracing; one shared database connection for all API requests; the agent,
   routing, MCP and red-team milestones are not built. _2026-12-18:_ the CI retrieval gate
   runs on every pull request; the API uses a connection pool; the per-answer trace is shown
   in the UI (not yet stored per request).

## 3. The roadmap

Effort: S (hours), M (a day or two), L (several days). All items keep the zero-cost and
no-Docker rules.

### Phase A — Measure honestly (first: every later claim depends on it)

| What | Moves | Measured by | Effort |
|---|---|---|---|
| Confidence intervals (bootstrap / Wilson) and a paired test (McNemar) in `eval report`; adoption rules require the interval to exclude 0 | Weak point 4 | New report columns | S |
| Hand error analysis of the 14 zero-overlap answers and the 6 answered unanswerables | Weak point 3 | A table in `notes.md`: label error or model error | S |
| Answer correctness against the reference answers, and per-sentence faithfulness to the cited passage, judged by qwen3 (not gemma4); the judge validated on ~30 hand labels | Weak point 2 | `correct_on_answerable`, `faithfulness` columns; judge agreement reported | M |
| Repeat each answer run 3 times (or fix the seed) | Weak point 4 | Mean and range per metric | S (compute) |
| Report citation precision and the per-language split in the README | Weak points 6, 8 | Existing run files | S |

### Phase B — Golden set v2 (a clean test set again)

| What | Moves | Measured by | Effort |
|---|---|---|---|
| A stratified sample of ~60 items reviewed by the author (`golden review`), with a `human_reviewed` flag | Weak point 1 | Label-error rate; metrics on the audited subset beside the full set | M (~3 h of reading) |
| New items: 60+ multi-hop (some hand-written, not built from cross-references), off-topic, false-premise and other-law unanswerables, prompt-injection questions | Weak points 1, 4 | New frozen file; v1 kept for continuity | M |
| Swap roles (qwen3 writes, gemma4 judges) and stratify the split by type and language | Weak points 1, 4, 5 | Split counts per type | S |

### Phase C — Retrieval and answers where they fail (multi-hop, Italian)

| What | Moves | Measured by | Effort |
|---|---|---|---|
| Cross-reference expansion: add the provisions the top hits point to, rerank the union | Multi-hop recall@5 0.50 | `eval retrieval` by type, on v2 | M |
| _Done 2026-12-10:_ reranking the added provisions changed nothing; pinning each after the hit that cites it (top 3) took English `test` multi-hop recall@5 0.522 → 0.573 (interval excludes 0), only on questions built from cross-references; adopted for English | | golden v3, `eval/results/notes.md` | |
| Return the parent article when several hits share it | Multi-hop pairs that are two paragraphs of one article | Recall@5 multi-hop | S |
| _Done 2026-12-10:_ built and measured on `dev` English; not adopted (pin top 3 found the same multi-hop items with less text) | | `eval/results/notes.md` | |
| Italian diagnosis: dense and lexical per language; try `bge-m3`; check the Italian text-search configuration | Weak point 6 | `by_lang` in the run files | S–M |
| _Done 2026-12-20:_ 74 translated `dev` pairs (golden v4) traced stage by stage: recall@5 −0.020 (interval includes 0); Italian dense finds less on multi-hop pairs; of 8 lost provisions 5 at the reranker, 3 never candidates. Then, on the author's go-ahead: text-search check, two small causes (question words, verb/noun stems; addendum, not built); `bge-m3` failed the `dev` gate (Italian −0.17 items), `e5-base` stays. Closed by the author on 2026-12-21 | | `eval/results/notes.md`, Italian diagnosis | |
| _Done 2026-12-21:_ gap analysis of search and answers (`docs/gap-analysis-2026-12-21.md`): the model cites what it is shown; recitals fill 37 % of the passages. 12 passages with at most 2 recitals passed the `dev` gate (citation recall over all answerable 0.732 → 0.787, one more unanswerable answered); not adopted until `dev` has recital questions and `test` is run | | `eval/results/notes.md`, answer context | |
| _Done 2026-12-21:_ golden v5, 13 recital questions in `dev`: the answer-context candidate loses one of them (the cap of 2 drops recital 31 for `rc-0038`) and fails its rule; defaults stay at 8 passages | | `eval/results/notes.md`, golden v5 | |
| _Done 2026-12-28:_ second candidate, 12 passages without a cap: shows more of the expected provisions (0.765 → 0.797) but citation recall does not rise reliably (+0.020, interval includes 0); fails, defaults stay at 8 | | `eval/results/notes.md` | |
| Source check v2: judge the passages as a set, never refuse when several are partly relevant; keep the precision gain (0.517 → 0.558) | The `filter` failure | `dev` v2, confirmed once on `test` v2 | S |
| Citation of the paragraph, not the point, when a claim rests on the lead-in | Citation correctness | Faithfulness judge | S |

### Phase D — Latency

| What | Moves | Measured by | Effort |
|---|---|---|---|
| Reranker: ONNX int8, `max_length` 256, 20 candidates (`dev` recall@5 0.77 at ~5 s) | 11.5 s rerank | `timings_ms`; recall within its interval | M |
| Time to first token, passages streamed before the answer | Perceived latency | New timing key | S |
| Fast mode: dense with contexts, no rerank (`dev` recall@5 0.65 at 40 ms) | Interactive search | Quality vs latency chart | S |
| Shared prompt prefix so Ollama reuses its cache between calls | Source check cost | Grade + generate time | S |
| _Done 2026-12-17:_ bfloat16 reranker by default (rerank p50 ~11 s → 4.3 s on `test`, same recall@5 and MRR); fused candidates streamed in ~0.05 s, the current step and a seconds counter in Ask; `dev` answer p50 19.0-20.3 s → 12.2 s, first token 17.5-18.4 s → 10.6 s. ONNX int8 and PyTorch int8 lost items on `dev` and were not adopted | | `eval/results/notes.md`, phase D | |

### Phase E — The agent (milestone 2), then routing and tools (milestone 3)

| What | Moves | Measured by | Effort |
|---|---|---|---|
| Guided AI Act assessment: LangGraph with `interrupt` for clarifying questions and human approval, a persisted checkpointer | Weak point 8; the differentiator | A hand-written set of 60–100 system descriptions (category, role, obligations; contested cases marked) | L |
| Routing between a small local model and gemma4:26b | Cost and latency, measured in seconds and tokens (no paid APIs) | Quality vs latency per route | M |
| MCP server exposing search and ask | Tool interoperability | Contract tests | S–M |

### Phase F — Production and safety

| What | Moves | Measured by | Effort |
|---|---|---|---|
| Structured per-request traces (node timings, prompt hash, tokens) to JSONL or OpenTelemetry, until Langfuse is possible | Observability without Docker | Trace per request | S |
| _Done 2026-12-20 (branch `request-traces`):_ `TRACE_LOG=<file>` appends one JSON line per `/v1/ask` answer: settings, prompt sha, chunks shown, provisions cited, step timings, answer-model calls with reported tokens, diagnostics, errors; off by default, a trace failure never costs the answer | | `tests/test_api_ask.py`, `tests/answer/test_tracelog.py` | |
| Connection pool for the API | Concurrency | Parallel-request test | S |
| _Done 2026-12-18:_ `psycopg_pool`, at most 4 connections, one borrowed per query (none held while reranking), dropped connections replaced; db tests for parallel searches and a terminated connection | | `tests/retrieval/test_search_db.py` | |
| Commit the retrieval baseline so the CI gate runs (needs a push) | Weak point 8 | Gate on a pull request | S |
| _Done 2026-12-18:_ the gate job now also runs without a baseline and uploads its run; the Linux run became `eval/baselines/retrieval_fast.json` and every pull request is compared with it | | `.github/workflows/ci.yml` | |
| Red-team set (~40 items: injected instructions, forged citations, legal-advice bait, language switching) | Safety | A new item type in `eval answers` | S–M |
| GitHub Pages showcase and a 2-minute video | Visibility | — | M |
| _Showcase done 2026-12-28:_ the real UI replaying recorded answers (`docs/superpowers/specs/2026-12-28-showcase-design.md`); the video is still to record | | | |
| More laws (GDPR, NIS2, Law 132/2025) | Breadth | After phase E | L |

## 4. Order and why

1. **Phase A** (about 2 days): cheap, and without it no later number can be defended.
2. **Phase B**: restores a clean `test` and gives multi-hop enough items to measure.
3. **Phase C**, cross-references and Italian first: the weakest numbers on `test`.
4. **Phase D**: 19 s is too slow for a demo video. _Done 2026-12-17 (12 s)._
4b. **Interview demo** (2026-12-17, `docs/DEMO.md`): an Architecture tab with live figures,
   a trace under each answer (stage waterfall, LLM tokens, diagnostics), curated scenarios
   and labelled faults. Chosen by the author before phase E, because the interviews need
   the machinery visible first.
5. **Phase E**: what separates the project from "RAG with evals".
6. **Phase F**, then the showcase.

## 5. Questions this project invites, and today's answer

| Question | Today's answer, or the gap |
|---|---|
| Why trust a golden set written by the model you evaluate? | Disclosed, not yet mitigated: phase B (human audit, role swap) |
| What does "100 % citations valid" mean? | Every citation is a passage that was shown; support is not checked yet: phase A |
| Is 26 of 32 better than 25 of 32? | No; intervals are next (phase A) |
| Why is contextual retrieval off? | Rule fixed before the run; it helps dense search, the reranker absorbs it |
| What happened with the source check? | Gain on `dev` did not hold on `test`; reported and reverted; `test` is now used, so v2 follows |
| Why does the relevance gate not work? | The reranker scores topicality, not answerability; the unanswerables are on-topic by construction |
| Why is multi-hop at 0.50? | Single-shot retrieval; cross-references are parsed but unused at query time; only 14 items |
| Why is Italian worse? | Asked the same questions (74 translated `dev` pairs), Italian is not measurably weaker (recall@5 −0.020, interval −0.074 to +0.027), so the `test` gap points to the Italian `test` questions; what Italian does lose is mostly reordered by the reranker, and its dense search finds less on multi-hop pairs |
| 19 s is slow: what would you do? | Done in phase D: bfloat16 reranker (same ranking on `test`), candidates streamed first; 12.2 s p50 on `dev`. int8 (PyTorch and ONNX) lost items and was rejected |
| Why LangGraph for a linear pipeline? | The retry loop, and groundwork for the assessment agent with human approval |
| What breaks with concurrent users? | Not the database any more (a pool since 2026-12-18); one local model and a CPU reranker, on which requests queue |
| How do you handle amendments to the law? | Byte-exact official sources, a sha256 manifest, runs refused on mismatched inputs |
| How would you scale to GDPR and NIS2? | Same pipeline per law; needs routing across corpora and other-law unanswerables (phase F) |
