// The trace of one answer: waterfall of the stages, LLM calls, diagnostics. Pure helpers.

export interface LlmCall {
  node: string; // generate, generate_2
  model: string | null;
  prompt_tokens: number | null; // as reported by the provider, never estimated
  completion_tokens: number | null;
  ms: number;
  first_token_ms: number | null;
  tokens_per_s: number | null;
  cold: boolean | null;
}

export type Severity = "problem" | "warning" | "info";

export interface Diagnostic {
  kind: string;
  severity: Severity;
  stage: string | null;
  message: string;
}

/** Stages in the order they run; anything unknown goes last, in its own order. */
export const STAGE_ORDER = [
  "embed",
  "dense",
  "lexical",
  "fuse",
  "rerank",
  "expand",
  "relevance",
  "cosine",
  "parent",
  "grade",
  "generate",
  "generate_2",
];

const LABELS: Record<string, string> = {
  embed: "Embed question",
  dense: "Dense search",
  lexical: "Lexical search",
  fuse: "Fusion (RRF)",
  rerank: "Rerank",
  expand: "Cross-ref expansion",
  relevance: "Relevance",
  cosine: "Cosine",
  parent: "Parent articles",
  grade: "Source check",
  generate: "Answer (LLM)",
  generate_2: "Rewrite (LLM)",
};

export function stageLabel(key: string): string {
  return LABELS[key] ?? key;
}

export interface Bar {
  key: string;
  label: string;
  startMs: number;
  ms: number;
  share: number; // of the total, 0-1
}

/** Sequential bars: each stage starts where the previous one ended. */
export function waterfall(timings: Record<string, number>): { bars: Bar[]; totalMs: number } {
  const rank = (k: string) => {
    const i = STAGE_ORDER.indexOf(k);
    return i === -1 ? STAGE_ORDER.length : i;
  };
  const keys = Object.keys(timings).sort((a, b) => rank(a) - rank(b));
  const totalMs = keys.reduce((sum, k) => sum + timings[k], 0);
  let start = 0;
  const bars = keys.map((key) => {
    const ms = timings[key];
    const bar = { key, label: stageLabel(key), startMs: start, ms, share: totalMs > 0 ? ms / totalMs : 0 };
    start += ms;
    return bar;
  });
  return { bars, totalMs };
}

export function formatMs(ms: number): string {
  if (ms < 1) return "<1 ms";
  if (ms < 1000) return `${Math.round(ms)} ms`;
  return `${(ms / 1000).toFixed(1)} s`;
}

export function formatCount(n: number | null): string {
  return n === null ? "—" : n.toLocaleString("en-US");
}

export const SEVERITY_TEXT: Record<Severity, string> = {
  problem: "Problem",
  warning: "Warning",
  info: "Note",
};

/** Problem / warning / note counts, for the trace header. */
export function countBySeverity(items: Diagnostic[]): Record<Severity, number> {
  const out: Record<Severity, number> = { problem: 0, warning: 0, info: 0 };
  for (const d of items) out[d.severity] += 1;
  return out;
}
