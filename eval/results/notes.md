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

### Source check before the answer (dev, 2026-12-03)

Design: `docs/superpowers/specs/2026-12-03-source-grading-design.md`. One extra call to
`gemma4:26b` reads the question and the 8 passages and returns the passages that help and
whether they cover the question fully, in part or not at all; "none" abstains, "partial"
asks the answer to say what the provisions do not say. Compared with the run without it
(`dev-gemma4-26b-c50`, gate off), on the 63 `dev` items:

- Every unanswerable question was flagged: 8 of 13 refused, the other 5 answered as
  explicitly partial ("the provisions do not say …"); without the check, 10 were refused
  and 3 got partial answers that the system did not mark as such.
- Strict abstention on unanswerable items fell from 10 to 8 of 13: told what is missing,
  the model answers the covered part instead of refusing.
- 49 of 50 answerable questions answered (one lost: "What is the main purpose of
  Regulation (EU) 2019/817?", graded "none"); 11 of the 49 were marked partial, some of
  them wrongly (by hand: "transparency obligations for chatbots" is covered by Art. 50(1)
  but was marked partial).
- Citation precision 0.48 (0.47 without), recall 0.74 (0.75); every citation valid.
- The check costs ~6.3 s per question (p50; 7.3 s p95): p50 20.5 s, p95 27.6 s in total.
  JSON-constrained decoding (`format="json"`) made the call 3-4x slower and was dropped.

Decision, by the rule fixed in the design before the run (adopt if `balanced` does not
drop, precision does not drop, and at least 48 of 50 answerable questions are answered):
`balanced` fell from 0.885 to 0.798, so the check is **not the default**
(`answer_grade = "off"`); it stays available (`--grade partial`, `ANSWER_GRADE=partial`). What it does
well, flagging every unanswerable question, is offset by partial flags on answerable ones.
Next candidates: use the verdict only to refuse ("none") and to drop unhelpful passages,
without the partial instruction; or a stricter definition of "partial" in the prompt.

The run was made with the source-check code not yet committed (`-dirty`).

### Source check, "filter" mode (dev, 2026-12-03)

The variant recorded in the design before its run: the check only refuses when no passage
answers and drops the unhelpful passages; no partial-answer instruction. Same 63 `dev`
items, run at `a3675d5`; off / partial / filter:

- Strict abstention on unanswerable items: 10 / 8 / **11** of 13. The 2 not refused were
  graded partial and answered with what the provisions do say.
- Answerable questions answered: 50 / 49 / 49 of 50 (the same one lost in both modes:
  "What is the main purpose of Regulation (EU) 2019/817?", graded "none").
- `balanced`: 0.885 / 0.798 / **0.913**; citation precision 0.473 / 0.479 / **0.489**;
  recall 0.75 / 0.745 / 0.745; every citation valid.
- Latency p50 18.4 / 20.5 / 18.6 s, p95 23.6 / 27.6 / 23.1 s: the check costs ~6.3 s, won
  back by refusals that skip the answer and by shorter answer prompts.

Decision: by the rule fixed before the run (`balanced` and precision do not drop, at least
48 of 50 answered), `filter` is the default (`answer_grade = "filter"`). The gain is small
and rests on one run per configuration: one more unanswerable item refused, one
answerable item lost. The `test` run will say whether it holds.

## Reported split: `test` (2026-12-04)

All three runs at `9778573`, on the 158 `test` items (126 answerable, of which 90
factual, 22 recital, 14 multi-hop; 32 unanswerable), with the setup chosen on `dev`:
`multilingual-e5-base`, hybrid search with rerank, 50 candidates, no contexts, gate off.

Retrieval (`test-e5-base-hybrid_rerank-c50`): recall@5 0.857, recall@8 0.881, MRR 0.702,
p50 11.5 s; factual recall@5 0.911, recital 0.864, multi-hop 0.500 (14 items). Higher
than on `dev` (recall@5 0.81), which has only one multi-hop item.

Answers, with the source check in `filter` mode (the setup chosen on `dev`) and without:

| test, 158 items | source check off | filter (chosen on dev) |
|---|---|---|
| unanswerable refused | 26 of 32 (0.812) | 25 of 32 (0.781) |
| answerable answered | 125 of 126 (0.992) | 121 of 126 (0.960) |
| balanced | **0.902** | 0.871 |
| citations valid | 1.000 | 0.992 |
| citation precision / recall | 0.517 / 0.852 | **0.558** / 0.860 |
| p50 / p95 | 19.0 / 22.4 s | 20.0 / 24.1 s |

The `dev` gain of the source check (one item each way) did not hold: on `test` it refused
5 answerable questions, 3 of them multi-hop, where each passage covers only part of the
answer and the grader reads that as "no passage answers". What it does gain is citation
precision (+0.04): with the unhelpful passages gone, the answer cites fewer wrong ones.

Decision (2026-12-04): the `test` numbers above are reported as measured, the chosen
`filter` setup next to the run without it. The default goes back to `off`; this is a new
decision taken on `test` evidence, so a later version of the check must be tuned on `dev`
and confirmed on a fresh `test` run, not on these numbers. Multi-hop questions are the
weak spot in both retrieval (recall@5 0.50) and answers: the next step follows
cross-references.

## How sure are these numbers (2026-12-04)

The report now gives each number its 95 % interval and compares paired runs item by item
(section "How sure"). What it shows about the decisions above:

- Source check, `filter` vs off: on `dev` 1 item right only with the check and 1 only
  without (McNemar p = 1.0), so the "gain" that made it the default was no evidence at
  all; on `test` 1 against 6 (p = 0.125), the same direction as the revert but not
  significant either. `partial` vs off on `dev`: 1 against 4 (p = 0.375).
- Contextual retrieval helps dense search (recall@5 +0.14, interval +0.02 to +0.26) and
  makes no difference once reranked (-0.02, interval -0.06 to 0.00): the decision holds.
- Unanswerable refusals on `test`: 26 of 32, interval 0.65-0.91.

From now on an adoption rule asks for an interval of the difference that excludes 0
(or McNemar p < 0.05), not only "does not drop". On sets this small that is a high bar:
it is the reason for a larger golden set (roadmap, phase B).

## Answer review of the `test` run (2026-12-07)

The 40 answers on `eval/review/test-gemma4-26b-c50.md` (the 14 that cite none of the
expected provisions, the 6 answered unanswerable questions, 20 seeded controls) were
labelled by Claude agents, not by a person: for each answer one Sonnet reviewer judged
the answer and the provisions that answer the question, a second checked each statement
against the passage its `[n]` cites; the 17 items with low confidence, disagreement or
inconsistent labels were decided by Opus. Labels and every reviewer's reason are in
`test-gemma4-26b-c50.claude.md` and `.claude.json`; the counts are in "Answer review"
above. They are model labels: a second opinion on the local model, not ground truth.

- When an answer cites an expected provision it is almost always right: 18 of 20
  controls correct, 2 incomplete, none wrong.
- Citing none of the expected provisions is a useful error signal: of those 14 answers,
  6 are wrong and 6 incomplete; 5 of the 6 wrong ones are Italian, as is the retrieval
  gap.
- The golden set is often incomplete (18 of 40, 7 of them among the controls): it
  expects a recital where articles answer too, or one point of a list. Citation
  precision (0.517) is therefore a lower bound.
- 3 of the 6 "unanswerable" questions the system answered are in fact answered by the
  texts (qa-0182, qa-0187, qa-0194): the golden label is wrong, so the refusal rate is
  measured against partly wrong labels.
- 8 of 40 answers have a statement its cited passage does not back, usually one that
  widens the passage's scope (another actor, any harmonisation law, any authority).

Next: golden set v2 (roadmap, phase B) fixes these labels; since they were found on
`test`, the fix is declared and every run is repeated.

## Answer judge: not validated (test, 2026-12-08)

`navigator eval judge` asks `qwen3:30b-a3b-instruct-2507` (thinking off, temperature 0,
16k context; not gemma4, which wrote the answers) the two questions of the review sheet:
is the answer right against the golden set's reference answer and the cited passages,
and is each sentence backed by the passage it cites. The rule, fixed before the first
run: its numbers are reported only if Cohen's kappa against a labelled review sheet is
at least 0.6 on both yes/no outcomes; if not, the prompts are improved on `dev`, never on
the 40 `test` items of the sheet.

Run on the 40 labelled answers (labels by Claude agents, see above): agreement 0.75 on
"right or incomplete" (kappa 0.15) and 0.80 on "every sentence supported" (kappa 0.31).
Not validated; the report withholds its numbers. The judge is lenient: of the 9 answers
labelled wrong or "should have refused" it flags 2 (it calls 7 "incomplete"); of the 8
with an unsupported sentence it flags 3. The first run read 8 of the 40 sentence replies
as unreadable, a bug in our parser (the model wrote the cited passage in the `n` field);
after the fix the replies all read and the kappas went from 0.05 / 0.24 to 0.15 / 0.31,
the correctness prompt and its replies unchanged.

Next for the judge: label a `dev` sheet the same way and work on `dev` (thinking on, a
stricter rubric that asks for the missing or contradicted point before the verdict, or
another local model), then measure once more on the `test` sheet.

## Golden set v2: every item audited by Claude agents (2026-12-08)

The review of the `test` answers found golden labels incomplete or wrong in 21 of 40
items, so every one of the 221 items was audited, not only those 40: fixing only the
items where the system failed would have biased the numbers upward. The audit is by
models, not by a person, and the set stays marked synthetic.

How: for each item one Claude Sonnet agent checked the question and the reference answer
against the official texts, a second one listed the provisions a correct answer needs
(`expected_provisions`, used for recall) and those that also answer it
(`acceptable_provisions`, new: citing them counts for precision, not for recall). Where
they agreed and were sure the decision was automatic (150 items); the other 71 (low
confidence, disagreement, a question flagged as flawed, a change of type, a reference
resting on provisions outside the lists) were decided by Claude Opus. Every decision and
both auditors' reasons are in `eval/golden/audit-v2.jsonl`; `navigator golden apply-audit`
builds the set from it. v1 is kept unchanged in `eval/golden/v1/`.

What changed: 16 questions rejected (not self-contained, ambiguous or with a false
premise: 10 `test`, 6 `dev`); 8 "unanswerable" questions are answered by the texts and
became answerable (qa-0182, 0187, 0194, 0196, 0197, 0202, 0213, 0221); 17 `recital`
questions that ask for a rule now require the article and became `factual` (the recital
is acceptable); 50 items have new required provisions, 128 got acceptable ones, 57 a
corrected reference answer; 76 are unchanged. `test` was audited with the rest, so it is
"already seen" in the same sense as after the answer review; this is declared here.

The stored runs were rescored on v2 (`navigator eval rescore`) without calling any model:
retrieval runs keep their hits, answer runs their answers, so the change below is the
change of labels only. The runs as first scored are in `golden-v1/`; their `commit`
column still names the code that produced the hits and answers.

| `test` | golden v1 | golden v2 |
|---|---|---|
| retrieval items (hybrid_rerank c50) | 126 | 130 |
| recall@5 | 0.857 | 0.840 |
| MRR | 0.702 | 0.690 |
| answer items (unanswerable) | 158 (32) | 148 (18) |
| unanswerable refused | 26 of 32 | 17 of 18 |
| answerable answered | 125 of 126 | 125 of 130 |
| citation recall | 0.852 | 0.851 |
| citation precision | 0.517 | 0.673 |

- Retrieval barely moves on the items both versions score (122: recall@5 0.857 on v1,
  0.854 on v2): the audit added required provisions about as often as it moved one to
  acceptable (33 items each way). The total drops to 0.840 because of the 8 questions
  that became answerable: two multi-hop ones (qa-0194, qa-0213) are not found at all.
- Most of the low citation precision was the labels: answers cited provisions that also
  answer the question. With acceptable provisions it is 0.67 (0.75 with the source
  filter).
- Most missed refusals were labels too: of the 6 "unanswerable" questions the model
  answered, 4 are answered by the texts (qa-0182, 0187, 0194, 0202) and 1 was rejected
  (qa-0220); only qa-0181 remains, so it refuses 17 of 18. The other side moves the
  opposite way: 4 of the 5 answerable questions it does not answer are ones that changed
  type (qa-0196, 0197, 0213, 0221; the fifth, qa-0040, was already missed on v1).
- The 8 questions that became answerable were never searched in the stored `test`
  retrieval run (unanswerable items are not scored), so `test` retrieval was run again
  on v2, same configuration: 130 items, recall@5 0.840 (interval 0.78-0.89), MRR 0.690;
  the hits of the 122 items already searched are identical to the first run.
- On `dev` the reranked runs gain recall@5 (0.81 to 0.85 without contextual retrieval);
  contextual retrieval stays off (reranked: -0.04, interval -0.11 to 0.00).
- The answer judge was run with v1 reference answers; it is not validated either way.
