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
