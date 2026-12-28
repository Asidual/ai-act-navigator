# AI Act Navigator

An assistant for the EU AI Act. It answers questions in English and Italian only from the official texts, cites the article and paragraph behind every claim, and says so when the texts do not answer. Quality and latency are measured, and it runs fully local, at zero cost.

**[Open the showcase](https://asidual.github.io/ai-act-navigator/)**: the real interface replaying recorded answers, step by step, at the speed they were produced. Nothing to install.

> Informational tool, not legal advice.

## What it does today

- **Cited answers.** Ask "Who must carry out a fundamental-rights impact assessment?" and the answer cites the exact article, paragraph or annex. In English it also follows the cross-references of the best passages.
- **It refuses.** When the retrieved provisions do not answer, it says so instead of guessing; a citation to a passage that was not shown is rejected and the answer rewritten once.
- **It shows its work.** The web UI draws the steps of every answer while they run, then their times, the model calls and the problems found.
- **One law:** the AI Act as amended by the Digital Omnibus on AI, with the recitals of both acts.

## What comes next

Not built yet:

- **Guided AI Act assessment.** Describe an AI system, for example "CV screening with an LLM"; the agent asks for the facts it is missing, classifies the system and the role, lists the obligations with citations and dates, and stops for you to confirm the facts before its verdict.
- **More laws:** GDPR, NIS2 and the Italian AI law (Law 132/2025).
- Routing between a small and a large model, and the tools over MCP.

## Why this project

It is built to show, with code and numbers anyone can check:

- retrieval beyond "chat with your PDF": hybrid search, reranking, cross-references, citation checks and abstention;
- evaluation as engineering: fixed test sets, rules written before the runs, a regression gate in CI, and results that are reported when they go the wrong way;
- latency measured per step, and cut without losing quality;
- an answer flow with state and a retry loop (LangGraph), the groundwork for the assessment agent.

## How it works

Solid boxes work today; dashed boxes are optional or next.

### From the law to a cited answer

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 360}}}%%
flowchart TB
  subgraph once["Prepared once"]
    A["Official EU texts, English and Italian<br/>(EUR-Lex, through the Cellar API)"] --> B["Split along the legal structure:<br/>article, paragraph, point,<br/>with cross-references kept"]
    B --> C["A short context line per passage<br/>(written by a local LLM, optional)"]
    C --> D[("Two search indexes: by meaning and by words<br/>(embeddings and full text in Postgres + pgvector)")]
  end
  subgraph every["For every question"]
    Q["Question, in English or Italian"] --> S1["Search by meaning<br/>(dense, embeddings)"]
    Q --> S2["Search by words<br/>(lexical, full text)"]
    S1 --> F["Merge the two result lists<br/>(reciprocal rank fusion)"]
    S2 --> F
    F --> R["A second model re-orders the best candidates<br/>(cross-encoder rerank)"]
    R --> X["English only: the provisions the top 3 passages refer to<br/>are placed right after them (cross-reference expansion)"]
    X --> P["Passages with a relevance %<br/>(search explorer and API)"]
    P --> ANS["A local LLM answers only from these passages,<br/>citing article and paragraph for every claim,<br/>or says the texts do not answer (gemma4, LangGraph)"]
    P -.-> G["Optional: the LLM first checks which passages answer the question<br/>(measured, off by default)"]:::next
    G -.-> ANS
    ANS --> CK["Every citation is checked against the passages:<br/>one rewrite, then abstention"]
    CK --> OUT["The answer streams into the web UI;<br/>each citation opens the provision's text"]
  end
  D --> S1
  D --> S2
  classDef next stroke-dasharray: 5 5
```

![The Ask tab: an answer whose citations open the provision text, next to the retrieved provisions with their relevance](docs/images/ask.png)

![The search explorer: one question, two retrieval setups side by side, each passage with its relevance](docs/images/search-explorer.png)

Every step runs on a laptop with open models, offline and at zero cost. Searching by meaning and by words together finds passages that either one alone misses, and the reranker puts the ones that actually answer the question first. The answer may only use those passages: a citation that does not point to one of them is rejected, and when the passages do not answer, the assistant says so instead of guessing. The search explorer runs one question against two setups side by side, so each retrieval choice can be seen, not only claimed.

### How quality is measured

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TB
  W["A local model writes questions and reference answers<br/>from the official texts (gemma4)"] --> J["A model from another family judges each one blind<br/>and drops the weak ones (qwen3)"]
  J --> GS[("Frozen test set:<br/>a tuning split and a reporting split")]
  GS --> E["Every retrieval setup and the answer path are run on it<br/>(recall@k, MRR, abstention, citations, latency)"]
  E --> RR["Results report, generated from the committed run files"]
  RR --> CI["CI gate: a pull request fails if quality drops<br/>(baseline from a Linux CI run)"]
```

