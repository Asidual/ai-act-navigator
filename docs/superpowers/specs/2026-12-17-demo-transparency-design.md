# Interview demo: architecture view, request trace, scenarios and faults — design

Status: approaches chosen by the author on 2026-12-17 (two tabs; scenarios + labelled faults);
every other decision delegated to the builder ("decide autonomously, results tonight") and
marked *builder's call* below.

## 1. Intent and why

The project is shown in job interviews for an AI Engineer role. In about ten minutes of a
shared screen the interviewer must see, in this order:

1. **the architecture**: how the official texts are fetched, split into chunks, stored and
   retrieved, which models run where, how LangGraph drives the answer;
2. **one live question** with its **times**, its **efficiency** and its **problems**.

The interviewer will ask "and when does it go wrong?". The author wants to *make problems
happen* on demand, not hope one shows up. Natural failures come from curated real
questions; rare or infrastructure failures come from switches that are labelled as
provoked, on screen.

This takes the place of the guided assessment as the next step (author: the demo is about
showing the technology; the assessment is deferred, roadmap phase E keeps it).

## 2. Goals, non-goals, anti-goals

Goals
- G1. A new **Architecture** tab: the two-lane pipeline (built once / every question) with
  live numbers read from the running system, and a drill-down on one real provision from
  official text to stored row.
- G2. The **Ask** tab shows, under each answer, a **trace**: a waterfall of the stages with
  their milliseconds, the model of each LLM call with its tokens and speed, and a list of
  **diagnostics** (problems and notable events) for this question.
- G3. **Scenarios**: one click loads a real question chosen because it produces a known
  behaviour (clean answer, abstention, off-topic, multi-hop saved by expansion, Italian
  retrieval miss, slow rerank).
- G4. **Faults**: switches, enabled only in demo mode, that provoke a problem through the
  real code path (forced invalid citation → check → rewrite; rerank off; cold model; model
  down). Every answer produced with a fault says so in the answer view and in the trace.

Non-goals
- The guided assessment; recorded replays; the GitHub Pages showcase; Langfuse; storing
  traces across requests.
- Changing retrieval or answer quality: defaults stay as they are.

Anti-goals
- A provoked problem shown without its label.
- A number in the Architecture tab typed by hand when the system can report it.
- Faults reachable when demo mode is off (the default).

## 3. Constraints

From `CLAUDE.md`: zero cost, local models, no Docker, English repository content, honest
numbers, Conventional Commits. The demo machine is the reference machine.

## 4. Approaches (chosen in conversation)

Where the two moments live:
- **A. Two tabs (chosen):** a new Architecture tab; the Ask tab gains the trace. Reuses Ask.
- B. One view where the architecture diagram lights up as the question passes through.
  More striking, more work; not chosen.

How problems are made to happen:
- **1. Curated real questions (chosen)**: honest and live, but rare events (the citation
  rewrite: 1 of 86 `dev` answers, 1 of 148 `test`) cannot be forced.
- **2. Labelled faults (chosen)**: guaranteed, exercise the real defences; artificial, so
  always labelled.
- 3. Recorded replays: guaranteed, reusable for Pages; not live. Later.

## 5. Design

### 5.1 Backend

**`GET /v1/system`** (*builder's call*: one endpoint, read on demand, no cache beyond the
already-shared connection). Returns:
- `corpus`: version (`02024R1689-20260727`), the acts from `corpus/manifest.json` (CELEX or
  name, language, short sha256), counts from the database: provisions and chunks per
  language and per kind (article, annex, recital).
- `index`: embedding models present with row counts and vector dimensions
  (`vector_dims`), the size of the two tables (`pg_total_relation_size`), the database kind
  (`embedded` or `postgres`, never the URL).
- `models`: embedder, reranker key, answer model, judge model; for the Ollama models,
  whether each is loaded right now (`GET /api/ps` on the local Ollama; `null` when Ollama
  does not answer within 1 s).
- `settings`: candidates (50), passages (8), expansion and its languages, source check mode,
  relevance threshold.
- `demo`: `{"faults": bool}` and the list of fault keys when enabled.

**`GET /v1/provision/{provision_id}?lang=`**: the chunks of one provision, each with
heading, text, the text that was embedded, its sha256, `sources` (authentic acts),
`cross_refs`, `binding`, the first 8 numbers of its embedding and its length, and the
lexemes of its `tsvector` (first 30). 404 when unknown. The Architecture tab uses
`art_50` (transparency obligations; *builder's call*: short, has paragraphs and points,
amended by the Omnibus) and lets the user type another id.

**Trace in the answer** (`AnswerResult` gains three fields, all defaulted so old run files
load):
- `calls: list[LlmCall]` — one per LLM call: `node` (`grade`, `generate`,
  `generate_2`), `model`, `prompt_tokens`, `completion_tokens`, `ms`, `tokens_per_s`,
  `cold` (`true` if the model was not loaded before the call, `null` if unknown).
  Tokens come from the provider's usage report (LiteLLM `stream_options` include_usage);
  when the provider gives none they are `null`, never estimated.
