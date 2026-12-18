// The live view of one answer while it runs: the LangGraph nodes and the steps inside them,
// built from the /v1/ask events. Pure: LiveProgress.tsx only renders this state.
//
// Times: `t_ms` in `node` and `stage` events is the server's clock (ms since the answer
// started). Finished steps show server durations. The step still running ticks on the
// browser clock, mapped to the server's through `offset`; nothing is predicted.
import type { AskEvent, NodeStatus } from "./ask";
import { formatRelevance } from "./logic";
import { formatMs } from "./trace";

export type RunState = "running" | "done" | "error";

/** One run of a LangGraph node; `generate` and `check` run twice when a draft is rewritten. */
export interface NodeRun {
  node: string;
  startMs: number; // server clock
  endMs: number | null;
  state: RunState;
}

export interface LiveStep {
  stage: string;
  run: number; // index in `nodes` of the run it belongs to; -1 without node events
  attempt: number; // 1, or 2 for the rewrite
  startMs: number;
  endMs: number | null;
  state: RunState;
  detail: Record<string, unknown>;
  chunks: number; // `token` events received during this step (write only)
}

export interface LiveState {
  sentAt: number; // browser clock (performance.now()) when the question was sent
  offset: number | null; // browser clock minus server clock, from the least delayed event
  nodes: NodeRun[];
  steps: LiveStep[];
  passages: { count: number; best: number | null } | null;
  graded: { relevant: number[] | null; coverage: string | null } | null;
  retry: string[] | null;
  finished: boolean; // `final` arrived
  error: string | null;
}

export function startLive(sentAt: number): LiveState {
  return {
    sentAt,
    offset: null,
    nodes: [],
    steps: [],
    passages: null,
    graded: null,
    retry: null,
    finished: false,
    error: null,
  };
}

/** The state after one event, received at `at` on the browser clock. */
export function reduceLive(s: LiveState, e: AskEvent, at: number): LiveState {
  switch (e.event) {
    case "node":
      return onNode(withOffset(s, e.data.t_ms, at), e.data.node, e.data.status, e.data.t_ms);
    case "stage":
      return onStage(withOffset(s, e.data.t_ms, at), e.data.stage, e.data.t_ms, e.data.detail ?? {});
    case "passages": {
      const scores = e.data.hits.map((h) => h.relevance).filter((r): r is number => r !== null);
      return { ...s, passages: { count: e.data.hits.length, best: scores.length ? Math.max(...scores) : null } };
    }
    case "graded":
      return { ...s, graded: { relevant: e.data.relevant, coverage: e.data.coverage } };
    case "token": {
      const i = s.steps.length - 1;
      if (i < 0 || s.steps[i].stage !== "write" || s.steps[i].state !== "running") return s;
      return { ...s, steps: replace(s.steps, i, { ...s.steps[i], chunks: s.steps[i].chunks + 1 }) };
    }
    case "retry":
      return { ...s, retry: e.data.problems };
    case "final":
      return close({ ...s, finished: true }, lastEnd(s), "done");
    case "error":
      return close({ ...s, error: e.data.detail }, s.offset === null ? null : at - s.offset, "error");
    default:
      return s;
  }
}

function withOffset(s: LiveState, tMs: number, at: number): LiveState {
  const offset = at - tMs;
  return s.offset === null || offset < s.offset ? { ...s, offset } : s;
}

function replace<T>(items: T[], i: number, item: T): T[] {
  return items.map((x, j) => (j === i ? item : x));
}

function lastIndex<T>(items: T[], test: (x: T) => boolean): number {
  for (let i = items.length - 1; i >= 0; i--) if (test(items[i])) return i;
  return -1;
}

function onNode(s: LiveState, node: string, status: NodeStatus, tMs: number): LiveState {
  if (status === "start") {
    return { ...s, nodes: [...s.nodes, { node, startMs: tMs, endMs: null, state: "running" }] };
  }
  const run = lastIndex(s.nodes, (r) => r.node === node && r.state === "running");
  if (run === -1) return s;
  const state: RunState = status === "error" ? "error" : "done";
  return {
    ...s,
    nodes: replace(s.nodes, run, { ...s.nodes[run], endMs: tMs, state }),
    steps: s.steps.map((x) => (x.run === run && x.state === "running" ? { ...x, endMs: tMs, state } : x)),
  };
}

function onStage(s: LiveState, stage: string, tMs: number, detail: Record<string, unknown>): LiveState {
  // A step ends where the next one starts, or where its node ends.
  const steps = s.steps.map((x) => (x.state === "running" ? { ...x, endMs: tMs, state: "done" as const } : x));
  const drafts = steps.filter((x) => x.stage === "generate").length + (stage === "generate" ? 1 : 0);
  const run = lastIndex(s.nodes, (r) => r.state === "running");
  const step: LiveStep = {
    stage,
    run,
    attempt: Math.max(1, drafts),
    startMs: tMs,
    endMs: null,
    state: "running",
    detail,
    chunks: 0,
  };
  return { ...s, steps: [...steps, step] };
}

