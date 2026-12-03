import { describe, expect, it } from "vitest";
import type { Hit } from "./api";
import {
  API_HINT,
  canSearch,
  createLatest,
  describeError,
  formatCosine,
  formatRelevance,
  otherRanks,
  parseK,
  sendsRelevance,
  totalMs,
} from "./logic";

const hit = (chunk_id: string, rank: number): Hit => ({
  chunk_id,
  provision_id: chunk_id.split("#")[0],
  heading: "h",
  text: "t",
  score: 1 / rank,
  rank,
  relevance: null,
  cosine: null,
});

describe("canSearch", () => {
  it("rejects blank and overlong questions", () => {
    expect(canSearch("")).toBe(false);
    expect(canSearch("   ")).toBe(false);
    expect(canSearch("a".repeat(1001))).toBe(false);
  });
  it("accepts a normal question", () => {
    expect(canSearch("FRIA")).toBe(true);
  });
});

describe("describeError", () => {
  it("points to the API when it is not reachable", () => {
    expect(describeError(null, null)).toBe(API_HINT);
    expect(describeError(502, null)).toBe(API_HINT);
    expect(describeError(500, null)).toBe(API_HINT);
  });
  it("shows the API's own message for a missing index", () => {
    const detail = "Index 'e5-base+ctx' has no embeddings. Build it with: uv run navigator index build";
    expect(describeError(409, { detail })).toBe(detail);
  });
  it("summarises validation errors", () => {
    const body = { detail: [{ msg: "Input should be 'en' or 'it'" }] };
    expect(describeError(422, body)).toBe("Invalid request: Input should be 'en' or 'it'");
  });
  it("falls back to the status code", () => {
    expect(describeError(418, {})).toBe("HTTP 418");
  });
});

describe("otherRanks", () => {
  it("maps shared chunks to their rank in the other column", () => {
    const a = hit("aia/art_5#en", 1);
    const b = hit("aia/art_27#en", 2);
    const ranks = otherRanks([a, b], [hit("aia/art_27#en", 1), hit("aia/art_3#en", 2)]);
    expect(ranks.get(b.chunk_id)).toBe(1);
    expect(ranks.has(a.chunk_id)).toBe(false);
  });
});

describe("totalMs", () => {
  it("sums the timings", () => {
    expect(totalMs({ embed: 40, dense: 4.6 })).toBeCloseTo(44.6);
    expect(totalMs({})).toBe(0);
  });
});

describe("createLatest", () => {
  it("only the last id is current", () => {
    const g = createLatest();
    const a = g.next();
    const b = g.next();
    expect(g.isLatest(a)).toBe(false);
    expect(g.isLatest(b)).toBe(true);
  });
});

describe("formatting", () => {
  it("shows relevance as a whole percentage, or a dash when absent", () => {
    expect(formatRelevance(0.993)).toBe("99 %");
    expect(formatRelevance(0)).toBe("0 %");
    expect(formatRelevance(null)).toBe("—");
  });
  it("shows cosine with 3 decimals, or a dash when absent", () => {
    expect(formatCosine(0.86234)).toBe("0.862");
    expect(formatCosine(null)).toBe("—");
  });
});

describe("sendsRelevance", () => {
  it("is always on in hybrid_rerank, whatever the stored choice", () => {
    expect(sendsRelevance({ mode: "hybrid_rerank", relevance: false })).toBe(true);
  });
  it("follows the choice in the other modes", () => {
    expect(sendsRelevance({ mode: "dense", relevance: false })).toBe(false);
    expect(sendsRelevance({ mode: "dense", relevance: true })).toBe(true);
  });
});

describe("parseK", () => {
  it("keeps typed numbers within 1..50", () => {
    expect(parseK("20", 8)).toBe(20);
    expect(parseK("120", 8)).toBe(50);
    expect(parseK("0", 8)).toBe(1);
  });
  it("falls back while the field is empty or not a number", () => {
    expect(parseK("", 8)).toBe(8);
    expect(parseK("abc", 8)).toBe(8);
  });
});
