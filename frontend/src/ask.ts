// Client for POST /v1/ask (Server-Sent Events) and pure helpers for the Ask view.
import { ApiError, type Hit, type Lang } from "./api";

export type Reason = "answered" | "low_relevance" | "model" | "citation_check";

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
}

export type AskEvent =
  | { event: "passages"; data: { hits: Hit[] } }
  | { event: "token"; data: { text: string } }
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
    case "model":
      return "The model found no answer in the retrieved passages.";
    case "citation_check":
      return "The answer failed the citation check twice, so it is not shown.";
    default:
      return "";
  }
}

export const STREAM_INTERRUPTED =
  "The answer stream was interrupted before it finished. Ask again.";

export async function ask(
  body: { question: string; lang: Lang },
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
