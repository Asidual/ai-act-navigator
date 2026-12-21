# Golden set

`qa.jsonl` holds the questions used to measure retrieval (milestone 1a) and answers (1b).
One JSON object per line; schema in `backend/navigator/golden/schema.py`.

**The set is synthetic.** This project is a demo of the mechanism, so local models write and
judge every item and no person reviews them (design:
`docs/superpowers/specs/2026-12-02-synthetic-golden-set-design.md`). Every results table built
on it says so.

## How items are made

`navigator golden generate` (from `backend/`, Ollama running, index built) does two passes:

1. **Answerable items.** It samples provisions (articles 60 %, annexes 25 %, recitals 15 %,
   half per language); for some articles it adds a provision they refer to (multi-hop). A
   writer model (`gemma4:26b`) writes a question and a 2–4 sentence reference answer. A judge
   model of another family (`qwen3:30b-a3b-instruct-2507-q4_K_M`) sees only the question, the answer and the source
   texts, and must confirm the question is answerable, natural and self-contained and the
   answer is supported.
2. **Unanswerable items.** The writer starts from an article or annex and asks something on
   its topic that the AI Act does not settle (never about GDPR, NIS2 or Italian law, which
   enter the corpus later). The judge sees the question and the top 8 passages our hybrid
   search returns for it, and keeps the item only if none of them answers it. The reference
   answer is a fixed statement that the texts do not answer the question.

Items that pass the judge are stored as `approved`, with a note saying they were approved by
the judge and not reviewed by a person (`--draft` keeps them as drafts instead; `navigator
golden review` remains available for manual review). Provisions already used are skipped, so
the command can be re-run with another `--seed` to top the set up.

## Rules

- `split` is derived from the id (30 % `dev`, 70 % `test`). Tuning uses `dev` only; reported
  numbers use `test`.
- `navigator golden validate` must report no errors before freezing.
- `navigator golden freeze` marks `fast = true` on 40 approved answerable `test` items (chosen
  by id hash; the CI gate runs them on every pull request) and writes `FROZEN.json` with the
  sha256, the counts and `human_reviewed: false`.
- The set is frozen and committed before any tuning. The eval gate refuses to compare runs
  made on a different set.

## Version 2: audited by Claude agents

`qa.jsonl` is version 2 (`FROZEN.json`: `version`, `audit`, `audited_by`). Every item of
version 1 was audited by Claude agents, not by a person: one Sonnet agent checked the
question and the reference answer against the official texts, a second listed the
provisions that answer it; items where they disagreed or were unsure were decided by
Opus. `audit-v2.jsonl` holds one decision per item with every auditor's reason, and
`navigator golden apply-audit --audit ../eval/golden/audit-v2.jsonl` builds the set from
version 1 (kept unchanged in `v1/`).

- `expected_provisions`: what a correct answer needs; retrieval recall and citation
  recall count these.
- `acceptable_provisions` (new): other provisions that also answer the question; citing
  them counts as right for citation precision, not for recall.
- `status: rejected`: a flawed question (not self-contained, ambiguous, false premise);
  kept in the file, never scored.
- The `notes` of each item end with what the audit changed.

`test` was audited with the rest, after its answers had been reviewed, so it is no
longer unseen; the results notes say so. Runs scored on version 1 are rescored with
`navigator eval rescore` (no model is called; the originals move to
`eval/results/golden-v1/`).

## Version 3: English multi-hop items (phase C)

Version 2 had few multi-hop items, and every one was built from a provision and one it
refers to, the very link a cross-reference expansion of the search would follow. Version 3
adds English multi-hop items of two kinds (`pair` field):

- `xref`: a provision and one it refers to, in different paragraphs;
- `same_article`: two paragraphs of one article that do not refer to each other.

`navigator golden generate-multihop` (Ollama running) plans the pairs, `qwen3` writes a
question that needs both texts, and `gemma4` must confirm it does (`needs_both`, prompt
`backend/navigator/golden/prompts/multihop_judge.md`). Every reply is kept in
`candidates-v3.calls.jsonl`, so a stopped run resumes. Three rounds (seeds 11, 12, 13) gave
158 candidates (`candidates-v3.jsonl`), audited like version 2 by Claude agents, not a
person: two Sonnet agents per item, Opus on the 123 doubtful ones (`audit-v3.jsonl`).
54 were approved (28 `xref`, 26 `same_article`; 29 `dev`, 25 `test`) and 104 rejected,
mostly because one of the two texts answers the question alone or the question joins two
unrelated ones with "and". `navigator golden apply-audit --archive v2 --add
../eval/golden/candidates-v3.jsonl` appended them (version 2 kept in `v2/`); rejected
items stay in the file and are never scored.

