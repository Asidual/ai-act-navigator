# Gap analysis: search and answers (2026-12-21)

A diagnosis of where the search and the answers of the AI Act Navigator fail, with evidence
from the `dev` split, and ranked proposals with a way to measure each. Nothing in the
product code was changed. The author decides what to build.

How to read the numbers:

- The golden set is synthetic (written and judged by local models, audited by Claude agents,
  not reviewed by a person). Every number below inherits that.
- Only `dev` items were read one by one. No `test` item, per-item `test` result or
  `eval/review/test-*` file was opened; nothing was run on `test`.
- `dev` holds 74 answerable questions, each in two languages (golden v4), and 12
  unanswerable ones. The 148 answerable "items" are 74 independent questions; where it
  matters the numbers are given on the 74 originals too.
- Sources. "stage run" is the committed
  `eval/results/dev-e5-base-hybrid_rerank-c50-stages.json` (golden sha `c50e435f`, the
  current set). "answer run" is the committed
  `eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json` (86 items,
  rescored on the current set). "review sheet" is `eval/review/dev-gemma4-26b-c50.claude.json`
  (48 answers, labels by Claude agents, not a person).
- "scratch" numbers come from files made for this analysis with throwaway scripts, not the
  project's CLI. They are committed in `eval/results/gap-analysis/`, data and the scripts that
  rebuild them (run them from `backend/` with `uv run python`), listed in part (e). `dump.jsonl` holds the full ranked
  lists of every stage for the 160 `dev` items; its reranked top 5 gives the same recall@5
  as the stage run for all 148 answerable items.
- Simulations reorder the stored ranked lists; they call no model. They were designed after
  looking at `dev`, so they are tuning results, not reported results.

## (a) Summary

Search, not the answer model, is what limits the answers: in the answer run the model cites
an expected provision 74 times out of the 76 it was shown one, and 0 times out of the 29 it
was not. Of the 218 expected provisions in the stage run, 137 reach the top 5; 47 are among
the 50 candidates but ranked lower; 34 never reach the candidates. Two cheap causes stand
out. First, recitals take 37 % of the passages shown although the answer prompt asks for
binding provisions: 85 of 148 questions get three or more recitals among their 8 passages,
and the three answers that cite only recitals are labelled wrong or incomplete on the
review sheet. Second, the answer model is shown 8 passages while many expected provisions
sit at ranks 9 to 12 and the 8 passages take at most about 2,500 of the 8,192 tokens of
context. Reordering
the stored lists (12 passages, at most 2 recitals) raises the share of expected provisions
shown from 0.751 to 0.818 (16 of 148 items gain, none loses; 6 of the 74 original
questions). One answer run with that composition (scratch, 86 items) gives citation
recall over all answerable items 0.784 against 0.721 to 0.748 in the three committed runs,
with an interval that excludes 0 against only one of them, and one more unanswerable
question answered. `dev` cannot say what this
does to questions about recitals, because it has none. Multi-hop questions stay the weak
spot (all expected provisions shown for 21 of 60); the second provision is usually ranked
low by the reranker or never retrieved, and no reordering fixes that. On the answer side
the open problems are the ones already known: questions asking for an "exact" detail are
answered with neighbouring content (2 of 12, the same two in every run), lists come out
incomplete, and nothing measures whether an answer is right. The evaluation hides part of
this: answer runs do not record the passages shown, recall counts a provision as found when
one point of its list is found, translated pairs are counted as independent questions, and
`dev` has 12 unanswerable questions of a single kind.

## (b) Gaps, ranked by expected impact for the effort

Effort: S (hours), M (a day or two), L (several days). "New" means found in this analysis;
"known, open" means recorded in `eval/results/notes.md`, `docs/ROADMAP.md` or
`docs/STATUS.md` and not closed.

