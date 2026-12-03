# Milestone 1b — Cited Answers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Answer a question only from retrieved provisions, citing every claim, abstaining
when the texts do not answer; served by CLI, a streaming API and an "Ask" tab, and measured
on `dev`.

**Architecture:** New package `backend/navigator/answer/`: pure modules for citation labels,
prompt and citation parsing/checking, and a LangGraph graph (retrieve → gate → generate →
check → finalize) that reuses `Retriever`. `POST /v1/ask` streams the graph's events as SSE.
The frontend adds an Ask view with an SSE client. `navigator eval answers` runs the graph on
the golden set and records per-item results for offline threshold tuning.

**Tech Stack:** Python 3.13, LangGraph, LiteLLM → Ollama (`gemma4:26b`), FastAPI SSE,
React + TypeScript, Vitest, pytest.

**Spec:** `docs/superpowers/specs/2026-12-03-m1b-cited-answers-design.md` (implements the Q&A
path of `docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md` §6).

## Global Constraints

- Zero cost; local models only; `think=False` on every LLM call (CLAUDE.md).
- Abstention marker emitted by the model: `NO_ANSWER` (exact, alone). Abstention texts:
  EN `The provisions retrieved do not answer this question.`; IT
  `Le disposizioni recuperate non rispondono a questa domanda.`
- Legal notice on every answer: `Informational, not legal advice.`
- Passages per answer: 8; citations as `[n]`, `n` in 1..8.
- Golden set frozen; tune on `dev` only; every results table says the set is synthetic.
- Commit only with the author's OK. English repository content.

## Review Focus

- Ollama not running: `/v1/ask` must return a readable error naming `ollama serve`, not a
  500 → test in Task 3.
- The model cites `[9]` or `[0]`, or answers with no citation: check fails, one retry, then
  abstention with reason `citation_check` → tests in Task 1 and Task 2.
- The model writes `NO_ANSWER` followed by text, or wraps it in punctuation: still an
  abstention → `parse_answer` test in Task 1.
- A citation glued to punctuation or repeated (`[1][2]`, `[1, 2]`): parsed as both → test
  in Task 1; the UI renders each as a chip → Task 4 test.
- Stream interrupted mid-answer (user asks again): the UI drops the old stream → `createLatest`
  reused in Task 4.

---

### Task 1: Citation labels, prompt and answer parsing (pure)

**Files:**
- Create: `backend/navigator/answer/__init__.py`, `backend/navigator/answer/labels.py`,
  `backend/navigator/answer/prompt.py`, `backend/navigator/answer/parse.py`
- Test: `backend/tests/answer/test_labels.py`, `test_prompt.py`, `test_parse.py`

**Interfaces:**
- `citation_label(provision_id: str, lang: Lang) -> str`
- `build_prompt(question: str, lang: Lang, hits: list[Hit]) -> str`
- `parse_answer(raw: str) -> ParsedAnswer` with
  `ParsedAnswer(abstained: bool, text: str, cited: list[int])` (cited: unique, in order of
  first appearance).
- `check_citations(parsed: ParsedAnswer, n_passages: int) -> list[str]` — problems, empty if
  fine: `"no citation"`, `"unknown passage [9]"`.

- [ ] **Step 1: Failing tests.**
  - labels EN: `aia/art_27/par_1/pt_f` → `Art. 27(1)(f)`; `aia/art_3/pt_39` → `Art. 3(39)`;
    `aia/art_5` → `Art. 5`; `aia/anx_III/pt_5/pt_b` → `Annex III, point 5(b)`;
    `aia/anx_I/sec_A/pt_1` → `Annex I, Section A, point 1`; `aia/rct_96` → `Recital 96`;
    `aiomni/rct_19` → `Digital Omnibus on AI, Recital 19`.
  - labels IT: `aia/art_27/par_1/pt_f` → `Art. 27, par. 1, lett. f)`; `aia/art_3/pt_39` →
    `Art. 3, punto 39`; `aia/anx_III/pt_5/pt_b` → `Allegato III, punto 5, lett. b)`;
    `aia/rct_96` → `Considerando 96`.
  - prompt: contains `[1]` and `[8]` headings for 8 hits, the marker `NO_ANSWER`, the answer
    language name (`English`/`Italian`), and `(recital, not binding)` next to a recital hit.
  - parse: `"Deployers must [1][3]. Also [1, 2]."` → cited `[1, 3, 2]`;
    `"NO_ANSWER"`, `" NO_ANSWER."`, `"NO_ANSWER\nbecause…"` → abstained; normal text not abstained.
  - check: cited `[9]` with 8 passages → `["unknown passage [9]"]`; no citations → `["no citation"]`;
    abstained → `[]`.
