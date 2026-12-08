# Phase C, English only: multi-hop items, cross-reference expansion, parent articles

Approved by the author on 2026-12-08 (conversation). Roadmap: `docs/ROADMAP.md`, phase C.

## Why

Multi-hop is the weakest retrieval number: recall@5 0.48 on `test` (16 items, golden v2).
The roadmap's fix is cross-reference expansion, but it cannot be measured honestly on
today's set:

- `dev` holds one multi-hop item (Italian) and no English one; `test` holds 6 in English.
  Nothing can be tuned on `dev`, and 6 items decide nothing.
- Every multi-hop item was built as "a provision plus one of its cross-references"
  (`golden/generate.py`). Expansion along cross-references replays the generator's recipe,
  so a gain on those items is close to guaranteed and says little (weak point 1).

The author chose to focus on English, the most important language. Italian stays in the
corpus, the UI and the reports as it is; no Italian work in this phase.

## Goals

1. About 60 new English multi-hop items, half `dev` and half `test`, of three pair kinds,
   so expansion can be tuned on `dev` and judged on items it was not built from.
2. Two retrieval options, off by default: cross-reference expansion and parent-article
   merging, tuned on `dev` English.
3. One `test` run in English, judged by an adoption rule written down before the run.

## Non-goals

- Italian diagnosis, `bge-m3`, Italian multi-hop items.
- Source check v2 and paragraph-level citation (later in phase C, in English).
- Answer runs with the new options (latency: +rerank time per question); they come after
  adoption, if any.
- A person reviewing items: the audit is by Claude agents, as for v2, and says so.

## Anti-goals

- A gain that exists only on cross-reference pairs reported as a multi-hop gain.
- Any tuning on `test`; any change to the rule after the `test` run.
- Recall that rises only because more text is shown, without saying how much more.

## Constraints

Zero cost, local models with thinking off, no Docker, official sources only, honest
numbers (every number from a committed file in `eval/results/`; the set is synthetic and
every table says so), LF line endings, docs kept current (STATUS, golden README, notes).

## Approaches considered

1. **New multi-hop items first, then expansion tuned on them** (chosen). Costs a day; gives
   a `dev` pool, a fresh `test` pool and a check on pairs that are not cross-references.
2. **Expansion fixed in advance, no tuning, one run on the 16 `test` items**: cheap, but the
   interval is very wide and the circularity stays, only disclosed.
3. **Tune on `test`**: breaks the project's rule. Rejected.

## Design

### 1. New items (golden v3)

- **Pairs**, English only, from article provisions (paragraph or point level, ≥ 80 chars,
  not already used by an item), about a third of each kind:
  - `xref`: a provision and one provision it refers to (as in v1);
  - `same_article`: two paragraphs of one article, neither referring to the other;
  - `same_section`: two articles of the same section (or of the same chapter when it has no
    sections), neither referring to the other. The chapter and section of each article are
    read from the consolidated XHTML (`div id="cpt_III.sct_2"` around `div id="art_9"`).
- **Writer qwen3, judge gemma4** (roles swapped from v1). The writer gets both texts and
  must write a question that needs both. The judge gets the v1 checks plus `needs_both`:
  neither text alone answers the question.
- **Candidates** go to `eval/golden/candidates-v3.jsonl` (status `draft`, ids `mh-0001`…),
  with the pair kind in a new item field `pair` (`xref`, `same_article`, `same_section`;
  `null` for every older item).
- **Audit** by Claude agents as for v2 (two Sonnet per item: question and answer; the
  provisions that answer it; Opus on disagreement or doubt), decisions in
  `eval/golden/audit-v3.jsonl` in the v2 format. An approved item must still need two
  provisions; one that a single provision answers is rejected, not retyped.
- **Split**: ids starting `mh-` are split 50/50 by id hash (older ids keep 30/70), so about
  30 `dev` and 30 `test`.
