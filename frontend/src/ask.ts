// Client for POST /v1/ask (Server-Sent Events) and pure helpers for the Ask view.
import { ApiError, type Hit, type Lang } from "./api";
import type { Diagnostic, LlmCall } from "./trace";

export type Reason = "answered" | "low_relevance" | "no_relevant_source" | "model" | "citation_check";
export type Coverage = "full" | "partial" | "none";
export type Stage = "rerank" | "expand" | "grade" | "generate";

export interface Grade {
  relevant: number[] | null; // null: the grader's reply could not be read
  coverage: Coverage | null;
  missing?: string | null;
}

export interface Citation {
  n: number;
  chunk_id: string;
  provision_id: string;
  label: string;
  heading: string;
  text: string;
  binding: boolean;
  relevance: number | null;
}

export interface AnswerResult {
  question: string;
  lang: Lang;
  answer: string;
  abstained: boolean;
  reason: Reason;
  citations: Citation[];
  passages: Hit[];
  retried: boolean;
  timings_ms: Record<string, number>;
  top_relevance: number | null;
  graded?: boolean;
  relevant?: number[] | null;
  coverage?: Coverage | null;
  missing?: string | null;
  marks_ms?: Record<string, number>; // first_candidates_ms, first_passages_ms, first_token_ms
  calls?: LlmCall[]; // one per answer-model call
  diagnostics?: Diagnostic[]; // problems and notable events, problems first
  faults?: string[]; // demo faults provoked for this answer
}

export type AskEvent =
  | { event: "candidates"; data: { hits: Hit[] } } // provisional: fused order, before the rerank
  | { event: "stage"; data: { stage: Stage; t_ms: number } }
  | { event: "passages"; data: { hits: Hit[] } }
  | { event: "token"; data: { text: string } }
  | { event: "graded"; data: Grade }
  | { event: "retry"; data: { problems: string[] } }
  | { event: "final"; data: AnswerResult }
  | { event: "error"; data: { detail: string } };

export interface SSEEvent {
  event: string;
  data: unknown;
}

/** Complete events in `buffer`, and the unfinished tail to keep for the next read. */
export function parseSSE(buffer: string): { events: SSEEvent[]; rest: string } {
  const blocks = buffer.replace(/\r\n/g, "\n").split("\n\n");
  const rest = blocks.pop() ?? "";
  const events: SSEEvent[] = [];
  for (const block of blocks) {
    let event = "message";
    const data: string[] = [];
    for (const line of block.split("\n")) {
      if (line.startsWith("event:")) event = line.slice(6).trim();
      else if (line.startsWith("data:")) data.push(line.slice(5).replace(/^ /, ""));
    }
    if (data.length) events.push({ event, data: JSON.parse(data.join("\n")) });
  }
  return { events, rest };
}

export type Piece = { text: string } | { cite: number };

/** "A [1][3]. B [1, 2]." -> text and citation pieces, one chip per cited number. */
export function splitCitations(text: string): Piece[] {
  const pieces: Piece[] = [];
  const pattern = /\[(\d+(?:\s*,\s*\d+)*)\]/g;
  let last = 0;
  for (const match of text.matchAll(pattern)) {
    if (match.index > last) pieces.push({ text: text.slice(last, match.index) });
    for (const n of match[1].split(",")) pieces.push({ cite: Number(n.trim()) });
    last = match.index + match[0].length;
  }
  if (last < text.length) pieces.push({ text: text.slice(last) });
  return pieces;
}

export function reasonText(reason: Reason): string {
  switch (reason) {
    case "low_relevance":
      return "None of the retrieved provisions is relevant enough to this question.";
    case "no_relevant_source":
      return "A check of the retrieved provisions found none that answers this question.";
    case "model":
      return "The model found no answer in the retrieved passages.";
    case "citation_check":
      return "The answer failed the citation check twice, so it is not shown.";
    default:
      return "";
  }
}

/** The step the answer is at, for the status line ("… 4.2 s"). */
export function stageText(stage: Stage | null): string {
  switch (stage) {
    case "rerank":
      return "Re-ranking the passages";
    case "expand":
      return "Following cross-references";
    case "grade":
      return "Checking the sources";
    case "generate":
      return "Writing the answer";
    default:
      return "Finding the relevant provisions";
  }
}

export function partialText(missing: string | null | undefined): string {
  return missing
    ? `Partial answer: the provisions do not say ${missing.replace(/\.$/, "")}.`
    : "Partial answer: the provisions cover only part of the question.";
}

/** Milliseconds per phase: retrieval (search), the source check (grade), writing (generate). */
export function splitTimings(t: Record<string, number>): { search: number; check: number; answer: number } {
  let search = 0;
  let check = 0;
  let answer = 0;
  for (const [key, ms] of Object.entries(t)) {
    if (key.startsWith("generate")) answer += ms;
    else if (key === "grade") check += ms;
    else search += ms;
  }
  return { search, check, answer };
}

/** The partial-answer note, or null. Only the "partial" mode names what is missing; the
 * "filter" mode records the coverage for the metrics but shows no note. */
export function partialNote(
  r: Pick<AnswerResult, "abstained" | "coverage" | "missing">,
): string | null {
  return !r.abstained && r.coverage === "partial" && r.missing ? partialText(r.missing) : null;
}

export const STREAM_INTERRUPTED =
  "The answer stream was interrupted before it finished. Ask again.";

export async function ask(
  body: { question: string; lang: Lang; faults?: string[] },
  onEvent: (event: AskEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  let response: Response;
  try {
    response = await fetch("/v1/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError(null, null);
  }
  if (!response.ok || !response.body) {
    let detail: unknown = null;
    try {
      detail = await response.json();
    } catch {
      // empty or non-JSON body, e.g. the dev proxy when the API is down
    }
    throw new ApiError(response.status, detail);
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let ended = false; // a final or error event arrived
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    const parsed = parseSSE(buffer + value);
    buffer = parsed.rest;
    for (const e of parsed.events) {
      if (e.event === "final" || e.event === "error") ended = true;
      onEvent(e as AskEvent);
    }
  }
  // e.g. the API restarted mid-answer: without this the view would wait forever
  if (!ended) throw new Error(STREAM_INTERRUPTED);
}
