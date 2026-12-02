# Golden set

`qa.jsonl` holds the questions used to measure retrieval (milestone 1a) and answers (1b).
One JSON object per line; schema in `backend/navigator/golden/schema.py`.

## How items are made

1. **By hand (author):** at least 30 answerable questions (at least 10 multi-hop) and at least
   15 unanswerable ones, half Italian and half English, `origin = "hand"`.
   Unanswerable items are only written by hand: a model judge cannot prove that nothing in the
   corpus answers a question.
2. **Generated:** `navigator golden generate` samples provisions (articles 60 %, annexes 25 %,
   recitals 15 %, half per language). A writer model (`gemma4:26b`, local) writes a question; a
   judge model of another family (`qwen3:30b`, local) sees only the question and the source
   texts and must confirm it is answerable, natural and self-contained. Survivors are drafts.
3. **Review (author):** `navigator golden review` shows each draft with its source texts.
   `a` approve, `c` contested (borderline: kept, reported separately, not scored), `r` reject,
   `e` edit the question, `s` skip, `q` quit. Every decision is saved immediately.

## Rules

- `split` is derived from the id (30 % `dev`, 70 % `test`). Tuning uses `dev` only; reported
  numbers use `test`.
- `fast = true` marks the 40 `test` items run by the CI gate on every pull request.
- The set is frozen (`navigator golden freeze` writes `FROZEN.json` with its sha256) and
  committed before any tuning. The eval gate refuses to compare runs made on a different set.
- `navigator golden validate` must report no errors before freezing.
