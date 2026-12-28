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
  Corrected to 6 on 2026-12-08: the reviewers had been shown the cited points without
  the lead-in the answer model saw (see "Answer judge on `dev`" below).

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
another local model), then measure once more on the `test` sheet. (Done, below; against
the corrected `test` labels this run's kappas are 0.15 and 0.02.)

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

## Answer judge on `dev`: still not validated (2026-12-08)

A `dev` review sheet, labelled the same way as the `test` one (two Claude Sonnet reviewers
per answer, Opus on the 18 doubtful items; not a person), holds all 48 answers the system
gave on `dev` (golden set v2), not a sample: with few wrong answers, every one counts for
the kappa. Labels: 30 correct, 12 incomplete, 3 wrong, 3 should have refused; 6 with a
statement its passage does not back (5 after the recheck below). Sheet and reasons:
`eval/review/dev-gemma4-26b-c50.claude.md` and `.claude.json`.

A flaw found on the way, in the reviewers' input and in the judge's: both were shown a
cited point as its bare text, while the answer model sees the indexed passage, with the
heading and the parent's lead-in ("Training, validation and testing data sets shall be
... Those practices shall concern in particular:" before point (h)). A sentence backed
only by the lead-in then looks unsupported. Fixed in `provision_texts` (a provision that
is its own chunk now reads as the answer model saw it), which the judge and new review
sheets use. Opus rechecked every "unsupported" label of both sheets with the full
passages: 3 of 14 changed to supported (`dev` qa-0084; `test` qa-0071, qa-0143), the
other 11 widen or drop a scope, a qualifier or an actor. The `test` sheet was corrected
for this reason only, and its JSON keeps the recheck. The first judge run on `test` had
the same blind spot as its labels: against the corrected labels its "supported" kappa
falls from 0.31 to 0.02, so part of the earlier agreement was the shared artefact.

Then three rubrics on `dev` (qwen3, thinking off; `navigator eval judge --rubric`), all
with the full passages:

| rubric (`dev`, 48 answers) | answer agree | answer κ | supported agree | supported κ |
|---|---|---|---|---|
| v1, the prompts first measured on `test` | 0.917 | 0.467 | 0.938 | 0.633 |
| v2: points and quoted evidence before each verdict | 0.739 | 0.283 | 0.913 | 0.292 |
| v3: missing and changed claims listed first; v1 sentence check | 0.870 | 0.330 | 0.935 | 0.631 |

- No rubric reaches kappa 0.6 on "answer right or incomplete", so by the rule fixed before
  the first run the judge stays unvalidated, its numbers stay withheld, and the `test`
  sheet was not used again. The rule chosen before the v3 run: the rubric with the best
  lower kappa on `dev` would be measured once on `test`, only if it passed on `dev`.
- v1 does not call an answerable question's answer "wrong" (the 3 wrong answers come out
  "incomplete"). v2 swings the other way: it calls 11 right or incomplete answers wrong,
  7 of them for the remark that recitals are not binding, which it reads as an added
  claim. v3 exempts that remark but still swaps "incomplete" and "wrong" both ways.
