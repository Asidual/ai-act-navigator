# AI Act Navigator

An assistant for EU AI and data regulation (AI Act, GDPR, NIS2 and the Italian AI law). It gives cited answers and a guided AI Act assessment, with measured quality, cost and latency. It runs fully local, at zero cost.

> **Status: milestone 1a in progress (December 2026).** AI Act ingestion, hybrid retrieval with reranking, golden-set tooling and the eval harness are built; the golden set is being written, so there are no quality numbers yet. Details in [docs/STATUS.md](docs/STATUS.md).
>
> Informational tool, not legal advice.

## What it will do

1. **Q&A with citations.** Ask a question such as "Who must carry out a fundamental-rights impact assessment?". The answer comes only from the official texts and cites the exact article, paragraph or annex. It follows cross-references, and it says so when the texts do not answer the question.
2. **Guided AI Act assessment.** Describe an AI system, for example "CV screening with an LLM". The agent asks for the facts it is missing and classifies the system: prohibited, high-risk, transparency obligations or minimal risk, plus the provider or deployer role. It lists the obligations with citations and the date each one applies from. It stops for you to confirm the facts before giving its verdict.

## Why this project

It is built to show, with code and numbers anyone can check:

- an agent with state, clarifying questions and a human approval step (LangGraph);
- retrieval beyond "chat with your PDF": hybrid search, reranking, citation checks and abstention;
- evaluation as engineering: fixed test sets, a regression gate in CI, and an LLM judge validated against human labels;
- cost and latency per request, and routing between a cheap and a strong model, chosen from measurements;
- tracing (Langfuse) and a one-command local deployment that is ready to move to the cloud.

## Planned architecture

- **Corpus:** official Italian and English texts from EUR-Lex and Normattiva, split along legal structure (article, paragraph, point). Each chunk keeps its identifiers and cross-references.
- **Retrieval:** Postgres with pgvector plus full-text search, fused and reranked by a local cross-encoder.
- **Agent:** LangGraph graph with Postgres checkpoints, step and token budgets, and a human-approval interrupt. Tools are exposed over MCP.
- **API and UI:** FastAPI with streaming, and a small TypeScript/React web app.
- **Models:** local models via llama.cpp or Ollama; hosted models only on free tiers, through LiteLLM. A cheap tier and a strong tier are routed by a threshold chosen from a measured quality/cost curve.

## Run modes

- **Local:** runs without Docker. Postgres + pgvector is embedded through a Python package, models run in Ollama, and it works offline. A `docker compose` file is provided as an alternative.
- **Showcase (free):** a static GitHub Pages site with the evaluation report and recorded example sessions, plus a 2-minute video.
- **Online demo (later, phase 2):** designed but not deployed yet. Phase 1 costs nothing: no paid APIs, no paid hosting.

## Evaluation plan

- **Q&A:** 200+ questions in Italian and English, including multi-hop and unanswerable ones. Metrics: recall@k, MRR, faithfulness, citation correctness and abstention.
- **Assessment:** 60–100 system descriptions with the expected category, role and obligations. Borderline cases are marked as contested.
- **Ablations:** dense vs hybrid vs hybrid + rerank vs contextual retrieval vs long context; local vs cloud vs routed.
- **Results:** [eval/results/README.md](eval/results/README.md), generated from the committed run files. A CI gate fails a pull request when recall@5 or MRR on the fast test subset drops by more than 0.02.
- **Models:** embedder (`multilingual-e5-base` or `bge-m3`) and reranker (`bge-reranker-v2-m3`) are chosen by the benchmark on the `dev` split, on the reference machine (AMD Ryzen AI Max PRO 390, 48 GB RAM, CPU inference). Choice pending the frozen golden set.

## Milestones

- [ ] 1. Ingestion, hybrid retrieval, cited Q&A, golden set, eval harness, CI gate
- [ ] 2. Guided assessment with human confirmation, and the assessment test set
- [ ] 3. Cheap/strong routing with cost and latency per request; MCP tool server
- [ ] 4. Red-team pass, static showcase on GitHub Pages, deployment configuration for phase 2
- [ ] 5. Results write-up and a 2-minute demo video

## Design

The full design is in [docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md](docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md).
