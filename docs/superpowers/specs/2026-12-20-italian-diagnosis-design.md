# Phase C, Italian: why the Italian search is weaker, on translated pairs

Approach chosen by the author on 2026-12-20 (conversation). Roadmap: `docs/ROADMAP.md`,
phase C, "Italian diagnosis"; weak point 6.

## Why

Italian retrieval is the weakest number left after multi-hop, and the roadmap's answer to
"why is Italian worse?" is still "not analysed yet".

- **`test` (golden v3, the current default reranker: `phase-d/test-bge-reranker-v2-m3-bf16.json`):**
  factual recall@5 0.945 in English (55 items) against 0.827 in Italian (49), about six
  Italian items. Overall the two languages look close (0.795 English, 0.786 Italian) only
  because English now holds 31 multi-hop items (recall@5 0.522) against Italian's 10; on
  golden v2, before those items, it was 0.891 against 0.786.
- **It cannot be diagnosed on `dev` today.** `dev` holds 21 answerable Italian items (20
  factual, 1 multi-hop): one item moves recall by 0.05. On those, the gap after the rerank
  almost vanishes (factual recall@5 0.868 English, 0.825 Italian).
- **Language and difficulty are mixed.** Italian and English items are different questions
  about different provisions, so part of the gap may be the questions, not the language.
- **Stage hints from the stored `dev` runs (before golden v3):** dense `e5-base` recall@5
  0.60 English against 0.48 Italian; lexical 0.39 English against 0.67 Italian. The Italian
  text-search configuration is therefore an unlikely cause; the dense embedder and the
  reranker are the suspects.
- **The corpus is symmetric:** the same consolidated text in both languages, 1,159
  provisions each with identical ids (1,276 English chunks, 1,307 Italian). An item's
  expected provisions are valid in the other language unchanged.

## Goals

1. **A parallel `dev` set:** each of the 74 approved answerable `dev` items of golden v3 gets
   a translation into the other language (53 English → Italian, 21 Italian → English), with
   the same expected and acceptable provisions, type and pair kind. Golden v4.
2. **Where Italian loses, stage by stage, on the 74 pairs:** dense candidates, lexical
   candidates, fused candidates, the reranked top 5; for every Italian loss, whether the
   expected provision never reached the 50 candidates or the reranker pushed it below 5.
   The Italian − English difference with its paired 95 % interval, split by translation
   direction.
3. **A check of the Italian text-search configuration** on the items the lexical stage loses.
4. **`bge-m3` tried as the embedder** on `dev`, and adopted only by a rule written down
   before its single `test` run.
5. **Pin top 3 measured in Italian** on `dev` (report only): the translated multi-hop items
   are the first Italian multi-hop pool large enough to look at.

## Non-goals

- Unanswerable items: the diagnosis is about retrieval; the 12 `dev` unanswerables are not
  translated.
- Answer runs. The answer model's Italian (5 of the 6 wrong answers in the `test` review
  were Italian, `eval/results/notes.md`) is a separate question, listed as next.
- New or translated `test` items; any change to `test`.
- Other rerankers (phase D settled `bge-reranker-v2-m3`, bfloat16), fine-tuning.
- Fixes other than `bge-m3` and a text-search change (for example searching the English
  chunks too and mapping provision ids back). If the diagnosis points there, they come back
  to the author as a new decision.
- A person reviewing the translations: the audit is by Claude agents, as for v2 and v3, and
  says so.

## Anti-goals

- Saying "it is the language" without the paired evidence, or mixing translated items into
  a reported number without saying so.
- Diagnosing or tuning on `test` items. `test` is used once, for the `bge-m3` rule, and only
  if `dev` supports a run.
- Translations that help or hurt search on their own: copying wording from the provision
  that the source question does not contain, or dropping the official terms.
- Changing a rule after its run.

## Constraints

Zero cost, local models with thinking off, no Docker, official sources only, honest numbers
(every number from a committed file in `eval/results/`; the set is synthetic and every table
says so), tune on `dev` and report on `test`, LF line endings, docs kept current (STATUS,
ROADMAP, golden README, notes, MODELS and SETUP for `bge-m3`). `bge-m3` is free (MIT,
~2.3 GB download); its index build and query time on this CPU are not measured yet.

