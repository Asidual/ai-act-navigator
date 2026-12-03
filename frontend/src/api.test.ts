import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, search, type SearchParams } from "./api";

const params: SearchParams = {
  q: "Who must carry out a FRIA?",
  lang: "en",
  k: 8,
  mode: "dense",
  contextual: true,
  candidates: 20,
  relevance: true,
};

afterEach(() => vi.unstubAllGlobals());

describe("search", () => {
  it("sends every parameter", async () => {
    const fetchMock = vi.fn(async () => new Response(JSON.stringify({ hits: [], timings_ms: {} })));
    vi.stubGlobal("fetch", fetchMock);
    await search(params);
    const url = String((fetchMock.mock.calls[0] as unknown[])[0]);
    expect(url).toContain("/v1/search?");
    expect(url).toContain("contextual=true");
    expect(url).toContain("candidates=20");
    expect(url).toContain("relevance=true");
    expect(url).toContain("mode=dense");
  });

  it("turns an error response into an ApiError with status and body", async () => {
    const body = { detail: "Index 'e5-base+ctx' has no embeddings." };
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status: 409 })));
    const error = await search(params).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).status).toBe(409);
    expect((error as ApiError).body).toEqual(body);
  });

  it("reports an unreachable API as status null", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => { throw new TypeError("Failed to fetch"); }));
    const error = await search(params).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).status).toBeNull();
  });
});
