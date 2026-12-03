# Source grading before the answer — design (short)

Date: 2026-12-03 · Status: approved by the author (option B)

## Intent

The reranker says whether a passage is about the question's topic, not whether it answers
it. On `dev`, the synthetic unanswerable questions ask for a detail the AI Act does not
give ("the exact deadline", "the exact fee") on topics it does cover, so the reranker
scores their passages as relevant and the gate cannot separate them; 3 of 13 got partial
answers. An LLM that reads the question and the passages together can tell "answers",
"answers in part" and "does not answer", and drop the passages that do not help.

## Approaches

| Approach | Cost per question | Verdict |
|---|---|---|
| A. One LLM call per passage (yes/no) | +8-10 s | Dropped: slowest, no view of coverage across passages |
| B. One call over the question and all 8 passages, JSON verdict | +4-6 s | **Chosen by the author** |
| C. The answer call lists the useful passages first | +0 s | Dropped: not measurable on its own, less reliable |

## Design

- New graph node `grade` between the relevance gate and `generate`. One non-streamed call to
  the answer model (`gemma4:26b`, thinking off, JSON output) returns
  `{"relevant": [n, ...], "coverage": "full" | "partial" | "none", "missing": str | null}`.
- `coverage == "none"` or no relevant passage → abstain without writing an answer (reason
  `no_relevant_source`).
- Otherwise the answer prompt shows only the relevant passages, keeping their original
  numbers; the citation check accepts only those numbers.
- `coverage == "partial"` → the prompt says what is missing and asks the model to state
  plainly what the provisions do not say; the result carries `coverage` and `missing`, and
  the UI shows "Partial answer: the provisions do not say …".
- Grading fails open: a reply that is not valid JSON, or numbers outside 1..8, means "not
  graded" (all passages kept, `coverage` null), recorded in the result.
- Stream event `graded` (relevant, coverage, missing) so the UI can mark unused sources.
- Setting `answer_grade` (default decided by the eval below); `navigator ask --no-grade`,
  `navigator eval answers --no-grade` for the comparison.

## Measured, with the rule fixed before the run

`navigator eval answers --split dev` with grading on, compared with the gate-off run at the
same commit. New metrics: `abstain_or_partial_on_unanswerable` (an unanswerable question
refused or answered as explicitly partial) and `partial_on_answerable`.

Adopt grading as the default if, on `dev`: `balanced` does not drop, citation precision
does not drop, and `answer_on_answerable` stays ≥ 0.96 (at most 2 of 50 answerable
questions lost). The result and the decision go in `eval/results/notes.md` either way.

## Non-goals

A different (smaller) grading model — possible later with routing (milestone 3);
grading recitals differently from articles.

## Variant "filter" (added 2026-12-03, before its run)

The first run (`partial` mode) flagged every unanswerable question but lost strict
abstentions: told what is missing, the model answers the covered part. Variant: the verdict
only refuses ("none") and drops the unhelpful passages; the answer prompt gets no "partial"
instruction, and the answer carries no partial note (the coverage is still recorded for
the metrics). Setting `answer_grade`: `off` | `filter` | `partial`; `--grade <mode>` on
`ask` and `eval answers`. Measured on `dev` against the run without the check; same
adoption rule as above.