## Approaches considered

1. **Diagnose the 16 Italian `test` items not fully retrieved.** Fast and direct, but `test`
   becomes seen for Italian, and any fix would need new items to be confirmed. Rejected.
2. **Translate the `dev` items into the other language** (chosen). Each pair differs only in
   language, so language and difficulty separate; `test` stays untouched; translation in
   both directions shows whether translating itself costs recall. Limit: the new questions
   are translated, not written from scratch.
3. **Generate new Italian `dev` items** with the existing generator. More natural, but the
   questions still differ between languages, so the confound stays; 1-2 h of generation plus
   the audit. Not chosen.

## Design

### 1. Translations (golden v4)

- **Source:** the 74 approved answerable `dev` items of v3 (English: 24 factual, 15
  `same_article`, 14 `xref`; Italian: 20 factual, 1 multi-hop).
- **Translator:** `gemma4:26b`, thinking off, temperature 0. It gets the source question and
  reference answer, and the official text of the expected provisions in the target language
  from the corpus, so it uses the target version's own terms (the Italian text keeps
  "deployer", says "fornitore", "sistema di IA ad alto rischio"). It is told to translate
  faithfully and naturally, to use the official terms, and not to add words from the
  provision that the source question does not imply. The reference answer is translated
  the same way.
- **Candidates:** `eval/golden/candidates-v4.jsonl`, status `draft`, id `tr-<source id>`
  (`tr-qa-0017`, `tr-mh-0065`), `lang` the target, `origin` `translated` (new value), a new
  field `translation_of` with the source id (`null` on every other item); type, `pair`,
  expected and acceptable provisions copied from the source. Every model reply is kept, as
  for v3 (`candidates-v4.calls.jsonl`).