- **Build**: `golden apply-audit --audit audit-v3.jsonl --add candidates-v3.jsonl
  --archive v2` keeps v2 in `eval/golden/v2/` and appends the audited candidates; then
  `golden validate`, `golden freeze --version 3`. Stored runs are rescored on v3 (no model
  calls); the new items are then searched only in the new runs.
- Target ≥ 60 approved; with fewer, top up with another seed before freezing. About 90
  attempts, ~1 h of local model time.

### 2. Retrieval options (off by default)

- **Cross-reference expansion** (`expand`): after the rerank, the cross-references of the
  top `N` hits (same language) are resolved to chunks: the referenced provision's chunk, or
  the chunks below it, up to `M` added chunks in all. Two placements:
  - `rerank`: the added chunks are scored by the same cross-encoder and merged into the
    ranking;
  - `pin`: for each of the top `N` hits, its best-scored referenced chunk is placed right
    after it, when not already in the top `k`.
  The second hop is often not topical to the question, which is why `pin` exists: the
  reranker would drop it again.
- **Parent article** (`parent`): when two or more of the top `k` hits sit in one article
  whose whole text is at most 4,000 characters, they are replaced, at the best one's rank,
  by one hit for the article with its whole text; the freed places are filled from the
  following hits. Such a hit covers every paragraph of the article for recall, because the
  whole text is shown. Each run therefore also records the mean characters of the top 5
  passages, so the gain is read next to what the model would read.
- Runs record the options in `meta` and in the file name; `eval retrieval` gains
  `--lang en` and the options; every run also reports recall by pair kind (`by_pair`).

### 3. Tuning on `dev` (English), then one `test` run

- **Grid on `dev`, fixed now:** off; `expand` with `N` ∈ {3, 5}, `M` = 20, placement ∈
  {`rerank`, `pin`}; `parent` alone; `parent` with the best `expand`. Mode `hybrid_rerank`,
  50 candidates, plain `e5-base` index. Chosen: best multi-hop recall@5 among configurations whose factual
  recall@5 is at most one item below off; ties go to the cheaper one.
- **Adoption rule on `test` English, fixed before the run** (written to `notes.md` before
  the run is started): adopted as default only if (a) the paired bootstrap 95 % interval of
  the multi-hop recall@5 change (all English `test` multi-hop items) excludes 0, and (b)
  factual recall@5 loses at most one item. Reported in any case, by pair kind, with the
  added latency and passage length.
- If adopted: the option becomes the default of the search API and of the answer graph;
  docs and README follow.

## Calls made after the builder check (the author can overturn them)

- **What the rule counts.** The adoption rule stays as approved: the pooled interval over
  all English `test` multi-hop items. The change is also reported per pair kind. When the
  gain sits only in `xref` items (and the old ones), the notes and the README say so, and
  do not call it a multi-hop gain. `parent` covers `same_article` pairs by construction,
  and that is said next to its numbers.
- **Text shown.** Report-only: mean characters of the top 5 passages, and p50 latency, for
  every configuration. No cap in the rule.
- **Nothing beats off on `dev`:** no `test` run for the options, and the notes say so.
  Otherwise there are two `test` runs, off and the chosen configuration, and no other grid
  point runs on `test`.
- **Index:** plain `e5-base` (the default; `+ctx` was not adopted).
- **Old multi-hop items** (`pair` null) form their own bucket, `v1`, in `by_pair`. They were
  built from cross-references; they are not relabelled.
- **One chunk never answers a pair.** The two provisions of a pair lie in different
  paragraphs, so no single paragraph chunk holds both. For `same_article`, both are
  paragraphs.
- **v3 extends the v2 code in place:** `apply_audit` takes the version for its note; `mh-`
  ids get their own split rule. v2 stays reproducible from `eval/golden/v2/`.

## Left to the builder

Names of functions and modules; how the article texts reach the retriever (built once
from the corpus at start-up is fine); the writer and judge prompt wording; the exact
`pin` tie-breaks; the bootstrap seed (the existing `stats.SEED`).
