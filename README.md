# AI Act Navigator

An assistant for EU AI and data regulation (AI Act, GDPR, NIS2 and the Italian AI law). It gives cited answers and a guided AI Act assessment, with measured quality, cost and latency. It runs fully local, at zero cost.

> **Status: milestone 1b in progress (December 2026).** AI Act ingestion, hybrid retrieval with reranking, cited answers with a citation check and abstention, a web UI to ask questions and explore the search, a synthetic golden set and the eval harness are built; results on the reporting split are below and in [eval/results/](eval/results/README.md). Details in [docs/STATUS.md](docs/STATUS.md).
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
  RR -.-> CI["CI gate: a pull request fails if quality drops<br/>(active once the baseline is committed)"]:::next
  classDef next stroke-dasharray: 5 5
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

The table above was measured before cross-reference expansion. On the English items of golden set version 3 (also audited by Claude agents, with 54 new multi-hop questions), placing the provisions the top 3 passages refer to right after them took multi-hop recall@5 on `test` from 0.522 to 0.573 (paired 95 % interval +0.008 to +0.105) and lost one factual item of 55, so it is on by default in English. The gain is only on questions built from cross-references; pairs of paragraphs of one article did not move, search takes about 1.3 s longer, and answers have not been re-run with it yet.

### Built with

- **Today:** Python, FastAPI (streaming answers), LangGraph, Postgres + pgvector (embedded, no Docker), local embedding and reranking models (sentence-transformers), local LLMs through Ollama and LiteLLM, React + TypeScript, GitHub Actions. Models and their measured speed: [docs/MODELS.md](docs/MODELS.md).
- **Next:** a LangGraph agent for the guided assessment, with a human-approval step; tools over MCP; routing between a cheap and a strong model, chosen from measured quality and cost.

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
- **Models:** embedder (`multilingual-e5-base` or `bge-m3`) and reranker (`bge-reranker-v2-m3`) are chosen by the benchmark on the `dev` split, on the reference machine (AMD Ryzen AI Max PRO 390, 48 GB RAM, CPU inference). The golden set is frozen; so far only `multilingual-e5-base` has been run, so the choice is still pending. Contextual retrieval (a generated context line per chunk) was measured on `dev` and is not the default: see the notes in the results.

## Milestones

- [ ] 1. Ingestion, hybrid retrieval, cited Q&A, golden set, eval harness, CI gate
- [ ] 2. Guided assessment with human confirmation, and the assessment test set
- [ ] 3. Cheap/strong routing with cost and latency per request; MCP tool server
- [ ] 4. Red-team pass, static showcase on GitHub Pages, deployment configuration for phase 2
- [ ] 5. Results write-up and a 2-minute demo video

## Design

The full design is in [docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md](docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md).