- [ ] **Step 2: Run** `uv run pytest tests/answer -q` → FAIL. **Step 3: Implement.**
  **Step 4: Run** → PASS; ruff clean.

### Task 2: Answer graph and CLI

**Files:**
- Modify: `backend/pyproject.toml` (`langgraph`), `backend/uv.lock`
- Create: `backend/navigator/answer/graph.py`, `backend/navigator/answer/cli.py`
- Modify: `backend/navigator/cli.py` (register `ask`)
- Test: `backend/tests/answer/test_graph.py`

**Interfaces:**
- `Citation(n: int, chunk_id: str, provision_id: str, label: str, heading: str, text: str, binding: bool, relevance: float | None)`
- `AnswerResult(question, lang, answer: str, abstained: bool, reason: Literal["answered","low_relevance","model","citation_check"], citations: list[Citation], passages: list[Hit], retried: bool, timings_ms: dict[str, float], top_relevance: float | None)`
- `build_answer_graph(retriever: Retriever, complete: Callable[[str], Iterator[str]], threshold: float, k: int = 8, candidates: int = 50) -> CompiledGraph`
  — `complete(prompt)` yields text deltas; the generate node forwards each delta with
  LangGraph's `get_stream_writer()` as `{"token": delta}`.
- `answer(question: str, lang: Lang, graph) -> AnswerResult` and
  `stream_answer(question, lang, graph) -> Iterator[dict]` yielding
  `{"event": "passages", ...}`, `{"event": "token", "text": ...}`, `{"event": "final", "result": AnswerResult}`.
- `ollama_stream(model: str) -> Callable[[str], Iterator[str]]` (LiteLLM `stream=True`,
  `think=False`, `temperature=0.2`, `num_ctx=8192`).
- Retry rule: when the check fails the first time, regenerate once with the problems
  appended to the prompt; a second failure → abstain with reason `citation_check`.
  `timings_ms` keys: retrieval keys from `Retriever`, plus `generate` (and `generate_2`).

- [ ] **Step 1: Failing tests** with a stub retriever (fixed hits, relevance values) and a
  stub `complete`:
  - top relevance 0.01 with threshold 0.1 → abstained, reason `low_relevance`, `complete`
    never called.
  - stub answers `"Deployers must [2]."` → not abstained, one citation with `n == 2` and the
    hit's provision id and label.
  - stub answers `"NO_ANSWER"` → abstained, reason `model`.
  - stub answers `"X [9]."` then `"Y [1]."` → `retried is True`, answer `Y [1].`
  - stub answers `"X [9]."` twice → abstained, reason `citation_check`.
  - `stream_answer` yields `passages` first, then `token` events whose concatenation equals
    the answer, then one `final`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** (`uv add langgraph`).
  **Step 4: Run** → PASS.
- [ ] **Step 5: Smoke**: `uv run navigator ask "Who must carry out a fundamental rights impact assessment?" --lang en`
  (Ollama running) → a cited answer; and `"What is the capital of France?"` → abstention.

### Task 3: `POST /v1/ask` (SSE)

**Files:**
- Create: `backend/navigator/api/routes_ask.py`
- Modify: `backend/navigator/api/main.py`, `backend/navigator/api/routes_search.py` (share
  the cached retriever)
- Test: `backend/tests/test_api_ask.py`

**Interfaces:**
- Body `{"question": str (1..1000), "lang": "en"|"it", "candidates": int = 50}`.
- Response `text/event-stream`; events `passages` (`{"hits": [...]}`), `token`
  (`{"text": ...}`), `final` (`AnswerResult` JSON), `error` (`{"detail": ...}`).
