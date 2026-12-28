# Answer context: measure what the model is shown, then show it better

Short design, 2026-12-21. Source: `docs/gap-analysis-2026-12-21.md` (gaps E1, E2, G1, G2).
The author asked to proceed with its first two proposals ("Procedi con i punti e tieni
traccia"); the third, sub-question search for multi-hop (G3), follows in its own design.

## Why

In the committed `dev` answer run the model cites an expected provision 74 times out of
the 76 it was shown one, and 0 times out of 29 it was not: what limits the answers is what
the search puts in front of the model. Two cheap causes: recitals take 37 % of the 8
passages shown, and expected provisions sit at ranks 9-15 while the 8 passages use at most
~2,500 of 8,192 context tokens. Neither can be measured well today: answer runs do not
record the passages shown, the headline is recall@5 while the model reads 8, and the
intervals treat 74 questions asked in two languages as 148 independent items.

## Goals

1. **Measure (E1, E2).** Answer runs record the passages shown and report the share of
   expected provisions shown (`shown_recall`), the share cited when shown, and citation
   recall over all answerable items (a refusal counts 0). `eval retrieval --as-answered`
   searches exactly as the answer path does (expansion per language, passages, recital
   cap) and reports `recall@shown`. Paired comparisons can resample questions instead of
   items (a translation goes with its source).
2. **Change the composition (G1, G2), off by default.** Two settings: `answer_passages`
   (default 8) and `search_max_recitals` (default off). With a cap of N, at most N recital
   chunks are among the passages shown; the recitals over the cap give way to the next
   chunks of the ranked list, in order. This is the variant the gap analysis simulated
   and ran once (12 passages, at most 2 recitals).
3. **A gate fixed in code before the runs** decides whether the candidate (12 passages, at
   most 2 recitals) goes on; adoption as the default also needs `dev` questions about
   recitals (none exist: the 10 recital items are all in `test`), which is a later step.

## Non-goals

- One slot per provision (dropping the second part of a split recital): proposed by the
  analysis, never measured; not built.
- Sub-question search (G3), list chunking (G4), "exact detail" refusals (A1): later.
- Any `test` run: needs the author's OK, after the recital questions exist.

## The gate (fixed before any run; `navigator/eval/context_gate.py`)

- **Retrieval rule** (no model; `dev`, `--as-answered`): `recall@shown` of the candidate
  against the baseline (8 passages, no cap), paired over questions: change > 0 with the
  95 % interval above 0, and no item loses.
- **Answer rule** (three runs per side on the 86 original `dev` items, current code):
  per-item mean over the runs; citation recall over all answerable items up with the
  paired 95 % interval above 0; mean over the runs of: unanswerable refused ≥ 9 of 12,
  answerable answered ≥ 70 of 74, citation precision ≥ 0.60. First-token p50 reported.
- Only if the retrieval rule passes are the six answer runs made (~2 h of model time).

## Calls made by Claude (the author can overrule)

- The cap counts recital chunks, not recital provisions (as simulated and measured).
- The cap needs `hybrid_rerank` (like the expansion), and applies after the expansion.
- `eval answers --originals` skips the translated items, so new answer runs stay on the
  same 86 items as every committed one.
- The answer gate uses means over three runs because committed runs of one configuration
  differ by 1-3 items.

## Addendum (2026-12-21, after golden v5): a second candidate, 12 passages without a cap

The first candidate failed the recital rule of golden v5 (`eval/results/notes.md`). The
author asked to try 12 passages without a recital cap (`ANSWER_PASSAGES=12`, no
`SEARCH_MAX_RECITALS`): its 12 passages contain today's 8, so no item can lose shown
recall. Written before any run of it; the rules are the ones already in
`navigator/eval/context_gate.py`, unchanged:

1. `eval context-gate --rule recitals` on `eval retrieval --split dev --as-answered` runs of
   golden v5 (base `...-answered-k8.json`, candidate `...-answered-k12.json`): the retrieval
   rule (rises, interval above 0, no item lost) and no fall on the recital items.
2. Only if 1 passes: `eval context-gate --rule answers` on three `eval answers --split dev
   --originals` runs a side on golden v5 (99 items: 87 answerable, 12 unanswerable), base
   and candidate interleaved, new base runs too (the v4 runs scored 86 items). Thresholds as
   shares, as written: refused ≥ 9/12, answered ≥ 70/74 (≥ 83 of 87), precision ≥ 0.60,
   citation recall over all answerable up with its interval above 0. Files
   `dev-gemma4-26b-c50-xpin3-orig-v5-run{1,2,3}.json` and `...-xpin3-k12-orig-v5-run{1,2,3}.json`.
3. Adoption as the default still needs a `test` run with the author's OK.

## Addendum (2026-12-28): the confirmation on `test`

Written and committed before the last `dev` answer run ended and before any `test` run of
either side. The author asked to close this choice and publish. If the second candidate
passes the answer rule on `dev`, it runs once on `test` next to a new baseline run (12 and
8 passages, both `eval retrieval --as-answered` and `eval answers`, golden v5, 173 items):
`eval context-gate --rule test`.

- The retrieval rule holds on `test`.
- Citation recall over all answerable items does not fall. The interval is reported, not
  required: one run a side.
- At most one more unanswerable question answered, at most two more answerable ones
  refused, citation precision at 0.60 or more.

If it fails either gate the defaults stay at 8 passages. The baseline run on `test` is made
in both cases: the published results need the current configuration.

_Outcome (2026-12-28):_ the candidate failed the answer rule on `dev`, so only the baseline
runs on `test`.
