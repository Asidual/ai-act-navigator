# AI Act Navigator

An assistant for EU AI and data regulation (AI Act, GDPR, NIS2 and the Italian AI law). It gives cited answers and a guided AI Act assessment, with measured quality, cost and latency. It runs fully local, at zero cost.

> **Status: milestone 1b in progress (December 2026).** AI Act ingestion, hybrid retrieval with reranking, cited answers with a citation check and abstention, a web UI that shows the architecture, traces every answer and explores the search, a synthetic golden set and the eval harness are built; results on the reporting split are below and in [eval/results/](eval/results/README.md). Details in [docs/STATUS.md](docs/STATUS.md).
>
> Informational tool, not legal advice.

## What it will do

1. **Q&A with citations.** Ask a question such as "Who must carry out a fundamental-rights impact assessment?". The answer comes only from the official texts and cites the exact article, paragraph or annex. In English it follows the cross-references of the best passages, and it says so when the texts do not answer the question.
2. **Guided AI Act assessment.** Describe an AI system, for example "CV screening with an LLM". The agent asks for the facts it is missing and classifies the system: prohibited, high-risk, transparency obligations or minimal risk, plus the provider or deployer role. It lists the obligations with citations and the date each one applies from. It stops for you to confirm the facts before giving its verdict.

## Why this project

It is built to show, with code and numbers anyone can check:

- an agent with state, clarifying questions and a human approval step (LangGraph);
- retrieval beyond "chat with your PDF": hybrid search, reranking, citation checks and abstention;
- evaluation as engineering: fixed test sets, a regression gate in CI, and a writer + blind-judge pipeline that builds the test set;
- cost and latency per request, and routing between a cheap and a strong model, chosen from measurements;
- a local deployment that is ready to move to the cloud (tracing with Langfuse comes later, on a machine with Docker).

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

On the reporting split (`test`, 148 questions in English and Italian; 130 answerable, 18 with no answer in the texts). The test set is synthetic: written and judged by local models, not reviewed by a person; its version 2 was then audited item by item by Claude agents (not a person), which fixed labels, rejected 10 flawed `test` questions and added provisions that also answer a question ([eval/golden/audit-v2.jsonl](eval/golden/audit-v2.jsonl)).

| | |
|---|---|
| Right provision among the first 5 passages (recall@5) | 0.840 (95 % interval 0.78–0.89); English 0.891, Italian 0.786; multi-hop questions 0.48 |
| Answerable questions answered | 125 of 130 |
| Questions without an answer in the texts, refused | 17 of 18 (95 % interval 0.74–0.99) |
| Citations pointing to a passage actually shown | 100 % |
| Expected provisions cited (citation recall) | 0.851 |
| Cited provisions that are among the expected or acceptable ones (citation precision) | 0.673 |
| Time per answer, median, on a laptop CPU/iGPU | 19 s |

An LLM check of the passages before the answer looked better on the tuning split when it was decided (version 1 labels; even with version 2) and worse on this one (it refused multi-hop questions whose passages each cover only part of the answer), so it is off by default; item by item, neither difference is statistically significant (McNemar p = 1.0 and 0.22). Every number comes from [eval/results/](eval/results/README.md), with the notes on each decision.

**Latency (phase D, 2026-12-17).** The reranker now runs with bfloat16 weights: same model, same 50 candidates, the same quality on `test` (golden set v3: recall@5 0.791 for both, MRR 0.672 → 0.673), rerank p50 10.7 s → 4.3 s. On the `dev` answer runs (86 questions, product settings) the median answer went from 19.0–20.3 s to 12.2 s, the first reranked passages from 11.9–12.5 s to 4.8 s, and the first answer token from 17.5–18.4 s to 10.6 s; the provisional candidates reach the screen in about 0.05 s ([eval/results/notes.md](eval/results/notes.md), phase D). The 19 s in the table above is the older `test` run.

