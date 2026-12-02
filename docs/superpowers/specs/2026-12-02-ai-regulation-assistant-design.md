# AI-regulation assistant — design

Status: draft for approval · 2026-12-02
Repository: this one (`RagDash`), to be renamed (see "Repository and naming").

## 1. Intent and why

This is the first flagship of a public AI-engineering portfolio. Its job is to show, with code
and numbers anyone can check, the skills that 2026 job postings for AI Engineer / AI Product
Engineer ask for most and that the author's commercial work cannot show publicly:

- an agent with state, clarifying questions and a human approval step (LangGraph);
- retrieval that goes beyond "chat with your PDF": hybrid search, reranking, citations,
  abstention;
- evaluation as engineering: fixed test sets, metrics per release, a regression gate in CI,
  an LLM judge validated against human labels;
- cost and latency per request, and routing between a local model and a cloud model, justified
  by measurements;
- observability (traces) and a cloud deployment (GCP);
- the reasoning behind each choice: alternatives considered and rejected, written down.

It is also the public counterpart of the author's Accenture work on legal and regulatory
documents (multi-agent system, RAG over 10,000+ documents), rebuilt from scratch on public
data with no client material.

Success = a recruiter can open a live demo, watch a 2-minute video, and read a README whose
evaluation tables, cost/latency numbers and trade-offs hold up in a technical deep-dive.

## 2. Users and what they do

User: someone in an Italian or European SME who must understand the obligations attached to an
AI system or a personal-data process (product manager, CTO, DPO, compliance officer). Not a
lawyer, but has to decide and document.

Two modes:

1. **Q&A with citations.** The user asks a question ("Who must carry out a fundamental-rights
   impact assessment?"). The assistant answers only from the official texts, cites the exact
   provision (regulation, article, paragraph, annex), follows cross-references, and says so
   when the texts do not answer the question.
2. **Guided AI Act assessment.** The user describes an AI system ("CV screening with an LLM").
   The agent asks for the missing facts it needs, classifies the system under the AI Act
   (prohibited practice / high-risk / transparency obligations / minimal risk, plus the
   provider-vs-deployer role and the general-purpose-AI case where relevant), lists the
   resulting obligations with citations, and stops for the user to confirm the facts before
   giving the final verdict. The result can be exported (Markdown/PDF).
   Scope of the verdict (builder's call, recorded here): the classification and the scored
   obligations are the AI Act's. Obligations from GDPR, NIS2 and the Italian AI law that the
   described system triggers (for example a DPIA, Art. 22 GDPR, informing workers) appear in a
   separate "also check" section with citations; they are reported and spot-checked, but not
   part of the scored obligation recall in v1. Each obligation shows the date from which it
   applies, taken from the binding text.

Every answer carries a short notice: informational, not legal advice.

## 3. Goals, non-goals, anti-goals

Goals

- G1. Correct, cited answers on the corpus below; explicit abstention when the corpus has no
  answer.
- G2. Guided assessment that reaches the correct AI Act category on a fixed test set, asks for
  missing facts instead of guessing, and pauses for human confirmation.
- G3. Measured quality, cost and latency per release, visible in the README and enforced in CI.
- G4. Same code runs fully local (offline, local model) and online (GCP demo).
- G5. A local/cloud routing policy whose threshold is chosen from a measured quality/cost curve.

Non-goals

- Legal advice, contract review, or any domain outside the corpus.
- User accounts, multi-tenancy, uploading private documents (possible later, not in v1).
- Covering every EU regulation; the corpus stays small and deep.
- Fine-tuning in this project (that is flagship C; its model may later plug in as the local
  router).

Anti-goals (would make the project a failure even if it "works")

- An answer that cites a provision that does not say what the answer claims.
- A confident verdict on a system the agent did not have enough facts to classify.
- Numbers in the README that cannot be reproduced from the repository.
- A demo that can run up an unbounded API bill.
- Any client, employer or proprietary material in the repository or its history.

## 4. Corpus

Official texts only, in Italian and English, with an explicit as-of date:

- Regulation (EU) 2024/1689 (AI Act), including annexes and recitals;
- Regulation (EU) 2016/679 (GDPR);
- Directive (EU) 2022/2555 (NIS2);
- the Italian law on artificial intelligence (Legge 23 settembre 2025, n. 132 — builder to
  confirm the exact citation and source URL before ingesting).

Sources: EUR-Lex for EU acts (reuse allowed under the EU reuse policy, with attribution);
Normattiva / Gazzetta Ufficiale for the Italian law. Recitals are indexed but marked as
non-binding, and answers must say when they rely on a recital.

Versions: the corpus is a snapshot with a date shown in the UI. If an amendment is adopted
during the project (for example changes to AI Act timelines), it is ingested as a new version
and the assistant can say which version an answer refers to.

Boundaries (builder's call, recorded here):

- Binding texts are ingested from the Official Journal versions (authentic); amending acts and
  corrigenda are ingested as versions. The EUR-Lex consolidated text may be used for display
  but citations always point to the authentic text.
- Proposals not yet adopted (e.g. the Digital Omnibus changes to AI Act deadlines) are not
  ingested as law; the assistant may mention that a proposal exists only through a short,
  dated note maintained in the repository.
- Commission guidelines (AI system definition, prohibited practices, and the high-risk
  classification guidelines if published) are added in milestone 2 as a separate, labelled
  "guidance, not binding" source, because the classification logic leans on them. This adds a
  PDF ingestion path for those documents only.

## 5. Approaches considered

| Approach | What it is | Trade-off | Decision |
|---|---|---|---|
| A. LangGraph + own retrieval on Postgres | Assessment as a LangGraph graph with checkpoints and an interrupt for human approval; hybrid search (pgvector + full-text) and a local cross-encoder reranker written in the project; routing through LiteLLM; local model via llama.cpp/Ollama (OpenAI-compatible API) | More code, but every choice is visible and measurable, identical locally and on GCP; LangGraph is named in target postings | **Chosen** |
| B. Same retrieval, hand-written orchestration (state machine or Pydantic AI) | Fewer dependencies | Re-implements checkpoints and human-in-the-loop that LangGraph provides; loses a framework recruiters look for. Kept as a later comparison POC ("LangGraph vs hand-written loop") | Rejected for v1 |
| C. Managed Google services (Vertex AI Search / RAG Engine, Agent Builder) | Fastest to put online | Hides exactly the engineering the project must show (retrieval, reranking, routing, measurements) and has no local mode | Rejected |

Chosen by the author in conversation: approach A, the regulation domain, mode 2 (guided
assessment) on top of Q&A, and the deployment model in section 8.

## 6. How it works (decided parts)

Ingestion

- Parse the official HTML/XML (not PDF) so structure is reliable.
- Split along legal structure: article → paragraph → point; annexes by section; recitals
  separately. Each chunk keeps its identifiers (act, article, paragraph, point, language,
  version) and its outgoing cross-references.
- Contextual retrieval: each chunk is prefixed with a short generated context (which act,
  which chapter, what the provision is about) before embedding; the effect is measured, not
  assumed.
- Italian and English versions share provision identifiers, so a citation is the same in both
  languages.

Retrieval

- Postgres with pgvector (dense) and full-text search (lexical), fused with reciprocal rank
  fusion, then a cross-encoder reranker run locally; top 5–8 passages go to the model.
- A cross-reference tool lets the agent fetch the provisions a passage points to.

Agent (LangGraph)

- Q&A path: classify and possibly rewrite the question → retrieve → answer with citations or
  abstain → citation check (every cited provision must exist and be among the retrieved or
  fetched passages; otherwise the answer is regenerated or downgraded to abstention).
- Assessment path: collect facts → ask for what is missing (bounded number of questions) →
  check prohibited practices → check high-risk (Annex I and Annex III, plus the exceptions) →
  check transparency obligations → determine role (provider/deployer/…) → list obligations
  with citations → interrupt for user confirmation → final report.
- State and checkpoints in Postgres; a step budget, a token budget and a deterministic stop
  condition on every run.
- Tools are exposed through MCP (search, read provision, follow cross-reference, compare
  versions), so the same tools can be used by other MCP clients.

Interfaces

- FastAPI backend with streaming (SSE) answers.
- Small web UI in TypeScript + React: chat, citations that open the provision text, the
  assessment flow with its confirmation step, the corpus as-of date, the legal notice.

## 7. Local vs cloud

- Local: an open-weight model served by llama.cpp or Ollama on the author's own machine
  (AMD GPU/APU via Vulkan is the reference), embeddings and reranker local.
- Cloud: hosted models through LiteLLM, provider-agnostic; which ones is decided in the plan.
- Routing: a cheap model handles classification, query rewriting and simple factual
  questions; a stronger model handles synthesis, multi-hop questions and the assessment
  verdict. The routing threshold is set from a measured curve of quality vs share of traffic
  sent to the cheap model.
- "Local only" mode: everything stays on the machine (the privacy story for regulated
  companies), with its measured quality and latency gap reported honestly.
- What routing means in each setup (builder's call, recorded here): routing is always between
  a cheap tier and a strong tier. Locally (hybrid setup) the cheap tier is the local model and
  the strong tier a cloud model: this is where the headline quality/cost curve is measured.
  In the online demo both tiers are cloud models (cheap vs strong). In local-only mode both
  tiers are local. The README reports the curve for the hybrid setup and the demo's setting.

## 8. Deployment

- Local: one `docker compose up` starts API, UI, Postgres + pgvector, self-hosted Langfuse,
  and the local model server. Works offline once models and corpus are downloaded.
- Online demo: GCP Cloud Run (API + UI), a serverless Postgres with pgvector on a free tier
  (e.g. Neon or Supabase), Langfuse Cloud free tier, models through APIs (no cloud GPU).
  Traces, costs and eval scores exported to BigQuery for a cost dashboard.
- Abuse and cost protection: per-visitor rate limit and a hard daily spend cap on API calls;
  when the cap is hit the demo says so instead of failing silently.
- Prices and free-tier limits are checked against the providers' pages before any account is
  opened.
- Demo data (builder's call, recorded here): the author is the data controller and the demo
  shows a short privacy notice. By default the raw text of visitors' questions is not stored;
  traces keep metrics, routing and retrieved provision ids. Visitors can opt in to share a
  conversation for evaluation; opted-in traces are scrubbed of personal data and kept for a
  limited period stated in the notice. Only opted-in traces feed the third evaluation level.

## 9. Evaluation

Test sets (written and committed before any tuning, kept out of prompts and examples)

- Q&A golden set: at least 200 questions, Italian and English, with the expected provisions
  and a reference answer. Includes multi-hop questions (cross-references, exceptions), and
  unanswerable questions to measure abstention.
- Assessment set: 60–100 short system descriptions with the expected AI Act category, role
  and key obligations; some deliberately missing a decisive fact, to test that the agent asks.
- Part of each set is written by hand by the author; the rest is generated with a
  writer + blind-judge pipeline and reviewed.

Metrics

- Retrieval: recall@k, MRR on the expected provisions.
- Answers: faithfulness, citation correctness, abstention correctness.
- Assessment: category accuracy, role accuracy, obligation recall, rate of correct clarifying
  questions, rate of unwarranted verdicts.
- Trajectory: steps, tool errors, cost and latency per task (p50/p95 per stage).

Judge validation: the LLM judge is checked against about 80–100 labels written by the author
(agreement reported, e.g. Cohen's kappa); only a validated judge is used for gates.

Three levels: a fast subset on every pull request as a regression gate; the full suite on
demand / nightly; a sample of real demo traces reviewed and turned into new test cases.

CI and labels (builder's call, recorded here): GitHub runners cannot run the local model, so
the pull-request gate uses deterministic checks (retrieval recall@k on the golden set,
citation existence, schema checks) plus replayed recorded model outputs; LLM-judged metrics
run in the full suite with an explicit budget. Until the judge is validated, gates use only
deterministic metrics. Ground truth for the assessment set favours cases the texts settle
clearly (Annex III entries, examples given in official guidance); borderline cases are kept
but marked "contested" and reported separately rather than scored as right or wrong.

Ablations reported in the README: dense vs hybrid vs hybrid + rerank vs + contextual retrieval
vs long context; local vs cloud vs routed; with and without the citation check.

## 10. Observability and security

- Every request traced (OpenTelemetry → Langfuse): stages, tokens, cost, latency, model used,
  routing decision, retrieved provisions.
- Inputs treated as untrusted: user text cannot change tool permissions; tools are read-only
  over the corpus; no tool can reach the network in the online demo except the model APIs.
- A red-team pass (prompt injection, requests outside scope, attempts to get legal advice
  without the notice) with its attack-success rate before and after defences, as a later
  milestone.

## 11. Repository and naming

- This repository is reused and renamed so its history stays; proposed name
  `ai-act-navigator` (author may choose another).
- The third-party PDF `documents/Rapporto-Annuale-2024.pdf` is removed from the files and from
  the git history before the repository is promoted; this rewrites history and needs a force
  push, done only with the author's explicit OK.
- The existing FastAPI skeleton and the chunk types are kept where they fit; empty routes are
  replaced.
- README follows the portfolio template: problem, demo, architecture, decisions and
  trade-offs, local vs cloud, evaluation, failure modes, cost and latency, observability,
  security, how to run, use of coding agents, next steps.

## 12. Milestones

1. Corpus ingestion + hybrid retrieval + Q&A with citations, Q&A golden set, eval harness,
   CI gate, Langfuse locally.
2. Guided assessment (LangGraph, checkpoints, human confirmation), assessment test set.
3. Routing local/cloud with cost and latency per request; MCP tool server.
4. Online demo on GCP with rate limit and spend cap; BigQuery export; red-team pass.
5. README write-up, 2-minute video, LinkedIn post with the results table.

## 13. Left to the builder

- Exact local and cloud models, embedding model and reranker, chosen with a small benchmark
  and recorded in the README.
- Chunk sizes, fusion parameters, number of passages, prompt wording.
- The frontend framework details within TypeScript + React.
- Which serverless Postgres provider, after checking free-tier limits.
- Test layout, CI provider details (GitHub Actions expected).
