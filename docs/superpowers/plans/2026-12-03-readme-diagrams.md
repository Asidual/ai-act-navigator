# README Diagrams Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A "How it works" section in the README with two Mermaid diagrams and a screenshot
of the search explorer, readable by a recruiter in thirty seconds.

**Architecture:** Documentation only: `README.md` and one PNG in `docs/images/`.

**Tech Stack:** Markdown, Mermaid (GitHub rendering), Playwright (screenshot, scratchpad only).

**Spec:** `docs/superpowers/specs/2026-12-03-readme-diagrams-design.md`

## Global Constraints

- English; plain words first, technical name second.
- No numbers in the diagrams or new README text (project rule: README numbers come only from
  committed files in `eval/results/`).
- Solid = working today; dashed (`classDef next stroke-dasharray: 5 5`) = next milestones.
  No other hard-coded colours.
- Commit only with the author's OK (CLAUDE.md).

## Review Focus

- Mermaid syntax that GitHub rejects (parentheses or quotes inside node labels without
  quoting) → Task 1 Step 2 renders both diagrams with the Mermaid CLI.
- A planned part drawn as working → Task 1 Step 3 checks every solid node against the code.
- Dark theme readability → the only style is a dash pattern, no fill colours.

---

### Task 1: "How it works" section

**Files:**
- Modify: `README.md` (replace "Planned architecture"; update the status note)
- Create: `docs/images/search-explorer.png`

- [ ] **Step 1: Write** the section: diagram 1 (`flowchart LR`, two subgraphs "Prepared
  once" and "For every question", dashed nodes for LLM relevance check and cited answer or
  abstention), screenshot with alt text, two or three sentences; diagram 2
  (`flowchart TB`, writer → blind judge → frozen golden set → eval runs → results report →
  CI gate dashed), two or three sentences with a link to `eval/results/README.md`; legend
  line; a short "Next" list for the agent, MCP tools and routing as text. Status note
  points to `eval/results/` without numbers.
- [ ] **Step 2: Verify** both diagrams render: extract each block and run
  `npx -y @mermaid-js/mermaid-cli -i <file>.mmd -o <file>.svg` in the scratchpad.
  Expected: exit 0 for both.
- [ ] **Step 3: Verify** each solid node maps to existing code (`backend/navigator/...`,
  `frontend/`), each dashed node to a planned item in `docs/STATUS.md`.
- [ ] **Step 4: Screenshot** the explorer (API and UI running) after an English question,
  1440×900, into `docs/images/search-explorer.png`; look at it.
- [ ] **Step 5: Commit (author's OK)** — `docs: how-it-works diagrams and explorer screenshot`.
