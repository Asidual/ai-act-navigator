// Client for the FastAPI search endpoint (GET /v1/search); shared types.

export type Mode = "dense" | "lexical" | "hybrid" | "hybrid_rerank";
export type Lang = "en" | "it";

export interface Hit {
  chunk_id: string;
  provision_id: string;
  heading: string;
  text: string;
  passage?: string; // as indexed: heading chain, parent lead-in, then the text
  score: number;
  rank: number;
  relevance: number | null;
  cosine: number | null;
}

export interface SearchResult {
  hits: Hit[];
  timings_ms: Record<string, number>;
}

export interface SearchParams {
  q: string;
  lang: Lang;
  k: number;
  mode: Mode;
  contextual: boolean;
  candidates: number;
  relevance: boolean;
}

export class ApiError extends Error {
  constructor(
    public status: number | null,
    public body: unknown,
  ) {
    super(status === null ? "API not reachable" : `HTTP ${status}`);
  }
}

export async function search(params: SearchParams, signal?: AbortSignal): Promise<SearchResult> {
  const query = new URLSearchParams(
    Object.entries(params).map(([key, value]) => [key, String(value)]),
  );
  let response: Response;
  try {
    response = await fetch(`/v1/search?${query}`, { signal });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError(null, null);
  }
  if (!response.ok) {
    let body: unknown = null;
    try {
      body = await response.json();
    } catch {
      // empty or non-JSON body, e.g. the dev proxy when the API is down
    }
    throw new ApiError(response.status, body);
  }
  return (await response.json()) as SearchResult;
}