Changes are judged by numbers, not by impressions: the test set is fixed before any tuning, choices are tuned on one split and reported on the other, and every result in [eval/results/](eval/results/README.md) comes from a file in the repository. The test set is synthetic (written and judged by models, not reviewed by a person), and every results table says so.

### Results so far

On the reporting split (`test`, 173 questions in English and Italian: 155 answerable, 18 with no answer in the texts), with the current configuration, 2026-12-28. The test set is synthetic: written and judged by local models and audited item by item by Claude agents, not reviewed by a person ([eval/golden/README.md](eval/golden/README.md)).

| | | 95 % interval |
|---|---|---|
| Right provision among the first 5 passages (recall@5) | 0.795; English 0.802, Italian 0.786 | 0.73–0.85 |
| – questions on one article / on several articles | 0.880 / 0.555 | |
| Right provision among the 8 passages the model reads | 0.820 | 0.76–0.87 |
| Answerable questions answered | 147 of 155 | 0.90–0.97 |
| Questions without an answer in the texts, refused | 17 of 18 | 0.74–0.99 |
| Answers whose citations all point to a passage shown | 100 % | |
| Expected provisions cited, over all answerable questions | 0.782 | 0.72–0.84 |
| Cited provisions that are expected or acceptable (citation precision) | 0.671 | |
| Time per answer, median, on a laptop CPU/iGPU | 12.9 s (first word after 11.2 s) | |

- **Compared with the first `test` run** (2026-12-04: recall@5 0.840, 125 of 130 answered, 19.0 s): the test set has since gained 25 English questions that join several articles, the hardest kind (recall@5 0.58). On the 130 questions both runs share, recall is the same (0.840 and 0.837). Answers are a third faster. On those 130 the current run refused three more (122 answered against 125).
- **Weakest point:** questions that need several articles.
- **Not measured:** whether each cited passage supports its sentence; "answered" does not mean "answered right".

What was tried, by rules written before each run, and what came of it ([eval/results/notes.md](eval/results/notes.md)):

| Change | Outcome |
|---|---|
| Reranker in bfloat16 | Adopted: same recall@5 on `test`, rerank p50 10.7 s → 4.3 s |
| Following the cross-references of the top 3 passages, in English | Adopted: multi-hop recall@5 on `test` 0.522 → 0.573 (interval of the change +0.008 to +0.105); only questions built from cross-references gain |
| A generated context line per passage | Not adopted: helps the search by meaning, adds nothing after the rerank |
| An LLM check of the passages before the answer | Reverted: better on the tuning split, worse on `test` |
| 12 passages instead of 8, with and without a limit on recitals | Not adopted: the model sees more of the right provisions but does not reliably cite more of them |
| Another embedder (`bge-m3`) for Italian | Not adopted: no gain on `dev`. With the same questions in both languages, Italian is not measurably weaker (−0.020, interval −0.074 to +0.027) |

### Built with

