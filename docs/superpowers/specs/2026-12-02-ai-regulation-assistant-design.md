# AI-regulation assistant — design

Status: approved by the author · 2026-12-02 (zero-cost phase 1; corpus source updated for the Digital Omnibus)
Repository: `Asidual/ai-act-navigator` (local folder still named `RagDash`).

## 0. Cost rule

Phase 1 (everything in this document unless marked "phase 2") costs nothing to build, run or
show:

- no paid API usage, no paid hosting, no payment card on file with any provider;
- models run locally; a hosted model is used only on a free tier, after its limits and
  data-use terms have been checked on the provider's own pages;
- visibility comes from free channels: the public GitHub repository, GitHub Actions, a static
  showcase on GitHub Pages and a recorded video.

An online live demo and any other paid or account-bound deployment is phase 2, decided
separately later. Phase 1 keeps the code ready for it (containers, configuration,
provider-agnostic model routing) but does not run it. When in doubt, the cheaper option wins.

## 1. Intent and why

This is the first flagship of a public AI-engineering portfolio. Its job is to show, with code
and numbers anyone can check, the skills that 2026 job postings for AI Engineer / AI Product
Engineer ask for most and that the author's commercial work cannot show publicly:

- an agent with state, clarifying questions and a human approval step (LangGraph);
- retrieval that goes beyond "chat with your PDF": hybrid search, reranking, citations,
  abstention;
- evaluation as engineering: fixed test sets, metrics per release, a regression gate in CI,
  an LLM judge validated against human labels;
- cost and latency per request, and routing between a cheap and a strong model, justified by
  measurements;
- observability (traces) and a deployment that starts with one command; the cloud deployment
  is designed for but deferred to phase 2;
- the reasoning behind each choice: alternatives considered and rejected, written down.

It is also the public counterpart of the author's Accenture work on legal and regulatory
documents (multi-agent system, RAG over 10,000+ documents), rebuilt from scratch on public
data with no client material.

Success (phase 1) = a recruiter can read a README whose evaluation tables, cost/latency
numbers and trade-offs hold up in a technical deep-dive, browse a static showcase page with
real recorded sessions, watch a 2-minute video, and run the whole thing locally with one
command.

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
- G4. Runs fully local and offline with one command; the same code is ready to be deployed
  online in phase 2 without rewrites.
- G5. A cheap/strong routing policy whose threshold is chosen from a measured quality/cost
  curve.

Non-goals

- Legal advice, contract review, or any domain outside the corpus.
- User accounts, multi-tenancy, uploading private documents (possible later, not in v1).
- Covering every EU regulation; the corpus stays small and deep.
- Fine-tuning in this project (that is flagship C; its model may later plug in as the local
  cheap tier).
- An online live demo in phase 1.

Anti-goals (would make the project a failure even if it "works")

- An answer that cites a provision that does not say what the answer claims.
- A confident verdict on a system the agent did not have enough facts to classify.
- Numbers in the README that cannot be reproduced from the repository.
- Any cost in phase 1, or any setup that could start charging without the author noticing
  (no card on file, no paid tier, no auto-upgrade).
- Any client, employer or proprietary material in the repository or its history.

## 4. Corpus

Official texts only, in Italian and English, with an explicit as-of date:

- Regulation (EU) 2024/1689 (AI Act), including annexes and recitals;
- Regulation (EU) 2016/679 (GDPR);
- Directive (EU) 2022/2555 (NIS2);
- the Italian law on artificial intelligence (Legge 23 settembre 2025, n. 132 — builder to
  confirm the exact citation and source URL on Normattiva before ingesting).

Sources: EUR-Lex for EU acts (reuse allowed under the EU reuse policy, with attribution);
Normattiva / Gazzetta Ufficiale for the Italian law. Recitals are indexed but marked as
non-binding, and answers must say when they rely on a recital.

Versions: the corpus is a snapshot with a date shown in the UI. If an amendment is adopted
during the project (for example changes to AI Act timelines), it is ingested as a new version
and the assistant can say which version an answer refers to.

