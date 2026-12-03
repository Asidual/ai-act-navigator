# Source Grading Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An LLM grades the retrieved passages against the question before the answer:
irrelevant passages are dropped, "none" abstains, "partial" is answered as explicitly partial.

**Architecture:** `backend/navigator/answer/grade.py` (prompt, parsing, fail-open verdict);
a `grade` node in the answer graph; `graded` SSE event; UI notes; eval metrics and a
`--no-grade` switch.

**Tech Stack:** Python, LangGraph, LiteLLM → Ollama (`gemma4:26b`, JSON), React + TS.

**Spec:** `docs/superpowers/specs/2026-12-03-source-grading-design.md`

## Global Constraints

- Thinking off on every LLM call; zero cost; local only.
- Grading fails open (never blocks an answer because the grader misbehaved).
- Adoption rule fixed in the spec before the `dev` run.
- Commit only with the author's OK.

## Review Focus

- Grader returns prose or fenced JSON (```json … ```) → still parsed; garbage → not graded.
- Grader lists `[0]`, `[9]` or duplicates → out-of-range dropped, duplicates removed.
- Grader says "full" with an empty list → treated as "none".
- Model cites a passage that was graded irrelevant → citation check fails (only the shown
  numbers are allowed).
- Ollama down during grading → same readable error as during generation.

---

### Task 1: Grader (pure) — `answer/grade.py`

**Interfaces:** `Grade(relevant: list[int], coverage: Literal["full","partial","none"], missing: str | None)`;
`build_grade_prompt(question, lang, hits) -> str`; `parse_grade(raw: str, n: int) -> Grade | None`;
`ollama_json(model) -> Callable[[str], str]` (`format="json"`, temperature 0).

- [ ] Tests: plain JSON; fenced JSON; prose around JSON; out-of-range and duplicate numbers;
  "full" with no passage → "none"; invalid → None; unknown coverage → None. Prompt contains
  the numbered passages and the three coverage words.

### Task 2: Graph, API, CLI

**Interfaces:** `build_answer_graph(..., grader: Callable[[str], str] | None = None)`;
`AnswerResult` gains `graded: bool`, `relevant: list[int] | None`, `coverage`, `missing`;
reason `no_relevant_source`; `check_citations(parsed, allowed: set[int])`;
`build_prompt(..., numbers: list[int] | None, missing: str | None)`; event
`{"event": "graded", ...}`; timing key `grade`. Setting `answer_grade: bool`.

- [ ] Tests: "none" abstains without calling the answer model; partial → prompt mentions
  the missing detail, result carries it; prompt shows only relevant passages with original
  numbers; citing a dropped passage fails the check; grader garbage → not graded, all
  passages; `graded` event before tokens; no grader → unchanged behaviour.

### Task 3: UI

- [ ] `graded` event: sources not used are dimmed with "Not used"; partial answers show
  "Partial answer: the provisions do not say …"; abstention reason text for
  `no_relevant_source`. Vitest for the new reason text; headless check.

### Task 4: Eval and decision

- [ ] `AnswerItemResult.coverage`; metrics `abstain_or_partial_on_unanswerable`,
  `partial_on_answerable`; `eval answers --no-grade`; run name suffix `-grade`.
- [ ] Run `dev` with grading; compare with the gate-off run at the same commit; apply the
  spec's rule; set the default; notes, STATUS, MODELS, report.
