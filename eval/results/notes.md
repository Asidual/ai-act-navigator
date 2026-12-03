### Lexical ranking (dev, 2026-12-03)

Lexical search ranks with `ts_rank(tsv, query, 1)` (score divided by 1 + log of the
document length). The unnormalised `ts_rank_cd` used before favoured long list chunks and
pulled `hybrid` below `dense` alone; the `dev` runs above were repeated after the change.

### Contextual retrieval (dev, 2026-12-03)

Each chunk got a 1-2 sentence context, in its own language, written by `gemma4:26b`
(Ollama, thinking off) from the chunk and its article: 2583 contexts, none empty, about
1.6 s per chunk on the reference iGPU (~1 hour in total). The `+ctx` index embeds the
context line followed by the chunk; lexical search and the reranker still read the chunk
text, so the `+ctx` lexical run equals the plain one.

Recall@5 on the 50 scored `dev` items (one item = 0.02), without → with contexts:
dense 0.51 → 0.65, hybrid 0.61 → 0.63, hybrid_rerank c20 0.77 → 0.77,
hybrid_rerank c50 0.81 → 0.79.

Decision: contexts are not the default. The rule fixed before the runs was "adopt only if
`dev` recall@5 improves by at least 0.02"; for the best configuration (hybrid_rerank, 50
candidates) it does not. Contexts help dense search a lot (R@1 0.29 → 0.45) but add
nothing once the cross-encoder reranks the candidates. Open: whether a fast mode without
the reranker should use dense `+ctx` instead of hybrid.

### Cited answers (dev, 2026-12-03)

`navigator eval answers --split dev` ran the answer graph on the 63 `dev` items with the
relevance gate off (`gemma4:26b`, thinking off, 8 passages from hybrid_rerank with 50
candidates), recording each item's best reranker score; `navigator eval tune-gate` then
recomputed the threshold sweep from the per-item results.

- All 50 answerable items were answered; 10 of the 13 unanswerable items were refused by the
  model itself. The 3 others are partial answers rather than invented ones: each says what
  the provisions do say and, in the English case, that "the provided passages do not
  specify" the deadline asked for. The metric counts them as failures to abstain.
- Every answer passed the citation check on the first draft (no rewrite was needed).
- Citation recall 0.75, precision 0.47: answers cite 2.8 provisions on average, while most
  golden items expect one, so precision is a lower bound (a second, relevant provision
  counts as a miss).
- Latency per question: p50 18.4 s, p95 23.6 s on the reference machine; of which the
  rerank of 50 candidates on CPU ~11 s (p50) and writing the answer ~7.4 s (p50, 9.2 s
  p95). The first question includes loading the model.

Decision: the relevance gate defaults to 0 (off). On `dev` every threshold above 0 turns
answerable questions into abstentions without catching more unanswerable ones: the
synthetic unanswerable questions ask for a missing detail about a topic the AI Act does
cover ("the exact form", "the exact fee"), so the reranker scores their passages as
relevant (up to 0.98). Off-topic questions are not in the golden set; checked by hand,
"What is the capital of France?" and "Come si fa la carbonara?" are refused by the model
with the gate off, at the cost of one model call (~10 s). The next improvement aimed at
these cases is an LLM check of each source against the question.

The run file was made at commit `e129779` (clean). A first run with the same code before
it was committed gave the same abstention and validity figures; recall and precision
moved by 0.01-0.02, as the answers are generated text.