/** Anything still running ends at `endMs` (null: unknown, e.g. the connection dropped). */
function close(s: LiveState, endMs: number | null, state: RunState): LiveState {
  const end = <T extends { endMs: number | null; state: RunState }>(x: T): T =>
    x.state === "running" ? { ...x, endMs, state } : x;
  return { ...s, nodes: s.nodes.map(end), steps: s.steps.map(end) };
}

function lastEnd(s: LiveState): number | null {
  const ends = [...s.nodes, ...s.steps].map((x) => x.endMs).filter((x): x is number => x !== null);
  return ends.length ? Math.max(...ends) : null;
}

/** Milliseconds a node run or step took, or has taken so far at `now` (browser clock). */
export function elapsedMs(
  item: { startMs: number; endMs: number | null; state: RunState },
  s: LiveState,
  now: number,
): number | null {
  if (item.endMs !== null) return Math.max(0, item.endMs - item.startMs);
  if (item.state !== "running" || s.offset === null) return null;
  return Math.max(0, now - s.offset - item.startMs);
}

/** Total time: the server's once the answer is over (done or failed), the browser's while
 * it runs. */
export function totalMs(s: LiveState, now: number): number | null {
  if (s.finished || s.error !== null) return lastEnd(s);
  return Math.max(0, now - s.sentAt);
}

export function currentStep(s: LiveState): LiveStep | null {
  const last = s.steps[s.steps.length - 1];
  return last && last.state === "running" ? last : null;
}

export function currentRun(s: LiveState): NodeRun | null {
  const i = lastIndex(s.nodes, (r) => r.state === "running");
  return i === -1 ? null : s.nodes[i];
}

// The graph strip -----------------------------------------------------------------------

export const GRAPH_ORDER = ["retrieve", "grade", "generate", "check", "finalize"];

export const NODE_NOTES: Record<string, string> = {
  retrieve: "search + rerank",
  grade: "source check",
  generate: "LLM writes a cited draft",
  check: "every [n] shown?",
  finalize: "answer or abstain",
};

export type GraphState = "pending" | "running" | "done" | "error" | "skipped";

export interface GraphNode {
  node: string;
  state: GraphState;
  runs: NodeRun[];
}

/** The nodes of the answer graph with what happened to each. `grade` (off by default) is
 * listed only when it ran; nodes that never ran are "skipped" once the answer is over. */
export function graphNodes(s: LiveState): GraphNode[] {
  const seen = s.nodes.map((r) => r.node);
  const names = [
    ...GRAPH_ORDER.filter((n) => n !== "grade" || seen.includes(n)),
    ...seen.filter((n, i) => !GRAPH_ORDER.includes(n) && seen.indexOf(n) === i),
  ];
  const over = s.finished || s.error !== null;
  return names.map((node) => {
    const runs = s.nodes.filter((r) => r.node === node);
    let state: GraphState;
    if (runs.some((r) => r.state === "error")) state = "error";
    else if (runs.some((r) => r.state === "running")) state = "running";
    else if (runs.length) state = "done";
    else state = over ? "skipped" : "pending";
    return { node, state, runs };
  });
}

/** The citation check sent a draft back: `generate` ran twice. */
export function rewrote(s: LiveState): boolean {
  return s.nodes.filter((r) => r.node === "generate").length > 1;
}

/** The path LangGraph took, node by node, with each run's time: "retrieve 5.2 s → …". */
export function pathText(s: LiveState): string {
  return s.nodes
    .map((r) => (r.endMs === null ? r.node : `${r.node} ${formatMs(r.endMs - r.startMs)}`))
    .join(" → ");
}

// Step texts ----------------------------------------------------------------------------

export interface StepText {
  title: string;
  explain: string; // what happens inside, in one plain sentence
}

const TEXTS: Record<string, StepText> = {
  search: {
    title: "Search by meaning and by words",
    explain:
      "The question becomes a vector matched by meaning (pgvector) and is also matched by its words (Postgres full-text search); the two rankings are merged with reciprocal rank fusion.",
  },
  rerank: {
    title: "Rerank with a cross-encoder",
    explain:
      "A cross-encoder reads the question together with each candidate and scores how well it answers it: slower than search, much more precise. It runs on the CPU.",
  },
  expand: {
    title: "Follow cross-references",
    explain:
      "Provisions often point to others (“referred to in Article 6”): the provisions the top passages refer to are fetched and placed right after them.",
  },
  grade: {
    title: "Check which passages help",
    explain: "The model is asked which passages actually help answer the question, before any answer is written.",
  },
  generate: {
    title: "Build the prompt",
    explain:
      "The passages are numbered and put into one prompt with the rules: answer only from them, cite every claim as [n], or reply NO_ANSWER.",
  },
  load: {
    title: "Load the model, then read the prompt",
    explain:
      "The model was not in memory, so Ollama loads its weights first and then reads the prompt; the stream does not show where loading ends, so this is one step.",
  },
  prefill: {
    title: "The model reads the prompt",
    explain:
      "Before it can write its first word the model reads the whole prompt (rules, passages, question); nothing is streamed until it has.",
  },
  write: {
    title: "The model writes the answer",
    explain:
      "The answer arrives piece by piece and is shown as it comes. Thinking mode is off on purpose: with it on, the model was about 4x slower.",
  },
  check: {
    title: "Check the citations",
    explain: "Every [n] in the draft must point to a passage the model was shown; a draft that fails goes back for one rewrite.",
  },
};