Boundaries (builder's call, recorded here):

- Citations always point to the authentic Official Journal acts. The in-force wording of
  articles and annexes is parsed from the EUR-Lex consolidated text, because applying amending
  instructions ourselves is error-prone; every consolidated fragment carries a marker naming
  the authentic act it comes from (for example `▼B` = Regulation 2024/1689, `▼M1` =
  Regulation 2026/1744), and each provision records those acts. Recitals, which consolidated
  texts omit, come from the Official Journal texts of the base act and of each amending act.
  Each new consolidated version is ingested as a new version.
- The Digital Omnibus on AI was adopted as Regulation (EU) 2026/1744 (OJ 24.7.2026, checked
  on 2026-12-02); the first corpus snapshot is the consolidated AI Act of 2026-07-27.
- Proposals not yet adopted are not ingested as law; the assistant may mention that a proposal
  exists only through a short, dated note maintained in the repository.
- Texts are fetched from the Publications Office's Cellar API, which is meant for machine
  access; the EUR-Lex website itself is not scraped.
- Commission guidelines (AI system definition, prohibited practices, and the high-risk
  classification guidelines if published) are added in milestone 2 as a separate, labelled
  "guidance, not binding" source, because the classification logic leans on them. This adds a
  PDF ingestion path for those documents only.

## 5. Approaches considered

| Approach | What it is | Trade-off | Decision |
|---|---|---|---|
| A. LangGraph + own retrieval on Postgres | Assessment as a LangGraph graph with checkpoints and an interrupt for human approval; hybrid search (pgvector + full-text) and a local cross-encoder reranker written in the project; routing through LiteLLM; local model via llama.cpp/Ollama (OpenAI-compatible API) | More code, but every choice is visible and measurable, runs free on a laptop and moves to the cloud unchanged; LangGraph is named in target postings | **Chosen** |
| B. Same retrieval, hand-written orchestration (state machine or Pydantic AI) | Fewer dependencies | Re-implements checkpoints and human-in-the-loop that LangGraph provides; loses a framework recruiters look for. Kept as a later comparison POC ("LangGraph vs hand-written loop") | Rejected for v1 |
| C. Managed Google services (Vertex AI Search / RAG Engine, Agent Builder) | Fastest to put online | Hides exactly the engineering the project must show (retrieval, reranking, routing, measurements), has no local mode and is not free | Rejected |

Chosen by the author in conversation: approach A, the regulation domain, mode 2 (guided
assessment) on top of Q&A, and the zero-cost phase 1 with deployment in section 8.

## 6. How it works (decided parts)

Ingestion

- Parse the official HTML/XML (not PDF) so structure is reliable.
- Split along legal structure: article → paragraph → point; annexes by section; recitals
  separately. Each chunk keeps its identifiers (act, article, paragraph, point, language,
  version) and its outgoing cross-references.
- Contextual retrieval: each chunk is prefixed with a short generated context (which act,
  which chapter, what the provision is about) before embedding; the effect is measured, not
  assumed. Contexts are generated once with the local model and committed, so rebuilding the
  index costs nothing.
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

## 7. Models and routing

- Local (default): open-weight models served by llama.cpp or Ollama on the author's own
  machine (AMD GPU/APU via Vulkan is the reference); embeddings and reranker local.
- Hosted (optional): models reached through LiteLLM, provider-agnostic, on free tiers only.
  Before a provider is used, its free-tier limits and data-use terms are checked on its own
  pages and recorded in the repository with the date. Free tiers may use inputs for training,
  so only public corpus text and the project's own test questions are sent there; in local
  mode a user's questions never leave the machine.
- Routing: a cheap tier handles classification, query rewriting and simple factual questions;
  a strong tier handles synthesis, multi-hop questions and the assessment verdict. The
  threshold is set from a measured curve of quality vs share of traffic sent to the cheap tier.
- What the tiers are (builder's call, recorded here): the cheap tier is always a small local
  model. The strong tier is a larger local model in "local only" mode, or a free-tier hosted
  model in "hybrid" mode. If no free tier fits (limits too low, terms unacceptable), the
  project runs local-only and says so. Phase 2 may add paid hosted tiers.
- Cost per request: every request records tokens per model. The README shows the measured
  cost (zero in phase 1) next to an estimated cost at the providers' public list prices, with
  the date of those prices, so the routing trade-off stays meaningful. Latency is measured on
  the reference machine, whose specs are stated.

## 8. Deployment

Phase 1 (now, zero cost)

- Local: runs without Docker. Postgres 17 + pgvector is embedded through the `pgembed` wheel
  (no system install); API, UI, local model server (Ollama) and tracing start natively. A
  `docker compose` file is provided as an alternative where Docker is available, but the
  author's reference machine does not use it. Works offline once models and corpus are
  downloaded.
- CI on GitHub Actions (free standard runners for public repositories; to be confirmed on
  GitHub's pages before relying on it).
- Showcase on GitHub Pages: a static page built from the repository with the evaluation
  report, the routing curve, and recorded example sessions (Q&A and a full assessment with
  its confirmation step) including their traces. Nothing on it calls a model.
- A 2-minute video recorded on the local setup.

Phase 2 (later, separate decision; kept here as the design to start from)

- Online demo: GCP Cloud Run or another host, a serverless Postgres with pgvector, Langfuse
  Cloud (EU region), hosted models. Possibly a cost dashboard.
- Abuse and cost protection: per-visitor rate limit and hard daily and monthly spend caps;
  when a cap is hit the demo says so instead of failing silently.
- Demo data: the author is the data controller and the demo shows a short privacy notice,
  which also covers the IP addresses used for rate limiting. By default the raw text of
  visitors' questions is not stored; traces keep metrics, routing and retrieved provision ids.
  Visitors can opt in to share a conversation for evaluation; opted-in traces are scrubbed of
  personal data and kept for a limited period stated in the notice.
- Prices and free-tier limits are checked on the providers' pages before any account is opened.

## 9. Evaluation

Test sets (written and committed before any tuning, kept out of prompts and examples)

- Q&A golden set: at least 200 questions, Italian and English, with the expected provisions
  and a reference answer. Includes multi-hop questions (cross-references, exceptions), and
  unanswerable questions to measure abstention.
- Assessment set: 60–100 short system descriptions with the expected AI Act category, role
  and key obligations; some deliberately missing a decisive fact, to test that the agent asks.
- Part of each set is written by hand by the author; the rest is generated with a
  writer + blind-judge pipeline (local or free-tier models) and reviewed.
- Amended 2026-12-02 (`docs/superpowers/specs/2026-12-02-synthetic-golden-set-design.md`): the project is a demo, so the Q&A golden set is
  fully synthetic: questions, reference answers and unanswerable items are written and
  judged by local models and approved automatically, with no hand-written items and no
  human review. Every result built on it says so.

Metrics

- Retrieval: recall@k, MRR on the expected provisions.
- Answers: faithfulness, citation correctness, abstention correctness.
- Assessment: category accuracy, role accuracy, obligation recall, rate of correct clarifying
  questions, rate of unwarranted verdicts.
- Trajectory: steps, tool errors, tokens, cost and latency per task (p50/p95 per stage).

Judge validation (deferred by the 2026-12-02 amendment: no author labels for now): the LLM judge (local model, or a free-tier model if a local one does not
reach acceptable agreement) is checked against about 80–100 labels written by the author
(agreement reported, e.g. Cohen's kappa); only a validated judge is used for gates.

Three levels: a fast subset on every pull request as a regression gate; the full suite run on
the author's machine on demand; sessions reviewed by the author (and, in phase 2, opted-in
demo traces) turned into new test cases.

CI and labels (builder's call, recorded here): GitHub runners cannot run the local model, so
the pull-request gate uses deterministic checks (retrieval recall@k on the golden set,
citation existence, schema checks) plus replayed recorded model outputs. Recorded outputs are
regenerated whenever a prompt or model changes, and CI fails if they are older than the prompt
they belong to. LLM-judged metrics run in the full suite. Until the judge is validated, gates
use only deterministic metrics. Ground truth for the assessment set favours cases the texts
settle clearly (Annex III entries, examples given in official guidance); borderline cases are
kept but marked "contested" and reported separately rather than scored as right or wrong.

Ablations reported in the README: dense vs hybrid vs hybrid + rerank vs + contextual retrieval
vs long context; local small vs local large vs hosted (where available) vs routed; with and
without the citation check.

## 10. Observability and security

- Every request traced (OpenTelemetry → self-hosted Langfuse): stages, tokens, cost,
  latency, model used, routing decision, retrieved provisions.
  Deferred (2026-12-02): Langfuse needs Docker, which the author's machine does not have;
  it will be added later and shown on a machine with Docker. Until then the repository
  has no tracing components.
- Inputs treated as untrusted: user text cannot change tool permissions; tools are read-only
  over the corpus; no tool can reach the network except the configured model endpoints.
- A red-team pass (prompt injection, requests outside scope, attempts to get legal advice
  without the notice) with its attack-success rate before and after defences.

## 11. Repository and naming

- The repository has been renamed to `ai-act-navigator`; its history is kept.
- The third-party PDF `documents/Rapporto-Annuale-2024.pdf` is removed from the files and from
  the git history before the repository is promoted; this rewrites history and needs a force
  push, done only with the author's explicit OK.
- The existing FastAPI skeleton and the chunk types are kept where they fit; empty routes are
  replaced.
- README follows the portfolio template: problem, showcase, architecture, decisions and
  trade-offs, local vs hosted, evaluation, failure modes, cost and latency, observability,
  security, how to run, use of coding agents, next steps (including phase 2).

## 12. Milestones

Planning assumption: 10–12 hours a week, no fixed deadline; each step ends in something that
runs and is measured.

1. Retrieval and Q&A, in three steps:
   1a. Ingestion of the AI Act (IT + EN), hybrid retrieval with reranking, the retrieval part
       of the golden set, eval harness, CI gate on retrieval metrics.
   1b. Q&A with citations, citation check and abstention; rest of the golden set; answer
       metrics. (Langfuse and the full `docker compose` stack: deferred, see section 10.)
   1c. GDPR, NIS2 and the Italian AI law ingested; golden set extended to them.
2. Guided assessment (LangGraph, checkpoints, human confirmation), assessment test set,
   Commission guidelines as non-binding source, judge validation against the author's labels.
3. Cheap/strong routing with tokens, estimated cost and latency per request; MCP tool server.
4. Red-team pass; static showcase on GitHub Pages; deployment configuration for phase 2
   written and documented but not run.
5. README write-up, 2-minute video, LinkedIn post with the results table.

Phase 2 (not scheduled): online demo as in section 8.

## 13. Left to the builder

- Exact local models, embedding model and reranker, chosen with a small benchmark on the
  reference machine and recorded in the README.
- Whether a free hosted tier is used, and which, after checking limits and terms.
- Chunk sizes, fusion parameters, number of passages, prompt wording.
- The frontend framework details within TypeScript + React.
- Test layout and CI details (GitHub Actions expected).
