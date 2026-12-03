// Pure helpers for the search explorer; components stay thin.
import type { Hit, Mode } from "./api";

export const API_HINT =
  "API not reachable. Start it from backend/ with: uv run uvicorn navigator.api.main:app";

export function canSearch(q: string): boolean {
  const length = q.trim().length;
  return length >= 1 && length <= 1000;
}

export function describeError(status: number | null, body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (status === null || (status >= 500 && detail === undefined)) return API_HINT;
  if (typeof detail === "string") return detail;
  if (status === 422 && Array.isArray(detail) && detail.length > 0) {
    return `Invalid request: ${(detail[0] as { msg?: string }).msg ?? "unknown"}`;
  }
  return `HTTP ${status}`;
}

/** chunk_id -> rank in `other`, for the chunks of `hits` that `other` also returned. */
export function otherRanks(hits: Hit[], other: Hit[]): Map<string, number> {
  const ranks = new Map(other.map((h) => [h.chunk_id, h.rank]));
  return new Map(
    hits.filter((h) => ranks.has(h.chunk_id)).map((h) => [h.chunk_id, ranks.get(h.chunk_id)!]),
  );
}

export function totalMs(timings: Record<string, number>): number {
  return Object.values(timings).reduce((sum, ms) => sum + ms, 0);
}

/** Ids for requests; a response whose id is no longer the latest is stale and dropped. */
export function createLatest(): { next(): number; isLatest(id: number): boolean } {
  let latest = 0;
  return {
    next: () => ++latest,
    isLatest: (id) => id === latest,
  };
}

export function formatRelevance(r: number | null): string {
  return r === null ? "—" : `${Math.round(r * 100)} %`;
}

export function formatCosine(c: number | null): string {
  return c === null ? "—" : c.toFixed(3);
}

/** What is sent: hybrid_rerank always has relevance (the rerank score), whatever is stored. */
export function sendsRelevance(s: { mode: Mode; relevance: boolean }): boolean {
  return s.mode === "hybrid_rerank" || s.relevance;
}

/** The Results field: typed text -> 1..50, or `fallback` while it is empty or not a number. */
export function parseK(raw: string, fallback: number): number {
  const n = Number.parseInt(raw, 10);
  return Number.isNaN(n) ? fallback : Math.min(50, Math.max(1, n));
}