- **Today:** Python, FastAPI (streaming answers), LangGraph, Postgres + pgvector (embedded, no Docker), local embedding and reranking models (sentence-transformers), local LLMs through Ollama and LiteLLM, React + TypeScript, GitHub Actions. How the pieces fit: [Architecture](#architecture); which models: [Models](#models).

## Run it

Needs [uv](https://docs.astral.sh/uv/), Node.js and, for the answers, [Ollama](https://ollama.com) with `gemma4:26b` (18 GB). The first index build downloads the embedding model (1.1 GB), the first search the reranker (2.2 GB).

```
cd backend
uv sync
uv run navigator corpus build
uv run navigator index build --embedder e5-base
uv run navigator search "Who must carry out a fundamental rights impact assessment?" --lang en
```

Web UI, in two terminals from the repository root:

```
cd backend && uv run uvicorn navigator.api.main:app     # API on :8000
cd frontend && npm install && npm run dev               # UI on http://localhost:5173
```

Tests: `uv run pytest -q -m "not db"` in `backend/`, `npm test` in `frontend/`. Every tool, model and option is in [docs/SETUP.md](docs/SETUP.md).

## Architecture

One Python package, `navigator` (in `backend/`), serves the command line, the API and the evaluation, so every eval run executes the same code as the product. The work splits into three parts: building the corpus and the index (once, from the command line), answering questions (API or command line), and measuring quality (command line).

```mermaid
flowchart LR
  subgraph build["Built once (navigator corpus, index)"]
    CEL["Cellar API<br/>(Publications Office)"] --> FETCH["fetch<br/>raw files + sha256 manifest"]
    FETCH --> PARSE["parsers<br/>consolidated text, OJ recitals"]
    PARSE --> XREF["cross-references<br/>EN/IT, resolved to provisions"]
    XREF --> CHUNK["structure-aware chunker"]
    CHUNK -.-> CTX["context line per chunk<br/>(gemma4, optional)"]
    CHUNK --> EMB["embeddings<br/>(multilingual-e5-base)"]
    CTX -.-> EMB
  end
  EMB --> PG[("Postgres + pgvector<br/>chunks, full text,<br/>embeddings per model")]
  subgraph serve["Every question (FastAPI, navigator ask/search)"]
    UI["React UI<br/>Ask tab, search explorer"] -- "/v1/ask (SSE)" --> API["FastAPI"]
    UI -- "/v1/search" --> API
    API --> GRAPH["answer graph<br/>(LangGraph)"]
    API --> RET["Retriever<br/>dense + lexical, RRF,<br/>rerank, expansion"]
    GRAPH --> RET
    GRAPH --> LLM["LiteLLM to Ollama<br/>(gemma4:26b)"]
  end
  RET --> PG
  subgraph measure["Quality (navigator golden, eval)"]
    GOLD[("golden set<br/>frozen, dev / test")] --> RUNS["retrieval and answer runs,<br/>judge, paired comparisons"]
    RUNS --> RES["eval/results/*.json<br/>report, regression gate"]
  end
  RUNS --> RET
  RUNS --> GRAPH
```

### Packages

| Package | What it does | Main modules |
|---|---|---|
| `corpus/` | Downloads the official texts from the Cellar API (never scraped), parses the consolidated text and the Official Journal recitals into provisions with the same ids in English and Italian, resolves cross-references and splits along the legal structure | `sources`, `parse_consolidated`, `parse_oj`, `crossrefs`, `chunk`, `contextualize`, `build` |
| `index/` | Postgres schema, embedders and index build; embedded Postgres through `pgembed` or any Postgres URL | `schema.sql`, `db`, `embed`, `build` |
| `retrieval/` | Dense and lexical search, reciprocal rank fusion, cross-encoder rerank (several runtime variants), cross-reference expansion, parent articles | `search`, `rerank`, `expand`, `parent` |
| `answer/` | Cited answers: the LangGraph graph, the optional source check, the prompt, answer parsing, the citation check, citation labels in English and Italian | `graph`, `grade`, `prompt`, `parse`, `labels`, `llm` |
| `api/` | FastAPI: `/v1/search` and `/v1/ask` as Server-Sent Events; stops the model when the client goes away | `main`, `routes_search`, `routes_ask` |
| `golden/` | Golden-set schema, the writer + blind-judge generator, multi-hop candidates, audits that build each frozen version | `schema`, `generate`, `multihop`, `audit`, `review` |
| `eval/` | Retrieval and answer metrics, runs, LLM judge, confidence intervals and paired tests, report, regression gate, reranker benchmark | `retrieval`, `answers`, `metrics`, `stats`, `judge`, `report`, `gate`, `rerank_bench` |
| `frontend/` | Vite + React + TypeScript UI: the Ask tab (streaming answer, citation chips that open the provision) and the search explorer (two setups side by side) | |

### Storage

Two tables in Postgres with pgvector ([backend/navigator/index/schema.sql](backend/navigator/index/schema.sql)):

- `chunks`: one row per passage and language, with the provision id, heading, text, cross-references and a `tsvector` for full-text search (GIN index);
- `embeddings`: one vector per chunk **and model**, so several indexes (for example `e5-base` and `e5-base+ctx`) live side by side. Each row stores the sha256 of the text it embeds.

Vector search is exact (a sequential scan): the corpus is a few thousand rows, and an approximate index would cap recall for no measurable gain. There is no separate vector database.

### Retrieval

1. **Dense search:** the question is embedded (`query:` prefix for E5) and compared by cosine distance.
2. **Lexical search:** Postgres full text, ranked with `ts_rank` normalised by length (unnormalised ranking favoured long list chunks).
3. **Fusion:** reciprocal rank fusion of the two lists; the top 50 candidates go on.
4. **Rerank:** a cross-encoder scores each (question, passage) pair; its score is also the relevance % shown in the UI.
5. **Cross-reference expansion (English only):** the provisions the top 3 passages refer to are placed right after them.

The answer uses the first 8 passages.

### Answer graph

```mermaid
flowchart LR
  Q(("question")) --> R["retrieve"]
  R -- "top relevance below threshold" --> FIN["finalize"]
  R -- "source check on" --> G["grade<br/>(optional source check)"]
  R -- "otherwise" --> GEN["generate<br/>(cited answer)"]
  G -- "no passage answers" --> FIN
  G --> GEN
  GEN --> CK["check<br/>every citation is a passage shown"]
  CK -- "invalid citation, first draft" --> GEN
  CK --> FIN
  FIN --> OUT(("answer or abstention"))
```

- `generate` writes an answer from the passages only, with a citation label (for example `Art. 5(1)(a)`) on every claim, or says the texts do not answer.
- `check` rejects citations that do not point to a passage shown; the model rewrites once, then the assistant abstains.
- The relevance threshold (0 by default, so off) and the source check (`ANSWER_GRADE=off|filter|partial`, off by default) were measured and are off for the reasons in [eval/results/](eval/results/README.md).

### Streaming

`/v1/ask` streams Server-Sent Events, so the UI shows progress before the answer is written
(the Ask tab draws the graph's nodes and the steps inside them live; contract in
`backend/navigator/api/routes_ask.py`):

| Event | When |
|---|---|
| `node` | a LangGraph node starts, ends or fails, from LangGraph's own task stream (`stream_mode="tasks"`) |
| `candidates` | the fused candidates, before the rerank (shown dimmed, as a provisional order) |
| `stage` | a step inside a node starts (`search`, `rerank`, `expand`, `grade`, `generate`, then `load` for a cold model or `prefill`, `write`, `check`) with the elapsed milliseconds and, for most, the facts known at that moment (`detail`) |
| `passages` | the reranked passages the answer will use |
| `graded` | the source check's verdict, when it is on |
| `token` | the answer text, as it is written |
| `retry` | the citation problems that trigger the rewrite |
| `final` | the answer with its checked citations, or the abstention, plus timings, the LLM calls (tokens, speed, cold start) and the diagnostics |
| `error` | a failure after the stream started (for example Ollama not running) |

### Design choices

- **One package for product and evaluation:** a measured number describes the code that runs.
- **Postgres for everything** (vectors and full text): no vector database or search service to run.
- **Models behind configuration keys and LiteLLM:** the embedder, the reranker variant and the LLMs change through settings, not code.
- **Every default is decided by a rule written before the run:** tuned on `dev`, confirmed once on `test`, with the decision in [eval/results/notes.md](eval/results/notes.md).
- **Zero cost, local:** CPU for embeddings and rerank, the integrated GPU through Ollama for the LLMs; no paid API.

## Models

All open models, run locally on the reference machine (AMD Ryzen AI Max PRO 390, Radeon 8050S integrated GPU, 48 GB RAM). Architecture, settings and measured speed of each one: [docs/MODELS.md](docs/MODELS.md).

| Model | Role | Runs on | Size on disk | License |
|---|---|---|---|---|
| [`intfloat/multilingual-e5-base`](https://huggingface.co/intfloat/multilingual-e5-base) | embeddings for dense search (768 dimensions, English and Italian) | CPU, sentence-transformers | 1.1 GB | MIT |
| [`BAAI/bge-reranker-v2-m3`](https://huggingface.co/BAAI/bge-reranker-v2-m3) | cross-encoder reranker; relevance % in the UI | CPU, sentence-transformers (PyTorch bfloat16; ONNX Runtime optional) | 2.2 GB | Apache-2.0 |
| `gemma4:26b` (Gemma 4 26B-A4B, Q4_K_M) | cited answers; context lines for contextual retrieval; writer of the golden set | integrated GPU, Ollama | 18 GB | Apache-2.0 |
| `qwen3:30b-a3b-instruct-2507-q4_K_M` (Qwen3 30B-A3B Instruct 2507) | blind judge of the golden set and of the answers (a different family from the writer) | integrated GPU, Ollama | 18 GB | Apache-2.0 |

- The LLMs are called with thinking off: with it on, gemma4 reasons at length on every call, is several times slower and can return an empty answer.
- The reranker can run as PyTorch fp32, bfloat16 (the default since phase D), dynamic int8, or ONNX Runtime fp32 / int8 (`navigator index export-reranker`). bfloat16 became the default because it passed the rule fixed before the runs: no item lost on `dev`, the same answers on `dev`, lost ≤ gained on `test` ([eval/results/notes.md](eval/results/notes.md), phase D); both int8 variants lost items.
- `BAAI/bge-m3` was tried as the embedder on `dev` (2026-12-20) and not adopted: it did not improve Italian retrieval ([eval/results/notes.md](eval/results/notes.md)); `hash-64` is a deterministic stand-in used only by the tests.

## Interview demo

The web UI is built to show the machinery, not only the answers ([docs/DEMO.md](docs/DEMO.md), design [docs/superpowers/specs/2026-12-17-demo-transparency-design.md](docs/superpowers/specs/2026-12-17-demo-transparency-design.md)):

- **Architecture tab:** the two lanes of the diagram above as clickable blocks. Every figure on a block is read from the running system (`GET /v1/system`: database counts, the manifest, the models Ollama has loaded); each block opens what it does, its settings and its known limits with the file that measured them. One provision (Article 50 by default) is shown as stored: the text that was embedded, the head of its 768-dimension vector, its full-text lexemes, its cross-references.
- **Inside the answer, live:** while an answer runs, the LangGraph nodes light up as they start and end (from LangGraph's task stream, `node` events) and each step inside them shows what it does and its running time: search, rerank, cross-references, the model loading or reading the prompt, writing, the citation check, a rewrite. Thinking mode stays off (about 4x slower, `docs/MODELS.md`), so the steps shown are the pipeline's, not the model's reasoning.
- **A trace under every answer:** a waterfall of the stages with their milliseconds, the LLM calls with the tokens Ollama reports (never estimated), time to first token, speed and cold or warm model, and the diagnostics: abstention and its reason, the citation rewrite, the bottleneck stage, weak retrieval, cross-reference expansion.
- **Scenarios:** real `dev` questions chosen because they produce a known behaviour (a clean answer, an on-topic question the law does not answer, an off-topic one, a multi-hop question saved by expansion, an Italian question answered from the wrong provisions), and **faults provoked on purpose**, labelled on screen: an invalid citation that the check catches and the model rewrites, no rerank, a cold model, the model down. Faults work only when the API runs with `DEMO_FAULTS=true`.

## Run modes

- **Local:** the full system, without Docker. Postgres + pgvector is embedded through a Python package, models run in Ollama, and it works offline. A `docker compose` file is provided as an alternative.
- **Showcase:** a static [GitHub Pages site](https://asidual.github.io/ai-act-navigator/) built from the same web UI (`npm run build:showcase`). It replays answers recorded on the reference machine with `navigator showcase record`, unedited, including the weak ones; it cannot answer new questions ([design](docs/superpowers/specs/2026-12-28-showcase-design.md)).
- **Online demo:** designed but not deployed. Phase 1 costs nothing: no paid APIs, no paid hosting.

## Evaluation

- **Q&A:** 173 `test` and 173 `dev` questions in English and Italian, including multi-hop, recital and unanswerable ones (golden set version 5, history in [eval/golden/README.md](eval/golden/README.md)). Metrics: recall@k, MRR, abstention, citation validity, precision and recall, latency.
- **The test set is synthetic.** Local models write the questions and answers, a model of another family judges them and Claude agents audit them; no person reviews them. Every results table says so.
- **What is not measured:** whether each cited passage supports its sentence. A model judge was built for it and did not agree enough with the reviewed labels, so its numbers are withheld ([eval/results/notes.md](eval/results/notes.md)).
- **Results:** [eval/results/README.md](eval/results/README.md), generated from the committed run files. A CI gate fails a pull request when recall@5 or MRR on the fast test subset drops by more than 0.02.
- **Later:** a set of system descriptions with the expected category, role and obligations, for the guided assessment.

## Milestones

- [x] 1. AI Act ingestion, hybrid retrieval, cited Q&A, golden set, eval harness, CI gate, static showcase
- [ ] 2. Guided assessment with human confirmation, and the assessment test set
- [ ] 3. Cheap/strong routing with cost and latency per request; MCP tool server
- [ ] 4. Red-team pass, 2-minute demo video, deployment configuration for phase 2
- [ ] 5. More laws: GDPR, NIS2, Italian Law 132/2025

## Design

The full design is in [docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md](docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md).

## Licence

Code: [MIT](LICENSE). The official texts in `corpus/raw/`, and the passages quoted from them, are © European Union and reused under the Commission's reuse policy ([corpus/ATTRIBUTION.md](corpus/ATTRIBUTION.md)); only the Official Journal is authentic. Models keep their own licences ([Models](#models)).