export function stepText(step: LiveStep): StepText {
  const base = TEXTS[step.stage] ?? { title: step.stage, explain: "" };
  if (step.attempt < 2) return base;
  if (step.stage === "generate") {
    return {
      title: "Build the rewrite prompt",
      explain: "The problems found in the rejected draft are added to the prompt, and the model is asked once more.",
    };
  }
  if (step.stage === "write") return { ...base, title: "The model rewrites the answer" };
  if (step.stage === "check") return { ...base, title: "Check the rewritten citations" };
  return base;
}

const num = (v: unknown): number | null => (typeof v === "number" ? v : null);
const str = (v: unknown): string | null => (typeof v === "string" ? v : null);
const nums = (v: unknown): number[] => (Array.isArray(v) ? v.filter((x): x is number => typeof x === "number") : []);
const plural = (n: number, one: string, many = `${one}s`) => `${n.toLocaleString("en-US")} ${n === 1 ? one : many}`;

/** What is known about a step, from its event and the events after it. Never estimated. */
export function stepFacts(step: LiveStep, s: LiveState): string[] {
  const d = step.detail;
  const facts: string[] = [];
  switch (step.stage) {
    case "search": {
      const candidates = num(d.candidates);
      if (candidates !== null) facts.push(`top ${candidates} from each search`);
      if (d.mode === "hybrid") facts.push("no rerank: fused order");
      break;
    }
    case "rerank": {
      const candidates = num(d.candidates);
      if (candidates !== null) facts.push(`${plural(candidates, "candidate")} scored`);
      const reranker = str(d.reranker);
      if (reranker) facts.push(reranker);
      if (s.passages?.best != null && step.state !== "running") facts.push(`best relevance ${formatRelevance(s.passages.best)}`);
      break;
    }
    case "expand": {
      const refs = num(d.references);
      const top = num(d.top);
      if (refs !== null && top !== null) {
        facts.push(refs === 0 ? `no references in the top ${top}` : `${plural(refs, "reference")} in the top ${top}`);
      }
      break;
    }
    case "grade": {
      const passages = num(d.passages);
      if (passages !== null) facts.push(plural(passages, "passage"));
      if (s.graded?.relevant) facts.push(`kept ${s.graded.relevant.map((n) => `[${n}]`).join(" ") || "none"}`);
      if (s.graded?.coverage) facts.push(`coverage ${s.graded.coverage}`);
      break;
    }
    case "generate": {
      const passages = num(d.passages);
      const chars = num(d.prompt_chars);
      if (passages !== null) facts.push(plural(passages, "passage"));
      if (chars !== null) facts.push(`prompt ${plural(chars, "character")}`);
      if (step.attempt > 1 && s.retry?.length) facts.push(`rejected: ${s.retry.join("; ")}`);
      break;
    }
    case "load": {
      const model = str(d.model);
      if (model) facts.push(model);
      facts.push("not in memory");
      break;
    }
    case "prefill": {
      const model = str(d.model);
      if (model) facts.push(model);
      if (d.loaded === true) facts.push("already in memory");
      else if (d.loaded === null) facts.push("memory state unknown");
      break;
    }
    case "write":
      facts.push(`${plural(step.chunks, "chunk")} streamed (≈ tokens)`);
      break;
    case "check": {
      const problems = Array.isArray(d.problems) ? d.problems.map(String) : [];
      const cited = nums(d.cited);
      const shown = num(d.shown);
      if (d.abstained === true) facts.push("the model replied NO_ANSWER");
      else if (cited.length) facts.push(`cited ${cited.map((n) => `[${n}]`).join(" ")}`);
      if (problems.length) facts.push(`rejected: ${problems.join("; ")}`);
      else if (d.abstained !== true && shown !== null) facts.push(`all among the ${shown} shown`);
      break;
    }
  }
  return facts;
}

/** The one-line summary once the answer is over. Its total is the server's time inside the
 * graph, which leaves out the request itself (the running clock counts from the click). */
export function summaryText(s: LiveState): string {
  const parts = [`${s.nodes.length ? pathText(s) : "no graph events"}`];
  const total = lastEnd(s);
  if (total !== null) parts.push(`${formatMs(total)} in the graph`);
  if (s.steps.some((x) => x.stage === "load")) parts.push("the model was loaded first");
  if (rewrote(s)) parts.push("one rewrite after the citation check");
  return parts.join(" · ");
}