- Model unreachable → an `error` event `Local model not reachable. Start Ollama (ollama serve) and pull gemma4:26b.`
- Threshold from settings `answer_threshold` (default set in Task 5; until then 0.05).

- [ ] **Step 1: Failing tests** with an overridden graph dependency: event order
  `passages`, `token`…, `final`; 422 on empty question; a `complete` that raises
  `litellm.APIConnectionError` → `error` event with the text above.
- [ ] **Step 2–4:** FAIL → implement → PASS; full backend suite green.
- [ ] **Step 5: Smoke** with `curl -N -X POST localhost:8000/v1/ask -d '{...}'`.

### Task 4: "Ask" tab in the UI

**Files:**
- Create: `frontend/src/ask.ts` (SSE client + pure helpers), `frontend/src/AskView.tsx`,
  `frontend/src/ask.test.ts`
- Modify: `frontend/src/App.tsx` (tabs `Ask` | `Search explorer`, Ask first),
  `frontend/src/styles.css`, `frontend/README.md`

**Interfaces:**
- `parseSSE(buffer: string): { events: {event: string; data: unknown}[]; rest: string }`
- `splitCitations(text: string): ({ text: string } | { cite: number })[]`
- `ask(body, onEvent, signal?): Promise<void>` — POST, reads the stream, calls `onEvent`.

- [ ] **Step 1: Failing tests:** `parseSSE` handles two events and a partial third (kept in
  `rest`), and `\r\n`; `splitCitations("A [1][3]. B [1, 2].")` → text/cite/cite/text/cite/cite/text.
- [ ] **Step 2–4:** FAIL → implement → PASS; `npm run build` clean.
- [ ] **Step 5: UI:** question box + EN/IT + Ask button; answer streams; `[n]` rendered as
  chips; clicking a chip (or a source) opens the provision text below with label, heading,
  relevance and `Not binding` for recitals; abstention shown as a notice with its reason in
  plain words; timings; legal notice. Check in headless Chromium: cited answer, abstention,
  Ollama stopped → error text.

### Task 5: Answer eval on `dev`, threshold, docs

**Files:**
- Create: `backend/navigator/eval/answers.py`; Modify: `backend/navigator/eval/cli.py`,
  `backend/navigator/eval/report.py`, `backend/navigator/config.py` (`answer_threshold`)
- Test: `backend/tests/eval/test_answers.py`
- Results: `eval/results/answers-dev-gemma4-26b.json`, `eval/results/notes.md`, report
- Docs: `docs/STATUS.md`, `docs/SETUP.md`, `CLAUDE.md` (commands), `README.md` (dashed boxes
  that now work become solid), `docs/MODELS.md` (answer speed)

**Interfaces:**
- `answer_metrics(items: list[AnswerItemResult], threshold: float) -> dict` with
  `abstain_on_unanswerable`, `answer_on_answerable`, `citation_valid_rate`,
  `citation_precision`, `citation_recall` (using `covers()` from `eval/metrics.py`),
  `latency_p50_ms`, `latency_p95_ms`. Abstention at threshold `t` = model/check abstained or
  `top_relevance < t`.
- `sweep(items, thresholds) -> list[dict]`.
- CLI `navigator eval answers --split dev [--limit N]` runs the graph with threshold 0 and
  writes the run file with per-item results and metadata (git sha, golden sha, model).

- [ ] **Step 1: Failing tests** on hand-made `AnswerItemResult`s: metrics at two thresholds;
  precision/recall with prefix coverage; sweep monotonic in abstention.
- [ ] **Step 2–4:** FAIL → implement → PASS.
- [ ] **Step 5: Run** `navigator eval answers --split dev` (~20-30 min, background); pick the
  threshold that maximises the mean of `abstain_on_unanswerable` and `answer_on_answerable`
  (ties: the lower threshold); record it and its reason in `notes.md`; set the default.
- [ ] **Step 6:** `navigator eval report`; docs; final review; commits with the author's OK.