- **Split:** a `tr-` id takes its source's split, so all 74 are `dev`.
- **Audit by Claude agents:** one Sonnet agent per item checks that the translation means
  the same as the source, reads naturally, uses the official terms, adds no hint the source
  lacks, and that the reference answer is faithful. Verdict `approved`, `fix` (with the
  corrected text) or `rejected`; Opus decides every `fix` and every doubtful item. Expected
  provisions are not audited again (the source's were audited in v2 or v3). Decisions in
  `eval/golden/audit-v4.jsonl`, in the v2 format.
- **Build:** `golden apply-audit --audit audit-v4.jsonl --add candidates-v4.jsonl --archive
  v3`, then `golden validate`, `golden freeze --version 4`. Stored runs are rescored on v4
  (their numbers do not move; translated items appear only in new runs). The golden README
  says what v4 adds and that the items are translations.
- A rejected translation drops its pair from the paired tables; its source stays in the set.

### 2. Stage trace in `eval retrieval`

- A new option (off by default) records, for each item, the rank of each expected provision
  in the dense top 50, the lexical top 50, the fused top 50 and the final ranking after the
  rerank (`null` when absent). Matching follows the rule recall already uses. Only expected
  provisions are recorded, so run files stay small.
- One `hybrid_rerank` run with the trace computes every stage; separate dense and lexical
  runs are not needed.
- Runs: `dev`, both languages, golden v4, plain `e5-base` index, 50 candidates, no
  expansion: the baseline of every comparison below.

### 3. Paired report

- A new command reads one traced run and reports, over the 74 pairs, per stage: the share
  of pairs whose expected provisions all reach the 50 dense, lexical and fused candidates,
  then recall@5 and MRR after the rerank; English, Italian, the Italian − English
  difference with its paired bootstrap 95 % interval (`stats.paired_bootstrap_diff`), and
  McNemar on "all expected in the top 5".
- **Split by direction:** pairs whose source is English (53) and pairs whose source is
  Italian (21). If Italian loses in both, it is the language; if the translated side loses
  in both, it is the translation.
- **Loss table:** every pair where Italian misses and English finds, with the stage where
  Italian lost it and both questions, for `eval/results/notes.md`.
- Output under `eval/results/lang-pairs/`; the findings and the table go in `notes.md`.

### Checkpoint with the author

After 3, the findings go to the author before 4 and 5 start. If the losses sit in the
reranker rather than in the candidates, neither `bge-m3` nor a text-search change can
recover them, and the next step is the author's decision.

### 4. Text-search check

- For each Italian item the lexical stage misses while English finds it: run the question
  through the `italian` configuration (`plainto_tsquery`) and the expected chunk through
  `to_tsvector`, and list the query words that fail to match the chunk, with the reason:
  elided forms ("dell'IA", "l'autorità"), accents, stems ("fornitori" / "fornitore"), stop
  words.
- Reported in `notes.md`. A configuration change is tried only if one cause explains at least
  two lost items. It is built as an option, off by default, so the baseline and the change
  can run at the same commit; it passes the same `dev` gate as `bge-m3` (section 5), and is
  decided on `dev` before the `bge-m3` runs, which then measure `bge-m3` on top of it.

### 5. `bge-m3` as the embedder

- Download `BAAI/bge-m3`, build its index next to `e5-base` (`index build --embedder
  bge-m3`; the `e5-base` vectors stay), record build time, query time and memory in
  `docs/MODELS.md`, the download in `docs/SETUP.md`.
- **On `dev`:** the same traced run with the `bge-m3` index, compared with `e5-base` on all
  `dev` items, per language and on the pairs.
- **Go to `test` only if, on `dev`**, Italian recall@5 after the rerank gains at least two
  items and English loses at most one. Otherwise no `test` run, and the notes say so.
- **Adoption rule, written in `notes.md` and committed before the `test` run:** per language,
  `bge-m3` is adopted if the paired bootstrap 95 % interval of that language's recall@5
  change on `test` excludes 0, and the other language loses at most one item. Adopted for
  Italian only, the embedder becomes per language (a setting like `search_expand_langs`),
  and the API loads both models. Reported in any case, with query time and memory.
- **At most two `test` runs, at the same commit:** the baseline (`e5-base`, today's text
  search) and the final configuration, which is whatever passed the `dev` gate: the
  text-search change, `bge-m3`, or both together. The rule judges that configuration as a
  whole; the notes give each part's `dev` contribution. No other configuration runs on
  `test`.

### 6. Pin top 3 in Italian (report only)

- One more `dev` run on the `e5-base` index with `--expand-top 3 --expand-placement pin`,
  Italian. Italian multi-hop items in `dev` become 30 (29 translated, 1 original). Reported
  by pair kind next to English; `search_expand_langs` does not change in this phase.

## Calls made after the builder check (the author can overturn them)

- **The `dev` gate, read one way.** Italian counts all answerable Italian `dev` items (21
  originals and 53 translations): the sum of the per-item recall@5 changes must be at least
  +2.0, so a multi-hop item going from 0 to 0.5 counts 0.5. The 21 original Italian items
  must not lose overall (their sum ≥ 0), so translations cannot carry the gate alone.
  English counts gross losses: the drops of the English items whose recall@5 fell, summed,
  at most 1.0 (as phase C counted "items lost"). The `test` rule's "the other language
  loses at most one item" is read the same way.
- **The `test` baseline is run again**, at the same commit and with the same reranker
  (`bge-reranker-v2-m3-bf16`, the default) as the candidate, rather than reusing a stored
  run: the search code has changed since the phase D run, and a paired comparison needs both
  sides on equal terms.
- **Golden-set code** grows to hold translations: `origin` gets `translated`, items get
  `translation_of`; a `tr-` id takes its source's split (`split_for` today hashes the id);
  an audit decision can carry a corrected question (today it carries only a corrected
  reference answer); `golden apply-audit --add` accepts translated items (today only
  multi-hop candidates).
- **The CI retrieval gate** compares runs only on the same golden set, so freezing v4 would
  make it fail. Its baseline (`eval/baselines/retrieval_fast.json`) is rescored on v4 with
  `eval rescore`, no new search: its 40 `fast` items are `test` items, untouched by v4, so
  its numbers do not move and the Linux run it came from stays the reference. (Changed
  while planning: the first version of this call re-took the baseline from a CI run.)

## Left to the builder

Prompt wording for the translator and the audit; names of the commands, options, functions
and files; the layout of the stage trace in the run file and of the report; how the
translator gets the provision texts; the bootstrap seed (the existing `stats.SEED`).
