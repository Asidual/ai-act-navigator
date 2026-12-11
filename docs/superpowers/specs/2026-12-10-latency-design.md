# Phase D: latency of the cited answer, without touching quality

Agreed with the author on 2026-12-10 (conversation): quality is not traded for speed; work on
how the reranker runs and on what the user sees while waiting; measure first, then choose
("C, then you choose"). Roadmap: `docs/ROADMAP.md`, phase D.

## Why

The project needs a demo and a 2-minute video. Today a cited answer takes 19 s (p50 on
`test`, 148 questions) and the screen shows only "Finding the relevant provisions…" for the
first ~12 s. Medians of the last `test` answer run (`eval/results/answers/test-gemma4-26b-c50.json`):

| step | p50 |
|---|---|
| embed + dense + lexical + fusion | ~50 ms |
| **rerank, 50 candidates, `bge-reranker-v2-m3` fp32 on CPU** | **11.6 s** |
| cross-reference expansion (English, since 2026-12-10) | ~0.2 s (p95 several s) |
| **generate (gemma4 on the iGPU: prompt ~3 000 tokens + answer)** | **7.6 s** |

The `passages` event already reaches the UI before the answer, but only after the rerank.
Time to the first answer token is not measured.

## Goals

1. **The screen is never empty:** a provisional list of passages within about 0.1 s of the
   question, the current step and the seconds elapsed, then the reranked passages, then the
   answer as it is written.
2. **A faster reranker with the same quality:** the same model run differently (precision,
   runtime, batch, threads), chosen by a benchmark and an adoption rule written before the
   quality runs.
3. **Measured perceived latency:** time to the first passages and to the first answer token,
   recorded per answer and reported (p50, p95) next to the total.

## Non-goals

