# Milestone 1b — cited answers with abstention — design (short)

Date: 2026-12-03 · Status: approved by the author

## Intent

Turn retrieval into answers: the user asks a question, the assistant answers only from the
retrieved provisions, cites every claim, and abstains when the texts do not answer. It
implements the Q&A path of the main spec (section 6, "Agent (LangGraph)") in its first,
measurable form; improvements come one at a time after it works.

## Goals (tonight)

- **Answer graph** (LangGraph): retrieve (hybrid + rerank, top 8) → relevance gate (if the
  best reranker score is below a threshold, abstain without calling the LLM) → generate
  (`gemma4:26b`, thinking off, only from the numbered passages `[1]…[8]`, every claim cited
  as `[n]`, or the exact marker `NO_ANSWER`) → citation check (every `[n]` exists among the
  passages, at least one citation in a non-abstained answer; on failure regenerate once,
  then abstain) → final answer with citations mapped to provisions.
- **API** `POST /v1/ask` streaming Server-Sent Events: passages, answer tokens, final result
  (answer, citations with provision text, abstained + reason, check result, timings).
  Ollama down → a clear error naming how to start it.
- **CLI** `navigator ask "question" --lang en`.
- **UI**: an "Ask" tab next to the search explorer: the answer streams in, citations are
  clickable and open the provision text, sources listed with their relevance, abstention
  shown as such, the legal notice always visible.
- **Answer eval** on `dev`: abstention accuracy (unanswerable items abstain, answerable do
  not), citation validity, citation precision and recall against the expected provisions,
  latency p50/p95. The run records each item's best relevance so the abstention threshold
  is tuned on `dev` offline; the chosen threshold and its reason go in
  `eval/results/notes.md`. Results are marked synthetic like every table.

## Later (one improvement at a time)

LLM relevance check of each source (the author's idea); following cross-references for
multi-hop questions; question rewriting; LLM-judged faithfulness (reported as an
unvalidated judge, never a gate); `test` runs and the CI baseline.

## Non-goals

Conversation memory (each question stands alone), Postgres checkpoints (assessment,
milestone 2), routing between models (milestone 3), hosted models.

## Anti-goals

An answer citing a provision that does not say what it claims; an uncited claim presented
as the law; a number in the README that the repository cannot reproduce.

## Decided

- LangGraph for the answer path, as the spec says; the retriever is reused unchanged.
- `gemma4:26b` through LiteLLM/Ollama, `think=False`, temperature 0.3 or lower.
- The relevance gate comes first for abstention (fast, measurable); the LLM relevance check
  is the first improvement after tonight.

## Builder's calls (open to correction)

- Answer language = the selected corpus language (EN/IT), as in the explorer.
- Citation labels built from provision ids: `Art. 27(1)(f)`, `Annex III, point 5`,
  `Recital 96` (Italian: `Art. 27, par. 1, lett. f)`, `Allegato III, punto 5`,
  `Considerando 96`).
- A passage from a recital is marked non-binding in the prompt and in the UI.
- Retrieval candidates default to 50 (best measured recall), configurable.