The table above was measured before cross-reference expansion. On the English items of golden set version 3 (also audited by Claude agents, with 54 new multi-hop questions), placing the provisions the top 3 passages refer to right after them took multi-hop recall@5 on `test` from 0.522 to 0.573 (paired 95 % interval +0.008 to +0.105) and lost one factual item of 55, so it is on by default in English. The gain is only on questions built from cross-references; pairs of paragraphs of one article did not move, search takes about 1.3 s longer, and answers have not been re-run with it yet.

**Italian (2026-12-20).** English and Italian `test` questions are different questions, so the gap in the table could be the language or the questions. Every answerable `dev` question was therefore translated into the other language (74 pairs with the same expected provisions; translated by a local model, audited by Claude agents, not a person). With the question held fixed, Italian is not measurably weaker: recall@5 0.694 against 0.714 English, a difference of −0.020 (paired 95 % interval −0.074 to +0.027), and the dense and lexical candidates find as much in Italian as in English. The factual gap on `test` (0.827 against 0.945, different questions) is larger than the `dev` factual interval allows, which points to the Italian `test` questions more than to the language. Where Italian does lose, the reranker ordering the right passage lower counts more (5 provisions) than candidates never found (3), and Italian dense search finds less on multi-hop pairs. Trying another embedder or a text-search change is the author's next decision ([eval/results/notes.md](eval/results/notes.md), Italian diagnosis).

### Built with

- **Today:** Python, FastAPI (streaming answers), LangGraph, Postgres + pgvector (embedded, no Docker), local embedding and reranking models (sentence-transformers), local LLMs through Ollama and LiteLLM, React + TypeScript, GitHub Actions. How the pieces fit: [Architecture](#architecture); which models: [Models](#models).
- **Next:** a LangGraph agent for the guided assessment, with a human-approval step; tools over MCP; routing between a cheap and a strong model, chosen from measured quality and cost.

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

- **Local:** runs without Docker. Postgres + pgvector is embedded through a Python package, models run in Ollama, and it works offline. A `docker compose` file is provided as an alternative.
- **Showcase (free):** a static GitHub Pages site with the evaluation report and recorded example sessions, plus a 2-minute video.
- **Online demo (later, phase 2):** designed but not deployed yet. Phase 1 costs nothing: no paid APIs, no paid hosting.

## Evaluation plan

- **Q&A:** about 200 questions in Italian and English, including multi-hop and unanswerable ones, with reference answers. Metrics: recall@k, MRR, faithfulness, citation correctness and abstention.
- **The test set is synthetic.** This is a demo of the mechanism: local models write the questions and answers and a model of another family judges them; no person reviews them. Every results table says so.
- **Assessment:** 60–100 system descriptions with the expected category, role and obligations. Borderline cases are marked as contested.
- **Ablations:** dense vs hybrid vs hybrid + rerank vs contextual retrieval vs long context; local vs cloud vs routed.
- **Results:** [eval/results/README.md](eval/results/README.md), generated from the committed run files. A CI gate fails a pull request when recall@5 or MRR on the fast test subset drops by more than 0.02.
- **Models:** embedder (`multilingual-e5-base` or `bge-m3`) and reranker (`bge-reranker-v2-m3`) are chosen by the benchmark on the `dev` split, on the reference machine (AMD Ryzen AI Max PRO 390, 48 GB RAM, CPU inference). The golden set is frozen (now version 5, which adds 13 recital questions to `dev`; history in [eval/golden/README.md](eval/golden/README.md)). `multilingual-e5-base` is the embedder in use: `bge-m3` was run on `dev` and not adopted (see [Models](#models)). Contextual retrieval (a generated context line per chunk) was measured on `dev` and is not the default: see the notes in the results.

## Milestones

- [ ] 1. Ingestion, hybrid retrieval, cited Q&A, golden set, eval harness, CI gate
- [ ] 2. Guided assessment with human confirmation, and the assessment test set
- [ ] 3. Cheap/strong routing with cost and latency per request; MCP tool server
- [ ] 4. Red-team pass, static showcase on GitHub Pages, deployment configuration for phase 2
- [ ] 5. Results write-up and a 2-minute demo video

## Design

The full design is in [docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md](docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md).