- The sentence check agrees with the labels once it sees the passages as the answer
  model did (kappa 0.63 with v1's prompt, twice); the bare text was most of its earlier
  problem. Kappa on 5 or 6 negatives is unstable: one item moves it by about 0.1.
- Iterating further on these 48 answers would fit the prompt to their noise. What would
  help: more negative examples (a sheet of deliberately wrong answers, or the next
  `test` v2 run), a thinking model as judge, or splitting the validation by outcome,
  which would need a new rule set before any further `test` measurement.

## Phase C on `dev` (English): the grid and the rule for `test` (2026-12-10)

Golden set v3 (synthetic, audited by Claude agents, not a person), `dev`, English only:
24 factual and 29 multi-hop items (14 `xref`, 15 `same_article`; no old `v1` multi-hop
item is English and in `dev`). Every run: `e5-base`, `hybrid_rerank`, 50 candidates, at
`fad4bf2`, files `dev-en-e5-base-hybrid_rerank-c50*.json`. Lost / gained count the items
whose recall@5 fell / rose against off (`navigator eval compare`).

| configuration | factual R@5 (lost / gained) | multi-hop R@5 (lost / gained) | `xref` | `same_article` | `chars@5` | p50 total |
|---|---|---|---|---|---|---|
| off | 0.868 | 0.517 | 0.571 | 0.467 | 852 | 11.2 s |
| expand, rerank, top 3 | 0.868 (0 / 0) | 0.517 (0 / 0) | 0.571 | 0.467 | 852 | 10.6 s |
| expand, rerank, top 5 | 0.868 (0 / 0) | 0.517 (0 / 0) | 0.571 | 0.467 | 852 | 10.9 s |
| expand, pin, top 3 | 0.847 (1 / 1) | 0.552 (1 / 3) | 0.607 | 0.500 | 842 | 15.2 s |
| expand, pin, top 5 | 0.847 (1 / 1) | 0.534 (3 / 4) | 0.643 | 0.433 | 837 | 11.6 s |
| parent | 0.889 (0 / 1) | 0.534 (0 / 1) | 0.571 | 0.500 | 993 | 11.7 s |
| parent + pin, top 3 | 0.868 (1 / 2) | 0.552 (1 / 3) | 0.607 | 0.500 | 979 | 15.3 s |

- With rerank placement the added passages never reach the top 5: every item's top 5 is
  the same as off. The cross-encoder ranks the referenced text below what the question
  matches directly.
- Pin top 3 gains on both kinds of pair (`xref` +1 item net, `same_article` +1), so the
  gain is not only on cross-reference pairs; all intervals include 0 (multi-hop -0.03 to
  +0.10). Pin top 5 adds more `xref` hits but pushes out `same_article` ones.
- Parent covers `same_article` pairs by construction (two paragraphs of one article become
  one passage); it gains one item of each type and shows 17 % more text. On top of pin 3 it
  finds the same multi-hop items as pin 3 alone and only wins back the factual item.
- Latency is noisy: the rerank step alone has a p50 from 9.6 to 13.8 s across runs of the
  same reranking work, so p50 differences of under ~3 s say little here.

**Choice (rule of the plan):** the best multi-hop recall@5 among configurations that lose
at most one factual item against off. Pin top 3 and parent + pin top 3 tie at 0.552; the
tie goes to the cheaper: pin top 3 (p50 15.2 s against 15.3 s, and 842 characters against
979). The `test` runs are off and `--expand-placement pin --expand-top 3`, nothing else.

**Adoption rule for `test` (English), fixed 2026-12-10 before any `test` run** (from the
phase C design): pin top 3 becomes the default only if (a) the paired bootstrap 95 %
interval of the multi-hop recall@5 change, over all English `test` multi-hop items,
excludes 0, and (b) factual recall@5 loses at most one item. The result is reported in
any case, by pair kind (`xref`, `same_article`, `v1`), with the added latency and
`chars@5`. A gain only on `xref` and `v1` items (both built from cross-references) is
reported as such, not as a multi-hop gain. The rule is not changed after the run.

## Phase C on `test` (English): pin top 3 adopted (2026-12-10)

Golden set v3 (synthetic, audited by Claude agents, not a person), `test`, English only:
55 factual, 31 multi-hop (14 `xref`, 11 `same_article`, 6 old `v1`) and 6 recital items.
Two runs at `6c61dfa`, after the rule above was committed: off
(`test-en-e5-base-hybrid_rerank-c50.json`) and pin top 3 (`...-c50-xpin3.json`).

| `test` English | off | pin top 3 | paired change (95 %) |
|---|---|---|---|
| multi-hop recall@5 (31) | 0.522 | 0.573 | +0.051 (+0.008 to +0.105); 4 items gained, 0 lost |
| — `xref` (14) | 0.548 | 0.619 | 2 gained, 0 lost |
| — `v1` (6) | 0.444 | 0.542 | 2 gained, 0 lost |
| — `same_article` (11) | 0.530 | 0.530 | no change |
| factual recall@5 (55) | 0.945 | 0.927 | 1 lost (qa-0062), 0 gained |
| recital recall@5 (6) | 0.833 | 0.833 | no change |
| all items: recall@5 / MRR | 0.795 / 0.672 | 0.802 / 0.665 | |
| `chars@5` | 869 | 853 | |
| p50 / p95 total | 12.3 / 14.7 s | 13.6 / 18.4 s | expansion step p50 0.17 s |

**Rule:** (a) the multi-hop interval excludes 0, (b) one factual item lost: **adopted**.
Pin top 3 is now the default of the search API, `navigator search`, `navigator ask` and
`eval answers`, in English only (`search_expand = "pin:3"`, `search_expand_langs = ["en"]`):
Italian was never measured with it. `eval retrieval` keeps its own flags, off by default.

What the gain is, and is not:
- **It is a gain on questions that follow a cross-reference, not on multi-hop questions in
  general.** All four items gained are `xref` or `v1`, both built from the parsed
  cross-references that the expansion follows, so the test partly replays the generator's
  recipe. Pairs of two paragraphs of one article (`same_article`), which no reference
  links, do not move.
- The margin is narrow: the lower end of the interval is +0.008.
- Pinning pushes the reranker's own order down: one factual item drops from the top 5
  to the top 8, three multi-hop items lose one provision from the top 3 and one `xref`
  item (mh-0015) loses its only provision in the top 8; MRR falls slightly. The text shown
  does not grow.
- The p50 latency of search rises by about 1.3 s across runs (the rerank itself varies by
  seconds between runs); the tail rises more (p95 +3.7 s).
- Answers with the expansion are not measured yet: the answer model now sees the pinned
  passages in English, and the next `eval answers` run on `dev` records it in its `meta`
  and its file name (`-xpin3`).

## Phase D: the rule for a faster reranker (fixed 2026-12-11, before any run)

From the phase D design (`docs/superpowers/specs/2026-12-10-latency-design.md`). Quality is
not traded for speed: the same model (`BAAI/bge-reranker-v2-m3`) and the same 50
candidates, run differently (keys in `backend/navigator/retrieval/rerank.py`).

**Bench** (`navigator eval rerank-bench --split dev`): every approved answerable `dev`
item, both languages; the fused candidates are computed once and every key scores the same
pairs, interleaved per question and rotated, after one uncounted warm-up question.

**Candidates** are the keys at least **20 % faster than fp32 at p50** in the bench (speed-up
≥ 1.20), whose top score for "What is the capital of France?" stays **below 0.05**. The
fastest candidate is adopted only if:
- on `dev` (retrieval, both languages, no expansion, fp32 and the key run fresh at the same
  commit): **no item loses recall@5** against fp32, and the paired MRR interval contains 0;
- on `dev` answers, only when the key changes the top 8 or their order for some `dev` item
  in those retrieval runs: unanswerable refused and answerable answered no lower than the
  **lower of two fp32 runs** minus one item each, and the citation precision and recall
  intervals overlapping those of both fp32 runs. The answer runs use the product settings
  (expansion pin 3 in English); the two fp32 runs also give the "before" latencies;
- then **once on `test`** (retrieval, both languages, no expansion, fp32 and the key run
  fresh): lost items ≤ gained items for recall@5, and the MRR interval contains 0.

If the fastest candidate fails on `dev`, the next fastest is tried on `dev`. `test` is
looked at once: if the candidate that passed `dev` fails there, fp32 stays and the result
is reported as measured; no second candidate goes to `test`. If no candidate passes, fp32
stays. The rule is not changed after the runs.

## Phase D: reranker benchmark on `dev` (2026-12-11)

Golden set v3 (synthetic, audited by Claude agents, not a person), `dev`, the 74 approved
answerable items (53 English, 21 Italian). `navigator eval rerank-bench --split dev`
(`eval/results/rerank-bench/`), code at `f54d663` (the `-dirty` mark in the files comes
from one uncommitted line of `.gitignore`, not from code). Every key scores the same 50
fused candidates per question; keys interleaved and rotated per question, one uncounted
warm-up question. Rerank time of 50 candidates per question; agreement with
`bge-reranker-v2-m3` (fp32, batch 16, torch's 12 threads). Recall@5 / MRR here re-rank the
fused candidates only (no partial-chunk flags), so they are comparable between keys, not
with the retrieval runs. The last three columns are the top score for the three fixed
questions ("What is the capital of France?", "Who must carry out a fundamental rights
impact assessment?", "Quali pratiche di IA sono vietate?").

| key | p50 s | p95 s | speed-up | load s | load RSS MB | Spearman | same top 8 | same top 5 order | recall@5 | MRR | France | FRIA (en) | prohibited (it) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `bge-reranker-v2-m3-onnx-int8` | 2.37 | 3.06 | 4.42 | 2.31 | 647 | 0.9834 | 0.392 | 0.257 | 0.734 | 0.624 | 0.0005 | 0.991 | 0.999 |
| `bge-reranker-v2-m3-int8` | 2.84 | 3.82 | 3.69 | 4.76 | 3276 | 0.9520 | 0.203 | 0.054 | 0.701 | 0.607 | 0.0011 | 0.987 | 0.999 |
| `bge-reranker-v2-m3-bf16` | 4.50 | 5.83 | 2.33 | 3.64 | 1458 | 0.9995 | 0.905 | 0.892 | 0.721 | 0.633 | 0.0002 | 0.993 | 1.000 |
| `bge-reranker-v2-m3-onnx` | 5.80 | 8.20 | 1.80 | 3.09 | 365 | 1.0000 | 1.000 | 1.000 | 0.721 | 0.628 | 0.0002 | 0.993 | 1.000 |
| `bge-reranker-v2-m3-t24` | 7.87 | 9.32 | 1.33 | 0.0 | 0 | 1.0000 | 1.000 | 1.000 | 0.721 | 0.628 | 0.0002 | 0.993 | 1.000 |
| `bge-reranker-v2-m3` | 10.46 | 13.63 | 1.00 | 3.66 | 2584 | 1.0000 | 1.000 | 1.000 | 0.721 | 0.628 | 0.0002 | 0.993 | 1.000 |
| `bge-reranker-v2-m3-b32` | 12.04 | 15.17 | 0.87 | 0.0 | 0 | 1.0000 | 1.000 | 1.000 | 0.721 | 0.628 | 0.0002 | 0.993 | 1.000 |
| `bge-reranker-v2-m3-b50` | 14.14 | 18.53 | 0.74 | 0.0 | 0 | 1.0000 | 1.000 | 1.000 | 0.721 | 0.628 | 0.0002 | 0.993 | 1.000 |

- Load RSS 0: the key shares the fp32 weights already loaded (only batch size or threads
  differ). Peak memory of the whole bench process: 14.9 GB.
- Larger batches are slower on this CPU (more padding per batch); 24 threads instead of 12
  gain 25 %.
- ONNX fp32 gives the same scores and rankings as PyTorch fp32 (Spearman 1.0000, every
  top 8 identical), 1.8 times faster. bf16 keeps the same top 8 in 90 % of questions.
- The two int8 keys are the fastest (4.4 and 3.7 times) but change the top 8 of most
  questions (61 % and 80 %), though the score lists still correlate at 0.98 / 0.95.
- All keys keep the unrelated question near 0 (at most 0.0011).

**Candidates by the rule** (speed-up ≥ 1.20, France < 0.05), fastest first: `onnx-int8`
(4.42), `int8` (3.69), `bf16` (2.33), `onnx` (1.80), `t24` (1.33). They go to the `dev`
retrieval runs in this order.

## Phase D: the candidates on `dev` retrieval (2026-12-11)

Golden set v3 (synthetic, audited by Claude agents, not a person), `dev`, 74 answerable
items, both languages, no expansion, 50 candidates; all four runs at `f06ee8a`
(`eval/results/phase-d/dev-<key>.json`). Paired against fp32
(`navigator eval compare --key recall@5 | mrr`); "top 8 differs" counts items whose eight
provision ids differ in content or order.

| key | recall@5 | items lost / gained (recall@5) | MRR | MRR change (95 %) | top 8 differs | rerank p50 |
|---|---|---|---|---|---|---|
| fp32 (`bge-reranker-v2-m3`) | 0.721 | | 0.622 | | | 12.5 s |
| `onnx-int8` | 0.734 | 1 / 2 | 0.618 | -0.003 (-0.023 to +0.016) | 72 of 74 | 2.7 s |
| `int8` | 0.701 | 4 / 2 | 0.601 | -0.020 (-0.064 to +0.026) | 74 of 74 | 3.4 s |
| `bf16` | 0.721 | 0 / 0 | 0.626 | +0.005 (0.000 to +0.011) | 19 of 74 | 5.3 s |

By the rule (no item may lose recall@5):
- `onnx-int8` **fails**: one item drops out of the top 5, although two others enter it and
  recall@5 rises on balance. The rule asks for no loss, not for a better balance.
- `int8` **fails**: four items lost.
- `bf16` **passes** the retrieval part: no item lost, MRR interval contains 0 (two items
  move up). It changes the top 8 of 19 items, so the answer comparison runs: two fp32
  answer runs and one with `bf16`, product settings (expansion pin 3 in English).
- `onnx` and `t24` (slower) are run only if `bf16` fails the answer part.

## Phase D: `dev` answers, fp32 twice and `bf16` (2026-12-17)

Golden set v3 (synthetic, audited by Claude agents, not a person), `dev`, 86 items (74
answerable, 12 unanswerable), product settings (expansion pin 3 in English, source check
off), all three runs at `f06ee8a` (`eval/results/answers/dev-gemma4-26b-c50-xpin3*.json`).
Intervals: bootstrap over items (fixed seed).

| run | unanswerable refused | answerable answered | citation precision (95 %) | citation recall (95 %) | total p50 / p95 | rerank p50 | first passages p50 / p95 | first token p50 / p95 |
|---|---|---|---|---|---|---|---|---|
| fp32, run 1 | 10 of 12 | 72 of 74 | 0.678 (0.601-0.755) | 0.762 (0.681-0.838) | 20.3 / 27.0 s | 11.8 s | 12.5 / 16.6 s | 18.4 / 24.9 s |
| fp32, run 2 | 10 of 12 | 70 of 74 | 0.669 (0.590-0.748) | 0.762 (0.676-0.836) | 19.0 / 22.8 s | 11.0 s | 11.9 / 15.1 s | 17.5 / 20.8 s |
| `bf16` | 10 of 12 | 72 of 74 | 0.682 (0.605-0.759) | 0.769 (0.687-0.845) | 12.2 / 14.7 s | 4.5 s | 4.8 / 6.8 s | 10.6 / 12.6 s |

The first candidates reach the client in 0.05-0.06 s (p50) in all three runs. The two
fp32 runs differ by two answerable items and one citation-check retry (run 2): the noise
of the local model at temperature 0.2.

By the rule: refused 10 ≥ 10 - 1, answered 72 ≥ 70 - 1, and the precision and recall
intervals of `bf16` overlap those of both fp32 runs, so **`bf16` passes the `dev` answer
part**. Next and last: `test` retrieval, fp32 and `bf16`, once.

## Phase D: `test` retrieval, fp32 and `bf16`, once (2026-12-17)

Golden set v3 (synthetic, audited by Claude agents, not a person), `test`, 155 answerable
items, both languages, no expansion, 50 candidates; both runs at `720c13a`
(`eval/results/phase-d/test-*.json`), compared with `navigator eval compare`.

| key | recall@5 | MRR | recall@5 EN / IT | rerank p50 / p95 |
|---|---|---|---|---|
| fp32 (`bge-reranker-v2-m3`) | 0.791 | 0.672 | 0.795 / 0.786 | 10.7 / 13.0 s |
| `bf16` | 0.791 | 0.673 | 0.795 / 0.786 | 4.3 / 5.3 s |

Paired against fp32: recall@5 lost 0, gained 0 (change 0.000); MRR +0.0001 (95 % interval
0.000 to +0.0003, one item moves up). By the rule (lost ≤ gained, MRR interval contains 0)
**`bf16` passes and becomes the default reranker** (`Settings.reranker`), same weights and
same 50 candidates, about 2.5 times faster on the rerank.

Latency before and after, from the `dev` answer runs above (product settings): total p50
19.0-20.3 s → 12.2 s; first reranked passages p50 11.9-12.5 s → 4.8 s; first answer token
p50 17.5-18.4 s → 10.6 s; the provisional candidates arrive in 0.05-0.06 s either way.
The key needs no extra dependency (PyTorch bfloat16 on CPU); CI is unchanged, because the
fast tests never load a reranker and the retrieval gate is not active yet.

## Commit ids (2026-12-18)

The history was rewritten to remove a third-party PDF; the commit ids quoted above and the
`git_sha` of the run files are those of the old history. `commit-map.md` maps each of them
to the same commit today.

## Golden v4: translated `dev` pairs (2026-12-20)

For the Italian diagnosis (design `docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`)
every approved answerable `dev` item of v3 was translated into the other language by
`gemma4:26b` (74 of 74 replies usable): 53 English → Italian, 21 Italian → English, with the
source's provisions. Audit by Claude agents, not a person (`eval/golden/audit-v4.jsonl`):
Sonnet approved 54 as they were and flagged 20; Opus fixed all 20 (5 questions, 11
reference answers, 4 both) and rejected none. The question fixes mostly undo wording copied
from the provision where the source used everyday words (e.g. "venderli" had become
"placing them on the market"), the bias the audit was there to catch. Translated items are
`dev` only; `test` is unchanged, and so are the 40 items of the CI baseline, which was
rescored on v4 with the same numbers (recall@5 0.867, MRR 0.693). Stored runs were rescored
on v4 (no model calls, originals in `eval/results/golden-v3/`): no number moved; the new
items are listed as not retrieved.

Found on the way, not changed: Opus notes that the reference answer of `mh-0116` (v3,
English) lists Annex VIII section A points that disagree with Article 49(4)(a). The
translation stays faithful to its source; the source item is left for a later audit.

Checked against the raw official texts (2026-12-20): the two language versions of Article
49(4)(a) differ, in the Official Journal of 2024 (`corpus/raw/aia-oj.*.xhtml`) as in the
consolidated text (`aia-consolidated.*.xhtml`). English: "Section A, points 1 to 10, of
Annex VIII, with the exception of points 6, 8 and 9" (points 1-5, 7, 10). Italian:
"all'allegato VIII, sezione A, punti da 1 a 5 e punti 8 e 9", the same list as point (b).
The Digital Omnibus touches Article 49(2), not paragraph 4. So `mh-0116` is right for the
English text, and its translation `tr-mh-0116` is wrong for the Italian one: its reference
answer repeats the English list, which the Italian provision does not say. Whether a
corrigendum of the Italian version exists was not checked (none is in the corpus). The
fix belongs in a golden v5: the Italian reference answer should follow the Italian text.
Retrieval scores are not affected (the provisions are the same).

## Italian diagnosis on translated pairs (`dev`, golden v4, 2026-12-20)

Question: is Italian retrieval weaker than English, or are the Italian questions harder?
On `test` (v3, bf16 reranker) factual recall@5 is 0.945 in English and 0.827 in Italian,
but the two languages hold different questions. Here each of the 74 `dev` pairs is one
question in both languages with the same expected provisions (golden v4). The set is
synthetic; the translations are by `gemma4:26b`, audited by Claude agents, not a person,
and translated questions are not written from scratch. Run:
`eval/results/dev-e5-base-hybrid_rerank-c50-stages.json` (`e5-base`, bf16 reranker, 50
candidates, no expansion, at `bbf7b61`); report: `eval/results/lang-pairs/` (same name).
Stage columns: share of expected provisions among the 50 candidates of that stage.

| Pairs (n) | stage | English | Italian | Italian − English (95 % interval) |
|---|---|---|---|---|
| all (74) | dense@50 | 0.872 | 0.874 | +0.002 (−0.047, +0.061) |
| | lexical@50 | 0.721 | 0.750 | +0.029 (−0.065, +0.122) |
| | fused@50 | 0.860 | 0.887 | +0.027 (−0.038, +0.099) |
| | recall@5 | 0.714 | 0.694 | −0.020 (−0.074, +0.027) |
| | MRR | 0.644 | 0.594 | −0.050 (−0.112, +0.013) |
| English source → Italian (53) | recall@5 | 0.676 | 0.638 | −0.038 (−0.104, +0.028) |
| | MRR | 0.628 | 0.583 | −0.045 (−0.117, +0.028) |
| Italian source → English (21) | recall@5 | 0.809 | 0.833 | +0.024 (0.000, +0.071) |
| | MRR | 0.684 | 0.621 | −0.063 (−0.188, +0.063) |
| factual (44) | recall@5 | 0.837 | 0.818 | −0.019 (−0.076, +0.026) |
| multi-hop (30) | dense@50 | 0.817 | 0.739 | −0.078 (−0.144, −0.017) |
| | recall@5 | 0.533 | 0.511 | −0.022 (−0.122, +0.078) |

- **With the question held fixed, Italian is not measurably weaker.** Recall@5 differs by
  −0.020 and the interval includes 0; Italian finds fewer expected provisions in its top
  5 in 7 pairs and more in 5 (all expected in the top 5: English alone 4, Italian alone 2,
  McNemar p = 0.69). "Not measurably weaker" is not "as good": the interval leaves room
  for an Italian loss of up to about 0.07. The factual gap on `test` (−0.118, 55 English
  and 49 Italian items, different questions, so not paired and itself uncertain) is
  larger than this `dev` factual interval (−0.076, +0.026) allows, which points to the
  Italian `test` questions (other provisions, other wording) more than to the language;
  confirming it would mean reading `test` items, which this phase does not do.
- **The candidates are about as good in Italian, but not everywhere.** Over all pairs,
  dense, lexical and fused find as much in Italian as in English. Provision by provision
  the stages differ both ways: lexical finds 11 expected provisions in English only and 14
  in Italian only, dense 7 and 4, fused 7 and 9. On the 30 multi-hop pairs Italian dense
  finds less: dense@50 0.739 against 0.817, −0.078 (−0.144, −0.017), the one interval in
  the report that excludes 0 (one of many computed, so it may be chance). The stored `dev`
  runs had suggested a weaker Italian dense search (0.48 against 0.60) on different
  questions; here it shows only on multi-hop pairs.
- **Where Italian loses, the reranker counts more than the candidates.** In the 7 pairs
  Italian loses, 8 expected provisions are in the English top 5 and not in the Italian
  one: 5 were among the Italian candidates and reranked below 5 (1 of them fused higher
  than in English), 3 never reached the candidates, all in multi-hop pairs (`mh-0019`,
  `mh-0111`, `mh-0120`). MRR is about 0.05 lower in Italian in both directions and both
  types: a consistent but small hint that `bge-reranker-v2-m3` ranks Italian slightly
  lower; every interval includes 0.
- **Translating costs a little.** The translated side of a pair, in either direction,
  finds less than the original: recall@5 −0.034 (−0.086, +0.013), MRR −0.015 (−0.078,
  +0.050). The originals were written while reading the provision in their language, so
  they share its words.

The rows by type and the translated-against-original comparison are in the same report
file. **Paused at the design's checkpoint, for the author.** The plan stops here until the
author decides; the author was away, so the text-search check (Task 9), the `bge-m3` runs
(Task 10) and any `test` run were not made at first. Both were open: the 11 lexical misses
met the text-search check's trigger, and the 3 provisions that never reached the
candidates, with the weaker Italian dense search on multi-hop pairs, were what an embedder
change could recover. The 5 lost at the reranker could move only with a reranker change.
Both were then run on the author's go-ahead (below): the text-search check found two
small causes, and `bge-m3` failed the gate.

**Text-search check (2026-12-20, author's go-ahead).** `navigator eval ts-check --run
../eval/results/dev-e5-base-hybrid_rerank-c50-stages.json` →
`eval/results/lang-pairs/ts-check-dev-e5-base-hybrid_rerank-c50-stages.json`: for the 11
expected provisions that English lexical search ranks among its 50 candidates and Italian
does not, the question through Postgres text search as the search runs it, and the
chunks' full lexical rank (no window).

- **Not near misses.** In Italian the chunks rank 51 to 366 in the full lexical ranking
  (English: 5 to 34); a wider window would not recover them.
- **Elisions and accents are fine; verb and noun stems are not.** Elisions split cleanly
  ("dell'IA" → stop word + `ia`) and accented words stem normally ("conformità" →
  `conform`). But the Italian stemmer keeps a verb and its noun apart where the English
  one joins them: "gestiamo/gestire" → `gest` against the law's "gestione" → `gestion`
  (`qa-0110`, `tr-mh-0138`), "funzionino" → `funzionin` against `funzion`
  (`tr-qa-0026`); in English "managing" and "management" both give `manag`. Checked by
  hand on the report's `missing` lists against the chunks' lexemes; the effect on the
  rank was not measured.
- **Question and modal words are kept as terms in Italian.** 10 of the 11 Italian queries
  hold lexemes such as `cos` (cosa), `qual`, `quand`, `dev` (deve, devono), `dobb`,
  `poss`, `far`, `esser`, `aver`; their English counterparts are stop words or rare in the
  law ("must" against the law's "shall"), while "deve/devono" fills the Italian text.
  Ranked without them (`full_rank_without_question_words`, a diagnostic: the search does
  not drop them), 2 of the 11 would enter the 50 candidates (`tr-mh-0034` 51 → 5,
  `tr-mh-0138` 77 → 46) and the other 9 stay outside (46 to 331). Neither of the 2 is
  among the 7 pairs where Italian loses recall@5.
- **The rest is vocabulary.** The Italian questions share few words with the official
  Italian text: everyday words where the law has its own ("si occupa di gestire e
  controllare gli enti" for the notifying authorities, "azienda" for provider). Three of
  the 11 are Italian originals (`qa-0110`, `qa-0112`, `qa-0161`) whose English side is a
  translation: the translator saw the English provision, so part of the English lexical
  advantage on these may be borrowed wording, the bias the v4 audit checked but cannot
  rule out.

The plan's decision point (Task 9 step 7: one cause explaining at least two items) is met
twice, only just and without any recall@5 loss behind either: the question words (2 items
would enter the candidates) and the verb/noun stems (2 items, effect not measured). The
options they would justify (off by default, judged by the `dev` gate) are written as an
addendum to the plan and wait for the author; nothing was built.

**`bge-m3` on `dev` (2026-12-20, author's go-ahead): the gate fails, no `test` run.**
Same settings as the baseline (hybrid, 50 candidates, bf16 reranker, no expansion), only
the embedder changed: `eval/results/dev-bge-m3-hybrid_rerank-c50-stages.json` (at
`cfef147`; the baseline is at `bbf7b61`, and the search code did not change between the
two) and its pair report in `eval/results/lang-pairs/`. The gate fixed before the run
(`eval lang-gate --rule dev`, `navigator/eval/langpairs.py`):

| Gate term | `bge-m3` against `e5-base` | Needed |
|---|---|---|
| Italian, net change over its 74 answerable `dev` items | −0.17 items | at least +2 |
| Italian items written in Italian (21) | 0 | at least 0 |
| English, gross loss | 0 items | at most 1 |

- **Recall@5** Italian 0.694 → 0.691, English 0.714 → 0.714; **MRR** Italian 0.594 →
  0.585, English 0.644 → 0.650 (both run files, `by_lang`).
- **What it was meant to fix, it partly fixes.** Italian dense@50 on the 30 multi-hop
  pairs rises 0.739 → 0.783, and two of the three provisions that never reached the
  Italian candidates now do: in `tr-mh-0019` `aia/art_44/par_3` goes to dense 5 and
  rerank 1 (recall@5 0.33 → 0.67); in `tr-mh-0120` `aia/art_84/par_2` reaches fused 12
  but the reranker leaves it at 11.
- **It loses elsewhere.** Italian dense@50 on the 44 factual pairs falls 0.966 → 0.939
  (English rises 0.909 → 0.958), and `tr-mh-0111` drops from 0.5 to 0 (its other
  expected provision falls out of the top 5). The pairs Italian loses are still 7, with
  the same split: 5 provisions reranked below 5, 3 never among the candidates.
- **Cost:** 1024-dimension vectors; index built in 359 s after a 72 s model load (e5-base:
  129 s + 35 s); question embedding p50 82 ms against 23 ms, total search p50 4.5 s
  against 4.2 s; the eval process held 3.7 GB resident (6.7 GB private) with `bge-m3` and
  the reranker loaded; 4.3 GB in the Hugging Face cache on this machine (no symlinks on
  Windows, so files are stored twice).

So the embedder is not what holds Italian back on these questions: a better multilingual
embedder moves single provisions both ways and the reranker decides the rest. By the plan
(Task 10 step 5) the diagnosis stops here; `e5-base` stays the embedder. The author
closed the Italian work on 2026-12-21: the text-search addendum and a reranker change are
not pursued. The `bge-m3`
embeddings and the model were removed from this machine on 2026-12-21; the run files keep
the results.

**Pin top 3 in Italian** (report only; `dev-it-e5-base-hybrid_rerank-c50-xpin3-stages.json`
against the Italian items of the baseline): multi-hop recall@5 unchanged at 0.511 (3 items
gained, 3 lost; `xref` +0.071 with 3 gained and 1 lost, `same_article` −0.067), factual
0.818 → 0.773 (2 lost, none gained), total p50 5.1 s. Unlike English on `test`, nothing
here argues for adding Italian to `search_expand_langs`.

## Answer context: 12 passages, at most 2 recitals (`dev`, golden v4, 2026-12-21)

From the gap analysis (`docs/gap-analysis-2026-12-21.md`; evidence in
`eval/results/gap-analysis/`): the answer model cites an expected provision when it is
shown one and almost never otherwise, recitals fill 37 % of the 8 passages shown, and
expected provisions sit at ranks 9-15. Design `docs/superpowers/specs/2026-12-21-answer-context-design.md`;
the gate is `navigator/eval/context_gate.py`, committed at `872c3f2` before any run. A
review then found that it compared rounded shares, so exactly 70 of 74 answered would
have failed, and that it did not check the runs were comparable; both were fixed
(`6aa3ebb`, `ad3e21e`) before the answer rule was applied, bringing the code to the
thresholds the design had written down. The six answer runs were made at `939cc58`.

**Retrieval rule: passes.** `eval retrieval --as-answered` on the 148 answerable `dev`
items: share of expected provisions among the passages the model is shown (`recall@shown`)
0.751 with 8 passages against 0.818 with 12 and at most 2 recitals, change +0.066,
interval over the 74 questions +0.036 to +0.100, 16 items gained, none lost
(`dev-e5-base-hybrid_rerank-c50-answered-k8.json`,
`dev-e5-base-hybrid_rerank-c50-answered-k12-rcap2.json`). Factual 0.867 → 0.919,
multi-hop 0.581 → 0.669. The gap analysis had simulated the same numbers on stored lists.

**Answer rule: passes.** Three runs a side on the 86 original `dev` items
(`eval/results/answers/dev-gemma4-26b-c50-xpin3-orig-run{1,2,3}.json` and
`...-xpin3-k12-rcap2-orig-run{1,2,3}.json`), per-item mean over the runs:

| Term | 8 passages | 12, ≤ 2 recitals | Rule |
|---|---|---|---|
| Citation recall, all 74 answerable (a refusal counts 0) | 0.732 | 0.787 | up, interval above 0: +0.055 (+0.012, +0.107) |
| Unanswerable refused | 10 of 12 | 9 of 12 | at least 9 of 12 |
| Answerable answered | 71.0 of 74 | 71.3 of 74 | at least 70 of 74 |
| Citation precision | 0.670 | 0.692 | at least 0.60 |
| Expected provisions shown (`shown_recall`) | 0.768 | 0.822 | reported |
| Cited when shown | 0.960-0.973 | 0.963-0.976 | reported |
| First token, p50 | 10.8 s | 11.1 s | reported |

- Factual items 0.860 → 0.894, multi-hop 0.544 → 0.630.
- 8 questions gain in every run (`qa-0084`, `qa-0132`, `mh-0063`, `mh-0116`, `mh-0138`,
  `mh-0141`, `mh-0148`, and `mh-0142` in two runs of three), the ones the simulation named.
  3 lose on the mean (`mh-0019`, `mh-0067`, `mh-0076`), each by a provision shown and not
  cited in some runs: run-to-run variation more than a pattern.
- The price is `qa-0188`, unanswerable, now answered in all three runs. Its answers end
  "The provided passages do not specify a particular deadline … [NO_ANSWER]": the model
  says the detail is not there, but the marker inside a sentence is not read as a refusal
  (gap A1). The same two "exact detail" questions as always (`qa-0203`, `qa-0214`) are
  answered on both sides.

So on `dev` the candidate shows the model more of what it needs and the model cites it.
It is **not adopted yet**: the defaults stay at 8 passages and no cap. Before adoption, by
the design: `dev` needs questions about recitals (it has none; the 10 recital items are
all in `test`), since a cap can only lose there, and a `test` run needs the author's OK.
The synthetic golden set and one model's answers limit all of the above.

## Golden v5 and the recital rule: the candidate fails (`dev`, 2026-12-21)

Golden v5 (design `docs/superpowers/specs/2026-12-21-golden-v5-design.md`) adds recital
questions to `dev`, which had none, so that the answer-context candidate (12 passages, at
most 2 recitals) could be judged where a recital cap can only lose. `golden generate
--kinds recital --prefix rc` (gemma4 writes, qwen3 judges, prompts as v1) wrote 60
candidates on recitals no item used, in either language; the judge kept all 60. Audit by
Claude agents, not a person (`eval/golden/audit-v5.jsonl`): two Sonnet reviewers a batch,
Opus on the 59 doubtful. 46 were rejected, mostly because an article answers the question
(the v2 policy: then it is not a recital item). A final review found that one approved item
(`rc-0058`) restated `test` item `qa-0174` with its provisions; it was rejected and v5
rebuilt before any v5 run was read. **13 recital items in `dev` (7 Italian, 6 English).**
`tr-mh-0116` now has an Italian reference answer that follows the Italian Article 49(4)(a)
(Annex VIII section A, points 1-5, 8 and 9). `test` and the CI fast subset are unchanged;
stored runs were rescored with no number moved (runs as scored on v4 in
`eval/results/golden-v4/`).

**Rule, fixed in code before the runs** (`eval context-gate --rule recitals`, commit
`d3dea47`): on the recital items the mean `recall@shown` must not fall, and the retrieval
rule of the answer-context gate (rises, interval above 0, no item lost) must still pass on
all of `dev`. Two `eval retrieval --split dev --as-answered` runs at `8bcc08f`, rescored on
the corrected v5 (`dev-e5-base-hybrid_rerank-c50-answered-k8.json`,
`...-answered-k12-rcap2.json`; the v4 runs of the first verdict are in
`eval/results/golden-v4/`):

| | 8 passages | 12, ≤ 2 recitals | Rule |
|---|---|---|---|
| `recall@shown`, all 161 answerable `dev` items | 0.765 | 0.820 | +0.055 (+0.025, +0.088); 16 gained, **1 lost** |
| `recall@shown`, the 13 recital items | 0.923 | 0.846 | −0.077: `rc-0038` lost |

**The candidate fails.** `rc-0038` ("what are the risks of AI systems that rank people
socially?") expects recital 31, which the 8 passages show as the third recital; the cap of
2 drops it. The candidate still shows the article that prohibits social scoring (Art.
5(1)(c), an acceptable provision), so the answer would cite the rule but not the reasons.
The other 12 recital items keep their recital. The gap analysis had asked for at most one
loss on 15 recital questions; the rule written for this candidate allowed none, and it is
applied as written. The defaults stay at 8 passages and no cap; whether to try another
candidate (12 passages without a cap cannot lose an item, by construction) is the
author's call. The synthetic golden set and one embedder limit all of the above.

## 12 passages without a cap: the second candidate fails (`dev`, 2026-12-28)

Rules in the addendum of `docs/superpowers/specs/2026-12-21-answer-context-design.md`,
written before the runs. Golden v5; all six answer runs at `1c617f8`, on the 99 original
`dev` items (87 answerable, 12 unanswerable).

Retrieval passes (`eval context-gate --rule recitals`): `recall@shown` 0.765 → 0.797
(+0.032, interval +0.013 to +0.056), 10 items gained, none lost, recitals unchanged at
0.923. The answers do not (`--rule answers`, means over three runs a side,
`dev-gemma4-26b-c50-xpin3-orig-v5-run*.json` and `...-k12-orig-v5-run*.json`):

| | 8 passages | 12 passages | Rule |
|---|---|---|---|
| Citation recall over all answerable items | 0.768 | 0.788 | +0.020 (**−0.020**, +0.058): the interval must be above 0 |
| Unanswerable refused | 0.833 | 0.806 | ≥ 0.75 |
| Answerable answered | 0.973 | 0.973 | ≥ 0.946 |
| Citation precision | 0.706 | 0.729 | ≥ 0.60 |
| First token, p50 | 11.0 s | 11.9 s | reported |

**The candidate fails**: the gain is not distinguishable from noise, five questions cite
more and three cite less, and the first token comes 0.9 s later. More of the right
provisions in front of the model did not reliably become more of them cited. The defaults
stay at 8 passages, and the candidate was not run on `test`.

Two of the runs (candidate 2, base 3) were interrupted on 2026-12-21 and 22, the first by a
model timeout, and resumed on 2026-12-28 from their checkpoints at the same commit and
settings: 64 of the 99 answers of candidate 2 and 6 of base 3 are from the first session.