- `diagnostics: list[Diagnostic]` — `{kind, severity: info|warning|problem, stage,
  message}`, computed by a pure function `diagnose(result, faults)` in
  `answer/trace.py` (*builder's call*: backend, so the CLI `ask` and the eval files get the
  same list). Kinds:
  - `fault` (problem): a provoked fault was active — always first;
  - `abstained` (warning): with the reason in words (`low_relevance`,
    `no_relevant_source`, `model`, `citation_check`);
  - `citation_retry` (problem): the first draft cited a passage not shown; the problems;
  - `bottleneck` (warning): one stage took ≥ 50 % of the total;
  - `cold_model` (warning): an LLM call loaded its model first;
  - `weak_retrieval` (warning): top relevance < 0.5 while answering;
  - `expansion` (info): provisions added by cross-reference expansion, with their ids;
  - `no_rerank` (warning): passages in fused order, relevance not used for ranking.
- `faults: list[str]` — the faults active for this request.

**Faults** (*builder's call* on the set; demo mode only, setting `DEMO_FAULTS=true`,
default off; a request naming a fault when demo mode is off gets HTTP 400):
- `bad_citation`: the first draft gets an extra citation to a passage number that does not
  exist (`[k+1]`), appended to its first sentence. The citation check catches it, the
  graph rewrites with the problem in the prompt — the real defence, provoked.
- `no_rerank`: retrieval runs `hybrid` (fused order) instead of `hybrid_rerank`; the
  shown passages still get a relevance score so the drop is visible.
- `cold_model`: before the request the answer model is unloaded from Ollama
  (`keep_alive: 0`), so the call pays the load time.
- `model_down`: the answer model is called on a closed local port, so the stream ends with
  the `error` event the UI already handles.

`AskRequest` gains `faults: list[Literal[...]] = []`. `final` carries `calls`,
`diagnostics`, `faults`. The `navigator ask` CLI prints the diagnostics and calls.

### 5.2 Frontend

- **Tabs**: Architecture (first), Ask, Search explorer.
- **Architecture tab**: two lanes of blocks (Built once: Official texts → Provisions →
  Chunks → Postgres + pgvector; Every question: Dense + lexical → Rerank → Expansion →
  LangGraph answer → Citation check). Each block shows its live numbers from
  `/v1/system`. Clicking a block opens a side panel: what it does, the technology and model,
  its settings, and its known limits with the file that measured them
  (`eval/results/notes.md`, `docs/MODELS.md`). The Chunks / Postgres blocks open the
  provision drill-down (`/v1/provision/art_50`). Below the lanes, the LangGraph graph
  (nodes and conditional edges) as a small static diagram.
- **Ask tab**:
  - a **Scenarios** row above the question: buttons that fill question and language, each
    with a one-line "what to watch";
  - a **Faults** row, shown only when `/v1/system` says demo mode is on: checkboxes, with
    a red "provoked" label on any answer made with one;
  - a **Trace** panel under the answer: waterfall (bars from `timings_ms` and the marks:
    first candidates, first passages, first token), the LLM calls table, the diagnostics
    list (problem / warning / info).

### 5.3 Scenarios

A committed file `demo/scenarios.json` (*builder's call*: in the repo root, read by the API
at `GET /v1/demo/scenarios`, so the list is data, not code). Each scenario: `id`, `title`,
`lang`, `question`, `watch` (what to look at), `source` (golden id and the run file that
showed the behaviour, or "hand-written"). Chosen from `dev` items and stored runs, never
from `test` (kept out of examples). Planned set:
1. Clean English answer with citations (baseline times).
2. Unanswerable on-topic question → abstention by the model.
3. "What is the capital of France?" → relevance ≈ 0, abstention.
4. English multi-hop question answered thanks to cross-reference expansion.
5. Italian question whose expected provision is missing from the top passages.
6. Any question + `bad_citation` fault → rewrite (documented as a fault scenario).

## 6. Testing

- pytest (fast): `diagnose` per kind; the `bad_citation` wrapper; `no_rerank` mode reaches
  the retriever; `cold`/`model_down` wiring with stubs; `/v1/system` shape with stubs;
  faults refused when demo mode is off; old run files load without the new fields.
- pytest `db`: `/v1/provision/art_50` and the counts in `/v1/system` on the real index.
- vitest: waterfall bars from timings, diagnostics ordering, scenarios fill the form,
  faults row hidden when demo mode is off.
- End to end: API + UI, each scenario once, each fault once; record what happened in
  `docs/STATUS.md`.

## 7. Left to the builder

Visual details of the blocks and panels; the exact scenario questions (from the runs);
wording of diagnostics; whether the LLM-call usage comes from LiteLLM's stream or
Ollama's final message, as long as tokens are never estimated.
