# Synthetic golden set, tracing deferred — design (short)

Date: 2026-12-02 · approved by the author in conversation · amends the main design
(`2026-12-02-ai-regulation-assistant-design.md`, sections 9, 10 and 12).

## Intent and why

The project is a demo: it must show the mechanism working end to end (retrieval, eval
harness, regression gate, later cited answers and abstention), not a rigorous benchmark.
The author does not want to write or review golden-set items by hand. Langfuse needs Docker,
which the author's machine does not have; it will be shown later on another PC.

## Goals

- The whole golden set (questions, expected provisions, reference answers, unanswerable
  questions) is written by local models, with no human in the loop.
- About 200 approved items, half Italian and half English, about 35 of them unanswerable.
- Numbers stay honest: every result built on this set says it is synthetic and not reviewed
  by a person.
- Langfuse and the full Docker stack leave the repository and the near-term plan.

## Non-goals

- Human review, hand-written items, judge validation against human labels (all deferred).
- Questions about GDPR, NIS2 or Italian Law 132/2025 (they enter the corpus in milestone 1c
  and would turn unanswerable items into answerable ones).

## Approaches

- **Extend the existing writer + blind-judge generator (chosen).** It already writes factual,
  multi-hop and recital questions; it gains reference answers, unanswerable items and
  automatic approval. Small change, keeps the blind-judge safeguard.
- Ask one model to write the whole set in a few big prompts: faster to write, but no
  independent check, duplicates and weaker grounding. Rejected.
- Keep human review but make it lighter: contradicts the author's request. Rejected.

## Design

- **Setup:** `ollama pull qwen3:30b-a3b-instruct-2507-q4_K_M` (blind judge, MoE, no thinking); listed in
  `docs/SETUP.md`. (The plain `qwen3:30b` tag always reasons and was dropped.)
- **Reference answers:** the writer returns a question and a 2–4 sentence answer drawn only
  from the source texts. The judge (another model family, never sees the writer's prompt)
  also checks that the answer is correct and supported by the texts.
- **Unanswerable items:** the writer starts from a provision and asks something a company
  would plausibly ask on that topic but that the AI Act text does not settle (no GDPR, NIS2,
  Italian law). The judge sees the question and the top passages our hybrid search returns
  for it, and keeps the item only if none of them answers it. Reference answer: a short
  statement, in the item's language, that the texts do not answer the question.
- **Approval:** items that pass the judge are stored as `approved` with
  `notes` saying they were auto-approved by the judge and not reviewed by a person. The
  review CLI stays as an optional tool.
- **Freeze:** `golden freeze` also marks the CI fast subset (40 approved answerable `test`
  items, chosen deterministically) and records in `FROZEN.json` that the set is synthetic
  and not human-reviewed.
- **Order of local runs:** golden generation (~1–2 h), then the context generation
  (~10 h); both use Ollama and are not run at the same time.
- **Tracing:** removed from the near-term plan. Milestone 1b ships without Langfuse and
  without a full `docker compose` stack; `docker-compose.yml` keeps only the database
  service. Langfuse is added later on a machine with Docker.
- **Docs:** CLAUDE.md, README, STATUS, SETUP, `eval/golden/README.md` and the main design
  are updated to match.

## Left to the builder

Prompt wording, the number of attempts needed to reach ~200 approved items, the search
mode and depth used to check unanswerable items, how already-used provisions are skipped
when generation is re-run.
