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