- Fewer candidates, a smaller or different reranker, skipping the rerank: they change
  quality (author's decision).
- The reranker on the iGPU: gemma4 holds it, and PyTorch stays CPU-only everywhere (CI too).
- Changing the answer model, its prompt or its length.
- Italian-specific work; the search explorer's non-streaming `/v1/search` stays as it is.

## Anti-goals

- A faster variant that quietly changes which passages are shown.
- Speed claims not measured on the reference machine, or measured on a warm/cold mix that
  flatters one variant.
- A provisional list that can be mistaken for the final, reranked result.

## Constraints

Zero cost; local models; no Docker; Windows reference machine (Ryzen AI MAX PRO 390, 12
cores / 24 threads, 48 GB), CI on Linux CPU; honest numbers (every number from a committed
file in `eval/results/`, the golden set synthetic and audited by Claude agents, not a
person); tune on `dev`, confirm once on `test`; LF endings; `docs/SETUP.md` and
`docs/MODELS.md` updated for any new dependency or model file.

## Approaches considered

1. **Same model, cheaper PyTorch** (bf16, batch size, threads): no new dependency; gain
   unknown, probably modest. Sorting the pairs by length is already done by
   sentence-transformers 6.3 (`CrossEncoder.predict`), so it is not a lever.
2. **ONNX Runtime, dynamically quantized int8**: the usual CPU path, larger expected gain;
   a new extra (`sentence-transformers[onnx]`, i.e. `optimum-onnx[onnxruntime]`) and a
   locally exported model file; int8 is the variant most likely to change rankings.
3. **Measure first, then choose** (chosen by the author): a short benchmark of the variants
   of 1 and 2 against today's fp32, then the fastest one that passes a quality rule fixed
   in advance. The UI work is the same in every case.

## Design

### 1. Reranker benchmark (`navigator eval rerank-bench`)

- **Input:** every approved answerable `dev` item, both languages. For each, the 50 fused
  candidates are computed once (hybrid search, as in `hybrid_rerank`) and saved, so every
  variant scores exactly the same pairs.
- **Variants** (at least): fp32 PyTorch as today (batch 16; the reference); fp32 with batch
  32 and 50; bf16 PyTorch; threads 24 vs 12; ONNX fp32; ONNX int8 (dynamic quantization,
  the CPU instruction set this machine supports). The builder may drop a variant that does
  not run on this machine, and says so.
- **Per variant:** model load time; rerank time per question (p50, p95) after one warm-up
  question that is not counted; peak memory; and agreement with fp32: rank correlation of
  the 50 scores, share of questions whose top 8 set is identical, share whose top 5 order
  is identical, and recall@5 / MRR on the `dev` labels.
- **Output:** `eval/results/rerank-bench/dev-<variant>.json` and a table in `notes.md`.
- The relevance % shown in the UI comes from these scores, so the bench also scores three
  fixed questions written into the bench before it runs: "What is the capital of France?"
  and two questions the corpus answers (chosen by the builder, one per language). Their
  top scores are reported for every variant; see the rule for the one gate on them.
- Timing noise is large on this machine (the same rerank had a p50 from 9.6 to 13.8 s
  across runs on 2026-12-09/10), so the variants run in one session, interleaved per
  question (every variant scores question 1, then question 2, …), not one after the other.

### 2. Adoption rule (written in `notes.md` and committed before any quality run)

Candidates are the variants at least **20 % faster than fp32 at p50** in the bench (any
variant, with or without a new dependency: smaller gains are inside the timing noise), whose
score for "What is the capital of France?" stays **below 0.05** (the UI must keep showing
an unrelated question as irrelevant). The fastest candidate is adopted only if:
- on `dev` (retrieval run with the variant, both languages): **no item loses recall@5**
  against fp32, and the paired MRR interval contains 0;
- on `dev` answers, only when the variant changes the top 8 or their order for some `dev`
  item (if every top 8 is identical in content and order, the answer prompt is
  byte-identical and answers cannot change except by sampling): unanswerable refused and
  answerable answered no lower than the **lower of two fp32 runs** minus one item each,
  and citation precision and recall intervals overlapping fp32's. The two fp32 runs (made
  under today's settings, golden v3, expansion on) measure the sampling noise of the
  answer model (temperature 0.2, no seed) and are the reference for the latencies too;
- then **once on `test`** (retrieval, both languages): lost items ≤ gained items for
  recall@5, and the MRR interval contains 0.

If the fastest candidate fails on `dev`, the next fastest is tried on `dev`. `test` is
looked at **once**: if the candidate that passed `dev` fails there, fp32 stays and the
result is reported as measured; no second candidate goes to `test`. If no candidate passes,
fp32 stays.

### 3. Choosing the variant in code

- New reranker keys next to `bge-reranker-v2-m3` (e.g. `bge-reranker-v2-m3-bf16`,
  `bge-reranker-v2-m3-onnx-int8`); `Settings.reranker` picks one; every eval run records
  it (it already does in `meta.reranker`).
- An ONNX model is exported locally from the same Hugging Face model, not downloaded from
  a third party; the command and where the file lives are in `docs/SETUP.md` and
  `docs/MODELS.md`.
- CI keeps running; if the default becomes an ONNX variant, CI installs the extra and
  exports the model, or CI pins fp32 and says so (builder's call, written down).

### 4. Provisional passages and progress in the Ask tab

- `Retriever.search` calls an optional hook after fusion, with the fused top 8, before the
  rerank. The answer graph forwards it as a new SSE event **`candidates`** (hits without
  relevance %).
- New SSE event **`stage`**: `{"stage": "rerank" | "expand" | "generate", "t_ms": …}`
  (milliseconds since the request started), sent when a step starts.
- The Ask tab shows the provisional list at once, visibly marked ("Provisional order —
  re-ranking…", dimmed, no relevance %), the current step and a client-side seconds
  counter; `passages` replaces the list; tokens follow. Abstentions and errors behave as
  today.
- The CLI `navigator ask` prints nothing new except the two timings below.

### 5. Measured perceived latency

- Each answer records **`first_candidates_ms`** (request start to the `candidates` event),
  **`first_passages_ms`** (to the `passages` event) and **`first_token_ms`** (to the first
  answer delta), as marks in a separate field, not in
  `timings_ms`: `timings_ms` values are summed into the total latency and the marks would
  count twice.
- `eval answers` stores them; `eval report` shows p50 / p95 of both next to the total; old
  run files without them still load.

## What gets reported

`notes.md` "Phase D": the bench table (speed, memory, agreement, the three fixed
questions), the rule, the `dev` and `test` results, the chosen default, and the
before/after of the four latencies (first candidates, first passages, first token, total)
on `dev` answers. README: the latency line updated only from
committed runs.

## Calls made after the builder check (the author can overturn them)

- `test` is looked at once; a candidate that fails there is not replaced by another.
- The 20 % bar applies to every variant, not only to those with a new dependency.
- The `dev` answer comparison runs only when the variant changes some top 8; its reference
  is the lower of two fresh fp32 runs, to absorb sampling noise.
- Time to the provisional list is measured (`first_candidates_ms`), so the "about 0.1 s"
  claim rests on a number.
- The only gate on scores: the unrelated question stays below 0.05; the two answerable
  checks are reported, not gated.

## Left to the builder

The exact variant list beyond the minimum above; the bench sample size if all `dev` items
take too long (state it); where exported model files live (git-ignored); UI wording and
styling within the anti-goal; the names of the new settings, keys and fields.