| # | Id | Layer | Gap in one line | Touches on `dev` | Effort / risk | Status |
|---|---|---|---|---|---|---|
| 1 | G1 | retrieval, answer context | Recitals take 37 % of the passages shown | 85 of 148 questions see ≥ 3 recitals in 8; 6 gain shown recall with a cap | S / medium (recital questions unmeasured) | new |
| 2 | G2 | answer context | 8 passages shown; expected provisions sit at ranks 9–12 | 8 to 16 of 148 gain shown recall | S / low–medium (precision, latency) | new |
| 3 | E1 | evaluation | Answer runs do not record the passages shown; the headline is recall@5 while the model reads 8 | every answer metric | S / low | new |
| 4 | G3 | retrieval | Multi-hop: the second provision is ranked low or never retrieved | 39 of 60 multi-hop items miss ≥ 1 expected provision in the 8 shown | M / medium | known, open (new breakdown) |
| 5 | G4 | chunking, answers | A list split into points is shown in pieces; the answer is incomplete and recall still says "found" | 22 of 218 expected provisions; 4 answers on the review sheet | S–M / low | new |
| 6 | E2 | evaluation | `dev` cannot see recital questions (0), counts 74 questions as 148, has 12 unanswerables of one kind | every gate | M / low | partly new |
| 7 | A1 | answers | "Exact detail" unanswerables answered with neighbouring content; no way to say "the texts do not specify" | 2 of 12 in every run, 3–4 in some | S–M / medium | known, open |
| 8 | G5 | retrieval | Pin top 3 fills slots with passages nobody asked for | 50 pinned passages in 39 English items, 6 wanted | S / low | partly new |
| 9 | A2 | answers | Statements wider than the cited passage; the "not binding" note carries citations | 5 of 48 answers unsupported; 20 of 74 answers | S / medium (no validated metric) | known, open |
| 10 | G6 | retrieval | 34 expected provisions never reach the 50 candidates | 34 of 218 | M / medium (latency) | new breakdown |
| 11 | E3 | evaluation | `covers` credits a provision when one fragment of it is found | 13 of 137 credited provisions | S / low | new |
| 12 | E4 | evaluation | "Answered" is not "answered right"; refusing after a failed search counts as a failure | 2–4 of 74 per run; 8 answers cite no expected provision | M / medium | known, open |
| 13 | G7 | retrieval | Lexical search adds no candidates at 50 | 184 against 185 of 218 | — (no action proposed) | new |

Each gap in detail.

### G1. Recitals take over a third of the passages (new)

- **Evidence.** In `dump.jsonl` (scratch), recitals fill 272 of the 740 top-5 slots and 438
  of the 1,184 top-8 slots (37 %) over the 148 answerable items, and 35 % of the 50 fused
  candidates; they are 328 of the 1,276 English chunks (26 %, `corpus/processed/chunks.jsonl`).
  With product settings (pin top 3 in English), 85 of 148 questions are shown 3 or more
  recitals among 8 passages, 19 are shown 6 or more, and 3 are shown only recitals
  (`qa-0004`, `tr-qa-0004`, `qa-0161`). In 44 of the 47 cases where an expected provision is
  among the candidates but below rank 5 (stage run), at least one recital is in the top 5.
  25 top-5 slots go to a second part of a passage already there (`rct_141` twice for
  `mh-0145`, `rct_131` twice for `mh-0065`): 101 of the 117 split parts in the English
  corpus are recitals.
- **What it does to answers.** In the answer run 24 of 72 answers cite a recital and 46 of
  196 citations are recitals. Three answers cite only recitals (`qa-0004`, `qa-0161`,
  `mh-0158`); none of their expected provisions was shown. On the review sheet `qa-0004` is
  "incomplete" (it rests on Omnibus recital 5 and misses Article 2(13)), `qa-0161` is
  "wrong", and `qa-0051` is "incomplete" because it "relies on Recital 125".
- **Cause.** Probably: recitals restate rules in plain prose, close to how the questions
  are worded, and they are long, single chunks; the reranker scores topical closeness, not
  bindingness. Nothing in the search knows that the prompt wants binding provisions first.
  Fairly sure of the mechanism (the share is the same before and after the rerank, so it
  is not a reranker quirk); not sure how much is the synthetic questions' style.
- **Impact.** Simulated on the stored lists (`sim2.py`, `sim3.py`): at most 2 recitals
  among the 8 shown raises shown recall from 0.751 to 0.782 (+0.030, interval +0.007 to
  +0.061; 6 questions gain, none loses); on the 74 originals +0.020 (0.000 to +0.054; 2
  gain). Placing every binding provision before any recital gives recall@5 0.704 → 0.752
  (10 gain, none loses), but that variant cannot lose on `dev` by construction: no `dev`
  item expects a recital.
- **Measured once on answers** (scratch, `dev-answers-recital-cap2.json`: the product
  answer path with at most 2 recitals among the 8 passages, 86 items, one run). Unanswerable
  refused 10 of 12 (same two answered), answerable answered 73 of 74, citation precision
  0.681 (answer run: 0.682), citation recall over all 74 answerable items 0.748 (answer
  run: 0.748; change 0.000, interval −0.041 to +0.041: 2 items gain, `qa-0132` and
  `mh-0063`, as the simulation predicted, and 2 lose a provision that was shown and not
  cited this time, `qa-0102` and `mh-0067`). Recital citations fall from 46 to 29 and
  answers citing only recitals from 3 to 0. So on these 86 items the cap alone is **not
  shown to change citation recall**; the three committed runs of the same configuration
  differ from each other on 1 to 3 items, which is the size of the predicted gain.
- **Fix.** A cap on recitals among the passages shown (2 of 8, or 2 of 12 with G2), and one
  slot per provision (the best part of a split recital). Recitals stay available to
  explain; they stop displacing the provisions.
