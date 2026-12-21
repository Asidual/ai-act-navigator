# Golden v5: recital questions in `dev` — design

Approved by the author on 2026-12-21 (conversation; the approach below was proposed and
accepted as written, the candidate count raised from 36 to 60 after the recon note).

## Why

The answer-context candidate (12 passages, at most 2 recitals) passed both `dev` rules
(`eval/results/notes.md`, answer context). Its design keeps it from becoming the default
until `dev` holds questions about recitals: `dev` has none (the one v1 recital item there
was rejected by the v2 audit), all 10 are in `test`, and a recital cap can only lose on
them. Golden v5 adds them, and fixes `tr-mh-0116`, whose Italian reference answer repeats
the English list of Article 49(4)(a) where the Italian text says otherwise.

Goals: about 20 approved recital questions in `dev`, half per language; a rule, fixed in
code before any run, that says whether the candidate holds on them.
Non-goals: changing `test` (it stays as frozen, and so does the CI fast subset); new
answer runs; adopting the candidate (that needs the author, then a `test` run).
Anti-goals: questions that overlap `test` (same recital in either language); a writer
prompt different from the one that wrote the `test` recital items.

## How

1. **Generation as for `test`.** `golden generate` restricted to recitals: `gemma4:26b`
   writes, `qwen3:30b-a3b-instruct-2507` judges (same prompts as v1), 60 attempts, half
   per language. Recitals already used by any item, as expected or acceptable provision, in
   either language, are never sampled. Every reply is kept in `candidates-v5.calls.jsonl`.
2. **Ids `rc-NNNN`, all `dev`.** `split_for` sends the prefix to `dev`, so `test` keeps its
   items. Candidates go to `eval/golden/candidates-v5.jsonl`, not into the set.
3. **Audit by Claude agents** as v2/v3 (not a person): per batch, one Sonnet agent checks the
   question and the reference answer against the recital, a second lists the provisions
   that answer the question; Opus decides where they disagree or doubt. Policy as v2: if an
   article operatively answers the question, the item is not a recital item and is
   rejected (not retyped: a candidate approved keeps type `recital` and recital provisions
   as expected). Why: v1 had 28 judge-approved recital items and v2 retyped 17 of them, so
   about a third survive; hence 60 attempts for about 20.
4. **`tr-mh-0116`:** an audit decision on an existing item (Italian reference answer from
   the Italian text: Annex VIII section A, points 1 to 5, 8 and 9). `apply-audit --add`
   accepts decisions for items already in the set as fixes.
5. **Freeze v5**, rescore the stored runs and the CI baseline (originals to
   `eval/results/golden-v4/`).
6. **Rule, fixed in code before the runs** (`eval context-gate --rule recitals`), on two
   `eval retrieval --split dev --as-answered` runs of v5 (8 passages; 12 with at most 2
   recitals). Passes when both hold:
   - on the recital items, the mean share of expected provisions among the passages shown
     (`recall@shown`) does not fall (change ≥ 0); the items that lose are listed;
   - the retrieval rule of the answer-context gate still passes on all of `dev` v5.

## Left to the builder

Option names, test names, the batch size of the audit agents, the seed.