A third kind, `same_section` (two articles of one section), was tried in the first two
rounds and dropped: 0 of 22 candidates passed the audit. Two articles picked at random
from one section rarely make one natural question; the writer joined two questions or one
text answered alone.

New `mh-` items split 50/50 between `dev` and `test` (id hash), so `test` holds enough of
them to report on; other items keep the 30/70 split.

## Version 4: translated `dev` pairs (Italian diagnosis, 2026-12-20)

Italian retrieval is weaker than English on `test`, but Italian and English items are
different questions, so language and difficulty were mixed, and `dev` held only 21
answerable Italian items. Version 4 translates every approved answerable `dev` item of
version 3 into the other language: 53 English → Italian, 21 Italian → English. A
translation keeps its source's type, `pair` kind and provisions (provision ids are the
same in both languages), so each pair differs only in language (design:
`docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md`).

- `navigator golden translate --split dev` (Ollama running): `gemma4:26b`, temperature 0,
  sees the source question and answer and the target-language text of the expected
  provisions, for the official terms only (prompt
  `backend/navigator/golden/prompts/translate.md`). Every reply is kept in
  `candidates-v4.calls.jsonl`. All 74 came back.
- Items: id `tr-<source id>`, `origin: translated`, `translation_of: <source id>`, the
  source's split (all `dev`).
- Audit by Claude agents, not a person (`audit-v4.jsonl`): one Sonnet agent per batch of
  ten checked meaning, naturalness, official terms, no hint added from the provision text,
  and the reference answer; it approved 54 and proposed fixes for 20. Opus decided the 20:
  all fixed (5 questions, 11 reference answers, 4 both), none rejected. Several question
  fixes undo wording copied from the provision where the source used everyday words.
  The audit checks the wording only: the provisions are the source's, audited in v2/v3.
- `navigator golden apply-audit --audit ../eval/golden/audit-v4.jsonl --add
  ../eval/golden/candidates-v4.jsonl --archive v3 --version v4` appended them (version 3
  kept in `v3/`).

Translated questions are not written from scratch: every table that uses them says so,
and the pairs serve to compare the two languages, not to report a language's level.

## Version 5: recital questions in `dev` (2026-12-21)

`dev` had no recital question (the one of v1 was rejected in v2), so a change that can only
lose on recitals (the answer-context recital cap) could not be judged there. Version 5 adds
them (design: `docs/superpowers/specs/2026-12-21-golden-v5-design.md`).

- `navigator golden generate --kinds recital --prefix rc --n 60 --unanswerable 0 --seed 21
  --out ../eval/golden/candidates-v5.jsonl` (Ollama running): the v1 writer and judge, same
  prompts, recitals only, half per language, never a provision any item expects or
  accepts, in either language. Ids `rc-NNNN` are always `dev`, so `test` keeps its items.
  Every reply is in `candidates-v5.calls.jsonl`. The judge kept 60 of 60.
- Audit by Claude agents, not a person (`audit-v5.jsonl`): per batch of ten, one Sonnet
  agent checked the question and the reference answer against the recital, a second
  searched the corpus for the provisions that answer it; Opus decided the 59 where they
  disagreed or doubted. Policy as v2: if an article or annex alone answers the question it
  is not a recital item and is rejected (not retyped); an approved item expects recitals
  only. 46 rejected; a final review then rejected `rc-0058`, which restated `test` item
  `qa-0174` with its provisions (`apply-audit` now refuses such an overlap). **13 recital
  items in `dev`: 7 Italian, 6 English.**
- The same audit fixes `tr-mh-0116`: its Italian reference answer now follows the Italian
  text of Article 49(4)(a), which differs from the English one (`eval/results/notes.md`,
  golden v4). A decision on an item already in the set is applied as a fix.
- `navigator golden apply-audit --audit ../eval/golden/audit-v5.jsonl --add
  ../eval/golden/candidates-v5.jsonl --archive v4 --version v5` (version 4 kept in `v4/`).