- **How to measure.** Gate fixed before the run: on the 74 original `dev` questions, shown
  recall (E1) rises with a paired interval that excludes 0 and no question loses; and a
  new set of at least 15 `dev` questions whose answer is only in a recital loses at most
  one item. The first half is measurable today, barely (2 to 6 questions gain). The second
  half is not: `dev` has no recital item (E2), `test` has 10. Answers: three runs per
  configuration, compare the mean; one run cannot show a 2-item change.
- **Effort / risk.** S. Risk medium: questions that are really about a recital ("why does
  the law…") may lose their passage; unmeasured.

### G2. The answer model reads 8 passages; expected provisions sit just below (new)

- **Evidence.** Stage run: of the 47 expected provisions among the candidates but below
  rank 5, 10 are at ranks 6–8 and 18 at ranks 9–15. The prompt for 8 passages is about
  1,770 tokens at the median and 2,480 at most (characters / 4, `sim3.py`), against
  `NUM_CTX = 8192` (`backend/navigator/answer/llm.py`).
- **Cause.** `k = 8` was chosen with the first answer graph and never varied (sure: no run
  in `eval/results/answers/` uses another value).
- **Impact.** Simulated (`sim3.py`): 10 passages raise shown recall 0.751 → 0.779 (8
  questions gain, none loses); 12 passages 0.786 (10 gain). Together with G1, 12 passages
  with at most 2 recitals: 0.818 (+0.066, interval +0.037 to +0.100; 16 gain, none loses);
  on the 74 originals 0.768 → 0.822 (+0.054, interval +0.014 to +0.101; 6 gain); on the 60
  multi-hop items 0.581 → 0.669. Prompt: about 2,360 tokens at the median, 3,400 at most.
- **Measured once on answers** (scratch, `dev-answers-k12-recital-cap2.json`, table in
  part (c)): citation recall over all 74 answerable items 0.784 against 0.721 to 0.748 in
  the three committed runs; the paired interval excludes 0 against one of them only.
  Unanswerable refused 9 of 12 (10 in the committed runs).
- **Fix.** Show 12 passages with the recital cap of G1. The UI can keep listing 8.
- **How to measure.** Same retrieval gate as G1 on the 74 originals (the simulation passes
  it). Answers, three runs each way: citation recall over all answerable items up, with
  the interval of the mean difference excluding 0; unanswerable refused not below 9 of 12;
  answerable answered not below 70 of 74; citation precision not below 0.60 (the lower end
  of the committed runs' intervals, `eval/results/notes.md`, phase D). `dev` is large
  enough for the retrieval gate and too small for the abstention part (12 items).
- **Effort / risk.** S. More passages can lower citation precision and invite answers to
  unanswerable questions; the prompt grows by about a third, so the first token comes later.

### E1. Answer runs do not record what the model was shown (new)

- **Evidence.** `AnswerItemResult` (`backend/navigator/eval/answers.py`) stores the cited
  provisions and not the passages shown. Separating "not retrieved" from "retrieved but
  not used" needed a second retrieval pass (`dump.jsonl`). Joined with the answer run
  (`a4.py`): expected provisions shown 76, of which cited 74; not shown 29, cited 0; the two
  answerable items the model refused had 0 of 2 and 1 of 2 expected provisions shown.
  The headline retrieval metric is recall@5, while the model reads 8 passages after pin
  top 3, a list `eval retrieval` only produces with extra flags.
- **What it hides.** That citation recall (0.768) is almost exactly "shown recall" (0.768
  on the same 74 questions, `sim3.py`), so answer-side tuning cannot move it; and that a refusal after a
  failed search is the right behaviour (E4).
- **Fix.** Store the shown chunk ids per item in answer runs; report "shown recall"
  (expected provisions among the passages given to the model, product settings) and "cited
  when shown" in `eval report`. The trace log already records the chunks shown.
- **How to measure.** Not a quality change: a test that the new fields are written and
  that shown recall recomputed from an answer run equals the retrieval run with the same
  settings.
- **Effort / risk.** S, low. Every gate in this document uses it.

### G3. Multi-hop: the second provision (known, open; new breakdown)

- **Evidence.** Stage run, multi-hop: recall@5 0.522 (60 items; `same_article` 0.467,
  `xref` 0.548). Of the 120 expected provisions 62 are in the top 5, 31 are among the
  candidates but lower (25 of them with another paragraph of the same article in the top
  5), 27 never reach the candidates. Of the 58 two- or three-provision items, 13 have all
  provisions in the top 5, 33 have one, 12 have none. With product settings all expected
  provisions are among the 8 shown for 21 of 60 items (`ids.py`). In the answer run 10 of
  the 28 multi-hop answers cite every expected provision, 13 some, 5 none (`a1.py`).
  Examples: `mh-0141` (Article 57(6) and (13) at ranks 14 and 13 while 57(14) and 57(4)
  are in the top 5), `mh-0035`, `mh-0138`, `mh-0144`.
- **Cause.** The question has two parts and the reranker scores each passage alone against
  the whole question, so the passage for the weaker half scores low; for `xref` pairs the
  second provision is often not topical at all (15 of the 58 expected provisions of `xref`
  items are in neither candidate list).
  Fairly sure.
- **Already tried.** Pin top 3 (adopted in English, +1 to +3 items), parent-article
  merging (not adopted), `bge-m3` (failed its gate). Pinning one sibling paragraph of the
  top hit gains 5 multi-hop items alone (`sim2.py`) and nothing on top of G1 + G2
  (`sim4.py`).
- **What G1 + G2 leave.** With 12 passages and at most 2 recitals, all expected provisions
  are shown for 28 of 60 multi-hop items. The other 32 need candidates the single search
  does not rank or find.
- **Fix.** Search per sub-question: one short call to the answer model splits a two-part
  question into at most two questions; each is searched and reranked; the lists are
  interleaved. Sketch in part (c).
- **How to measure.** Gate fixed before the run: on the 30 original multi-hop `dev`
  questions, shown recall rises with a paired interval excluding 0; factual shown recall
  loses at most one question; added latency reported. `dev` is borderline: 30 questions
  need about 6 gains without a loss. These questions were written by the pair recipe
  (`xref`, `same_article`), which a splitter does not replay, so the test is less circular
  than the one for pin top 3.
- **Effort / risk.** M. One more model call (about 2–3 s) and a second rerank (about 4.5 s)
  on split questions; the splitter can split questions that are not two-part.

### G4. Lists split into points: shown in pieces, answered in pieces (new)

- **Evidence.** 22 of the 218 expected provisions have no single chunk holding their text:
  10 are an intro chunk plus point chunks, 6 exist only as point chunks, 6 are split into
  `~n` parts (`e1.py` on `chunks.jsonl`). Of the 137 expected provisions the stage run
  credits in the top 5, 13 are credited by a fragment: 8 by one or more points of the
  list, 4 by the intro chunk alone, 1 by a part (`qa-0084`, `qa-0122`, `qa-0145`,
  `qa-0175`, `qa-0051`, `mh-0098`, `mh-0116` and their translations). On the review sheet
  the answers to `qa-0084`, `qa-0122` and `qa-0145` are "incomplete" because points of the
  list are missing (for `qa-0145`: points (d) and (e) of Annex XI, Section 1, point 2), and
  `qa-0175` is "wrong" and "leaves out most of the Art. 16 list".
- **Cause.** The chunker splits a paragraph over 350 tokens into its points
  (`corpus/chunk.py`); search returns the points that match best, never the list. The
  prompt also asks for "2 to 6 sentences": no answer in the answer run has more than 6
  sentences or uses a list layout (`a5.py`). Which of the two causes weighs more was not
  separated.
- **Impact.** 4 of the 15 answers labelled incomplete or wrong on the review sheet (48
  answers). Retrieval metrics do not move (they already say "found").
- **Fix.** When two or more points of one paragraph (or its intro chunk) are among the
  passages shown, replace them with the whole paragraph, within a token budget. The
  `parent` option does this at article level for short articles only. And let the prompt
  allow a list when the question asks for one.
- **How to measure.** A new deterministic metric, "list coverage": for expected provisions
  split into several chunks, the share of their chunks shown. `dev` has 22 such provisions
  in 10 independent questions (`e2.py`): enough to see the metric move, too few for an
  interval. Answer completeness needs the judge (E4) or a hand read of those answers.
- **Effort / risk.** S–M, low. Longer prompts.

### E2. What `dev` cannot see (partly new)

- **No recital question** (new). `dev`: 88 factual, 60 multi-hop, 12 unanswerable; all 10
  approved `recital` items are in `test` (`eval/golden/qa.jsonl`, counts by split and
  type). No `dev` item expects a recital. Any change that demotes recitals looks free on
  `dev` (G1).
- **Pairs counted as independent** (new). The stage run reports n = 148 and bootstraps over
  items (`backend/navigator/eval/stats.py`); the two sides of a translated pair are the
  same question. Example (`sim2.py`): at most 2 recitals in the reranked top 8 gives
  recall@8 +0.034 with interval +0.010 to +0.064 on 148 items, and +0.027 with interval
  0.000 to +0.061 on the 74 originals. Intervals on 148 are too narrow.
- **12 unanswerable questions of one kind** (known, open). All 12 ask for an "exact" or
  "specific" procedure, format, fee or deadline. A change from 10 to 12 refused is 2
  discordant items (McNemar p = 0.5). No off-topic, false-premise, other-law or injected
  question (roadmap phase B, not built).
- **Answer runs cover 86 items** (new). The 74 translated items were never answered; the
  answer runs hold one Italian multi-hop item.
- **Sizes.** On 74 paired questions a change needs about 6 gains and no loss to reach
  p < 0.05 (6–0: p = 0.031; 5–0: p = 0.063).
- **Fix.** Bootstrap over questions, not items, when a run holds both sides of a pair; add
  15–20 recital questions and 30 or more unanswerable questions of other kinds to `dev`
  (golden v5); answer the translated items too if Italian answers are to be reported.
- **Effort / risk.** S for the bootstrap, M for the items (written and audited by models
  again unless a person reviews them).

### A1. "Exact detail" questions answered with neighbouring content (known, open)

- **Evidence.** `qa-0203` and `qa-0214` are answered in all six committed `dev` answer runs
  and in both scratch runs; `qa-0188` in one, `qa-0193` and `qa-0205` under the `partial`
  source check (`a1.py`). On the review sheet all three answered ones are "should refuse":
  `qa-0214` "is faithful to its passages but answers a different question", `qa-0203`
  "blurs complaint with appeal". No answer in the answer run says that the passages do
  not specify something (`a5.py`). In the 12-passage scratch run the answer to `qa-0188`
  states the duty and then says the passages give no deadline, ending with `[NO_ANSWER]`
  inside the sentence: `parse_answer` reads the marker only on the first line, so this
  counts as an answer. The reranker's top score does not separate them: 0.03
  to 0.98 for the 12 unanswerable questions, 6 of them at 0.5 or more, while 5 answerable
  ones are below 0.5 (`sim.py`).
- **Cause.** The prompt offers two outcomes, answer or `NO_ANSWER`; a question whose topic
  is covered and whose detail is not fits neither. The source check that offered a third
  one (`partial`) marked answerable questions too, and `filter` refused multi-hop
  questions on `test` (notes, 2026-12-04). Fairly sure.
- **Fix.** Source check v2 as the roadmap describes it (judge the passages as a set, never
  refuse when several are partly relevant), or cheaper: let the answer itself open with a
  fixed marker line naming what the texts do not specify, shown as a notice and counted
  as "flagged".
- **How to measure.** `abstain_or_partial_on_unanswerable` up and `answer_on_answerable`
  not below 70 of 74, three runs. With 12 unanswerable items `dev` cannot show the gain
  (E2); the new unanswerable items come first.
- **Effort / risk.** S–M. Risk: answerable questions flagged as partial, as in 2026-12-03.

### G5. Pin top 3 fills slots (partly new)

- **Evidence.** English `dev`, 74 items (`e1.py` on `dump.jsonl`): pinning puts 50
  passages into the top 8 of 39 items; 6 of the 50 are expected or acceptable provisions.
  Recall@5 +0.014 (interval −0.027 to +0.054; 5 provisions gained, 2 lost: `qa-0060`,
  `mh-0116`). The committed English runs say the same on 53 items (0.676 → 0.685,
  `eval/results/README.md`). The notes already record that pinning "pushes the reranker's
  own order down".
- **Fix.** With 12 passages (G2) the pinned passages no longer push anything out of the
  set shown; otherwise append them after the 8 instead of inserting them.
- **How to measure.** Shown recall with and without pin under G2, on the 53 original
  English `dev` questions; one or two questions either way would not separate them.
- **Effort / risk.** S, low.

### A2. Statements wider than the passage; the "not binding" note (known, open)

- **Evidence.** Review sheet: 5 of 48 answers have a statement its passage does not back,
  usually a wider scope or another actor (`qa-0063`: Article 75(1e) presented as the
  general rule; `qa-0175`: an importer's duty given as the provider's; `qa-0203`). In the
  answer run 21 of 74 answers add that recitals are not binding and 20 of them attach
  passage numbers to that sentence (`a5.py`), which a reviewer marked as unsupported in
  `qa-0203`.
- **Cause.** The prompt asks for plain words for a non-lawyer and a citation "after every
  sentence that states something from a passage"; it does not ask who the rule applies to.
  Probable, not tested.
- **Fix.** Two prompt lines: name the actor and the condition the passage names; write the
  "not binding" note without a citation. With G1 the note appears less often.
- **How to measure.** The sentence check of `eval judge` reached kappa 0.63 on `dev` twice
  and the answer verdict did not (notes, 2026-12-08), so by the project's rule the judge
  is not validated: there is no accepted metric. `dev` has 5 negative examples.
- **Effort / risk.** S for the prompt; the measurement is the blocker (E4).

### G6. 34 expected provisions never reach the candidates (new breakdown)

- **Evidence.** Stage run: 27 are in neither list of 50 and 7 are in one list and cut by
  the fusion (6 at dense ranks 29–45 with no lexical match: `qa-0051`, `qa-0063`,
  `mh-0014`, `mh-0055`, `mh-0158`, `tr-mh-0034`). 27 of the 34 are multi-hop. In lists of
  300 (`dump.jsonl`): 9 are at dense ranks 51–100, 10 at 101–300, 9 not in the dense 300.
  Among them `aia/anx_I/sec_A` and `sec_B` (lists of directives, reached only through a
  cross-reference) and `aia/art_3/pt_49/pt_c` (a sub-point of a definition).
- **Fix.** Rerank 100 candidates (reaches at most 16 of the 34, doubles the rerank time),
  or the sub-question search of G3, which is aimed at the same items.
- **How to measure.** `eval retrieval --split dev --stages` with 100 candidates against
  the stage run, shown recall on the 74 originals.
- **Effort / risk.** M; latency. Not worth doing before G3.

### E3. `covers` credits a fragment (new)

- **Evidence.** `metrics.covers` counts an expected paragraph as found when any chunk below
  it is found, and an intro chunk as covering its own provision: 13 of the 137 provisions
  credited in the top 5 of the stage run are credited by a fragment (G4). Citation recall
  and precision in `eval/answers.py` call `covers` without the whole-text flag, so citing
  an intro chunk or one part counts in full.
- **What it hides.** Incomplete lists (G4). It can also call a right system wrong the
  other way: an answer that cites the article where the golden set expects a recital of
  the same content gets no credit unless the audit listed it as acceptable.
- **Fix.** Report a strict recall beside the current one (a split provision counts when
  all, or a set share, of its chunks are shown).
- **Effort / risk.** S, low.

### E4. "Answered" is not "answered right" (known, open)

- **Evidence.** `answer_on_answerable` counts any answer. In the answer run 8 answers cite
  no expected provision (`qa-0004`, `qa-0132`, `qa-0161`, `mh-0035`, `mh-0069`, `mh-0138`,
  `mh-0141`, `mh-0158`) and count as successes; the two refusals (`mh-0055`, 0 of 2
  expected provisions shown; `mh-0065`, 1 of 2) count as failures although refusing was
  right for the first. 80 of 196 citations point to provisions that are neither expected
  nor acceptable. The judge is not validated (kappa 0.47 and 0.63 on `dev`, bar 0.6 on
  both).
- **Fix.** As the notes say: more negative examples or a thinking judge. Cheap and
  deterministic meanwhile: report "answered with every expected provision cited", "with
  some", "with none", and "refused with the provisions shown / not shown" (needs E1).
- **Effort / risk.** S for the counts, M for the judge.

### G7. Lexical search adds no candidates at 50 (new, no action proposed)

- **Evidence.** Stage run: expected provisions among the 50 candidates: dense 185 of 218,
  lexical 151, fused 184. Fusion brings in 5 that dense missed and cuts 6 that dense had.
  The fused order is still better than the dense order before the rerank (recall@5 0.560
  against 0.544 without rerank, `sim.py`), and the reranker reorders everything anyway.
- **Why no action.** Removing lexical search would not raise recall, and the interview
  demo shows the hybrid. Listed so that nobody tunes the lexical side expecting a gain
  after the rerank.

### Known and open, collected from the notes, roadmap and status

Not found here; listed so the picture is complete. The ones with new evidence are above
(G3, A1, A2, E2, E4).

| Item | Where recorded |
|---|---|
| Source check v2 (the `filter` mode refused multi-hop questions on `test`) | roadmap phase C; notes 2026-12-04 |
| Citation of the paragraph, not the point, when the claim rests on the lead-in | roadmap phase C |
| No correctness or faithfulness metric; answer judge not validated | roadmap weak point 2; notes 2026-12-08 |
| Golden set circular (writer, answerer and grader share a model family; unanswerables chosen against this retriever; `xref` items follow the parsed cross-references) and not reviewed by a person | roadmap weak point 1 |
| `test` already used for decisions (source check, golden v2, pin top 3, bf16) | roadmap weak point 5 |
| `same_article` pairs do not move with pin top 3; parent merging not adopted | notes 2026-12-10 |
| One answer run per configuration at temperature 0.2; two fp32 runs differ by 2 answered items | roadmap phase A; notes 2026-12-17 |
| Answers with and without pin top 3 never compared on the same items | notes 2026-12-10 |
| New item kinds (hand-written multi-hop, off-topic, false-premise, other-law, injected) and the red-team set | roadmap phases B and F |
| `tr-mh-0116`: Italian reference answer against the Italian text of Article 49(4)(a) | status, to review |
| The relevance gate cannot separate the unanswerable questions | notes 2026-12-03 (confirmed here: top scores 0.03–0.98) |

### Hypotheses (no evidence yet, not ranked)

- Sub-question search (G3) would find the second provision. Not built, and it cannot be
  simulated from stored lists.
- The "2 to 6 sentences" rule, more than the missing points, makes list answers
  incomplete (G4).
- Real users ask in plainer words than the synthetic questions, which would favour
  recitals even more than measured (G1).
- Omnibus recitals describe what an amendment changes ("should be amended"); an answer
  built on them may describe the change rather than the rule in force. They take 33 of
  the 740 top-5 slots; no wrong answer was traced to this.
- Prompt-injected or off-topic questions: untested (no such item).

## (c) The top three, as build sketches

G1 and G2 are one change to the same few lines, so they are sketched together; E1 is the
measurement they need; G3 is the next real gain for multi-hop.

### 1. Passage composition: 12 passages, at most 2 recitals, one slot per provision (G1 + G2)

- **Build.** After the rerank and the expansion, in `Retriever.search` or in the `retrieve`
  node of the answer graph: walk the ranked list; skip a chunk whose provision is already
  taken; skip a recital once two are taken; stop at `k`. Two settings, off by default
  until the gate passes (`answer_passages = 12`, `search_max_recitals = 2`).
  `eval retrieval` gets the same two flags so the retrieval gate runs without the model.
- **Simulated on `dev`** (`sim3.py`, stored lists): shown recall 0.751 → 0.818 on 148
  items (16 gain, 0 lose), 0.768 → 0.822 on the 74 originals (6 gain, 0 lose; interval
  +0.014 to +0.101).
- **Measured once on answers** (scratch, `dev-answers-k12-recital-cap2.json`, 86 items, one
  run, against the three committed runs of the product configuration):

  | run (86 `dev` items) | unanswerable refused | answerable answered | citation precision | citation recall, answered items | citation recall, all 74 answerable (a refusal counts 0) | multi-hop, all 30 | answers citing no expected provision | recital citations | p50 |
  |---|---|---|---|---|---|---|---|---|---|
  | committed, bf16 | 10 of 12 | 72 of 74 | 0.682 | 0.768 | 0.748 | 0.534 | 8 | 46 of 196 | 12.2 s |
  | committed, fp32 run 1 | 10 of 12 | 72 of 74 | 0.678 | 0.762 | 0.741 | 0.517 | 8 | 51 of 202 | 20.3 s |
  | committed, fp32 run 2 | 10 of 12 | 70 of 74 | 0.669 | 0.762 | 0.721 | 0.500 | 8 | 50 of 195 | 19.0 s |
  | scratch: 8 passages, ≤ 2 recitals | 10 of 12 | 73 of 74 | 0.681 | 0.758 | 0.748 | 0.534 | 9 | 29 of 196 | 12.0 s |
  | scratch: 12 passages, ≤ 2 recitals | 9 of 12 | 71 of 74 | 0.694 | 0.817 | 0.784 | 0.609 | 5 | 16 of 222 | 12.7 s |

  The committed rows are recomputed from the three run files by `cmp.py`; their first four
  columns equal `eval/results/README.md`. Paired change of the 12-passage run in citation
  recall over all 74 answerable items: +0.036 against the bf16 run (interval −0.018 to
  +0.090; 7 items gain, 3 lose), +0.043 against fp32 run 1 (−0.009 to +0.097; 7 gain, 2
  lose), +0.063 against fp32 run 2 (+0.018 to +0.115; 8 gain, 1 loses). The model cited
  79 of the 82 expected provisions it was shown (`a7.py`).

  Read against the check written down before the run (higher than each committed run:
  yes; interval against the bf16 run excluding 0: **no**; refused at least 9 of 12: yes,
  at the limit; answered at least 69 of 74: yes; precision at least 0.60: yes): the
  direction is the one simulated, the size is not shown at 95 % against two of the three
  committed runs, and it is one run. One more unanswerable question is answered
  (`qa-0188`); its answer ends "The provided passages do not specify a particular deadline
  or timeframe … [NO_ANSWER]", which is a refusal of the detail scored as an answer (A1).
  The gained items are those the simulation named (`qa-0084`, `qa-0132`, `mh-0063`,
  `mh-0138`, `mh-0141`, `mh-0148`) plus `mh-0116`; the lost ones are two provisions shown
  and not cited this time (`mh-0019`, `mh-0067`) and one refusal (`qa-0066`, also refused
  in fp32 run 2).

- **Gate, fixed before the build's runs.** Retrieval, 74 original `dev` questions: shown
  recall up, paired interval excluding 0, no question lost. Answers, three runs each way:
  mean citation recall over all answerable items up with an interval excluding 0;
  unanswerable refused ≥ 9 of 12; answerable answered ≥ 70 of 74; citation precision
  ≥ 0.60; first-token p50 reported. Before any `test` run: the recital questions of E2
  exist on `dev` and lose at most one item.
- **What could go wrong.** Recital questions lose their passage (unmeasured today); more
  passages, more citations beside the point; later first token.

### 2. Record what the model was shown; report shown recall (E1, with the bootstrap of E2)

- **Build.** `AnswerItemResult.shown: list[str]` (chunk ids, from `result.passages`);
  `answer_metrics` adds `shown_recall`, `cited_when_shown`, and the split of answers into
  "all / some / none of the expected provisions cited" and of refusals into "provisions
  shown / not shown". `eval retrieval` reports recall at the number of passages the answer
  path shows, with the product's expansion, as the headline beside recall@5.
  `paired_bootstrap_diff` and `bootstrap_ci` take an optional group key and resample
  questions (`translation_of` or the item's own id) instead of items.
- **Check.** Unit tests on fixed inputs; one `dev` answer run whose `shown_recall` equals
  the retrieval run with the same settings; the intervals of the stage run on 74
  questions are wider than today's on 148 items.
- **Cost.** S. No model, no behaviour change; old run files stay readable (the new field
  is optional).

### 3. Search per sub-question for two-part questions (G3)

- **Build.** A `split` node before `retrieve`: one call to the answer model (thinking off,
  temperature 0, about 40 output tokens) that returns either the question unchanged or two
  self-contained questions. `retrieve` searches each (dense, lexical, fusion, rerank, the
  reranker batched over both), then interleaves the two reranked lists, dropping
  repeats, and applies the composition of sketch 1. A question that is not split costs
  only the call. Off by default.
- **Measure.** `eval retrieval --split dev --split-questions` on the stored splits (the
  splitter's outputs saved to a file so the run is repeatable), then one answer run.
  Gate: on the 30 original multi-hop `dev` questions shown recall up with a paired
  interval excluding 0; factual shown recall loses at most one of 44 questions; the share
  of factual questions the splitter splits is reported; added latency p50 and p95
  reported.
- **Is `dev` large enough?** Borderline: 30 questions. A clear result needs about 6 gains
  and no loss; anything smaller is reported as "not shown".
- **What could go wrong.** The splitter invents a second question; latency rises by one
  model call for every question and by one rerank for split ones (about +7 s on a split
  question at today's speeds).

## (d) What could not be established, and why

- **Whether capping recitals hurts questions about recitals.** `dev` has no such item and
  `test` items were not read.
- **Whether any of this makes answers more correct.** There is no validated correctness
  metric; citation recall against a synthetic golden set is the only proxy, and the
  review sheet covers an older run of 48 answers.
- **Whether the simulated gains hold on `test`.** Nothing was run on `test`, by the rule.
  The simulations were designed after looking at `dev`.
- **The effect of sub-question search.** Not built; stored lists cannot simulate a new
  query.
- **Why recitals rank high.** The share is the same before and after the rerank, which
  rules out a reranker quirk; whether it is the corpus (long prose chunks) or the style
  of the synthetic questions was not separated.
- **Which cause makes list answers incomplete** (points not shown, or the sentence limit
  of the prompt).
- **Run-to-run noise of the scratch answer runs.** One run each; the three committed runs
  of one configuration differ on 1 to 3 items, so differences of that size mean nothing.
- **Reranking the union of the two candidate lists** (G6, G7): not run; it would need
  about 10 more minutes of reranking and aims at 7 provisions.

## (e) Files created

- `docs/gap-analysis-2026-12-21.md` (this report).
- In `eval/results/gap-analysis/`, copied from the scratch folder where they were made
  (2026-12-21; absolute paths in the scripts replaced by paths relative to the script; the
  run logs and the script that edited this report left out):

| File | What |
|---|---|
| `dump.py`, `dump.jsonl` | Full ranked lists (dense 300, lexical 300, fused 50, reranked 50 with scores, pin top 3) for the 160 `dev` items; about 18 minutes |
| `simlib.py`, `sim.py`, `sim2.py`, `sim3.py`, `sim4.py`, `ids.py`, `e1.py` | Simulations on `dump.jsonl`: recital caps, more passages, sibling pinning, pin top 3, metric generosity |
| `g1.py`, `g2.py`, `g3.py`, `rows.json`, `c1.py`, `u1.py`, `peek.py` | Stage losses from the committed stage run; chunk shapes; `dev` composition |
| `a1.py` … `a7.py`, `e2.py`, `cmp.py`, `top8_product.json` | Answer runs and review sheet: outcomes, shown against cited, prompt patterns, comparison of runs |
| `ans_cap.py`, `dev-answers-recital-cap2.json` | Scratch answer run on the 86 `dev` items: 8 passages, at most 2 recitals; about 19 minutes |
| `ans_cap_k.py`, `dev-answers-k12-recital-cap2.json` | Scratch answer run on the 86 `dev` items: 12 passages, at most 2 recitals; about 20 minutes |
