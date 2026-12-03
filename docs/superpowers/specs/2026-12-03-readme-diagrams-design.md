# README diagrams — design (short)

Date: 2026-12-03 · Status: approved by the author

## Intent

The repository exists for job visibility. Its readers are recruiters, who give it about
thirty seconds. The README must show how the application works through diagrams, so a
recruiter sees what it does and that it is engineered with care (measured, honest about
what is built) without reading code.

## Goals

- A "How it works" section in the README that replaces the text-only "Planned
  architecture", built around two Mermaid diagrams:
  1. **From the law to the passages that answer a question.** Offline: official texts
     (EUR-Lex via the Cellar API, English and Italian) → split by legal structure, keeping
     cross-references → optional context line by a local LLM → embeddings and full-text
     index in Postgres + pgvector. Online: question → dense and lexical search → fusion →
     cross-encoder rerank → passages with a relevance %, shown in the web UI. Then, dashed
     as not built yet: LLM relevance check → cited answer, or abstention.
  2. **How quality is measured.** Local writer model → blind judge from another model
     family → frozen golden set (dev for tuning, test for reporting) → eval runs → results
     report → CI gate that fails a pull request on a recall/MRR drop (dashed until the
     baseline is committed).
- Every node in plain words a non-specialist can follow, with the technical name second
  (e.g. "Rerank: a second model re-orders the best candidates (cross-encoder)").
- One legend line: solid = working today, dashed = next milestones.
- Each diagram followed by two or three sentences saying why it matters (honest
  measurement, local and free, Italian + English).

## Non-goals

A designed SVG/PNG hero image (milestone 4, with the GitHub Pages showcase); diagrams of
the assessment agent, MCP tools or model routing (not built; they stay as text in
"What it will do"); an engineer-level architecture document.

## Anti-goals

- A diagram that presents planned parts as working.
- Numbers in the diagrams: the project rule says every number in a README comes from a
  committed file in `eval/results/`, so the diagrams carry no counts or scores; they link
  to the results instead.

## Constraints

- Mermaid in Markdown, rendered by GitHub, readable in light and dark themes (no hard-coded
  colours except one class for the dashed "next" style).
- Repository content in English.

## Approaches

| Approach | Trade-off | Verdict |
|---|---|---|
| Mermaid diagrams in the README | Rendered by GitHub, follows the theme, updated with a text diff at each milestone; standard Mermaid look | **Chosen by the author** |
| Designed SVG hero image + Mermaid in docs | Stronger first impression, but goes stale as milestones land; better at milestone 4 | Later |
| Diagrams in a separate `ARCHITECTURE.md` | Recruiters do not open it | Dropped |

## Builder's calls (Claude's proposals, open to correction)

- A screenshot of the search explorer under the first diagram (`docs/images/search-explorer.png`):
  a recruiter sees a working product, not only boxes. It shows only public EU text.
- The README status note ("no quality numbers yet") is out of date now that `dev` runs
  exist; it is updated to point to `eval/results/` without quoting numbers.
- Diagram direction left-to-right for the pipeline, top-to-bottom for the measurement
  loop, so neither needs horizontal scrolling on GitHub.
