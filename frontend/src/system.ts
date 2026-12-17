// Client for the demo endpoints: GET /v1/system, /v1/provision/{id}, /v1/demo/scenarios.
import { ApiError, type Lang } from "./api";

export interface CorpusCount {
  lang: Lang;
  kind: string; // article | annex | recital
  chunks: number;
  provisions: number;
}

export interface SystemFacts {
  corpus: {
    acts: { key: string; celex: string; lang: Lang; sha256: string; fetched_at: string }[];
    counts: CorpusCount[];
  };
  index: {
    embeddings: { model: string; vectors: number; dimensions: number }[];
    table_bytes: { chunks: number; embeddings: number };
    vector_search: string;
    lexical_search: string;
    database: "embedded" | "postgres";
  };
  models: {
    embedder: string;
    reranker: string;
    answer_model: string;
    judge_model: string;
    ollama: { loaded: string[] } | null; // null: Ollama did not answer
    answer_model_loaded: boolean | null;
  };
  settings: {
    candidates: number;
    passages: number;
    search_expand: string | null;
    search_expand_langs: Lang[];
    answer_grade: string;
    answer_threshold: number;
  };
  demo: { faults: boolean; keys: string[] };
}

export interface StoredChunk {
  chunk_id: string;
  provision_id: string;
  kind: string;
  version: string;
  binding: boolean;
  sources: string[];
  heading: string;
  text: string;
  embed_text: string;
  embed_sha256: string;
  cross_refs: string[];
  lexemes: string[];
  embedding: { model: string; dimensions: number; first: number[]; norm: number } | null;
}

export interface ProvisionView {
  provision_id: string;
  lang: Lang;
  chunks: StoredChunk[];
}

export interface Scenario {
  id: string;
  title: string;
  lang: Lang;
  question: string;
  watch: string;
  faults: string[];
  source: string;
}

async function getJson<T>(url: string, signal?: AbortSignal): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, { signal });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError(null, null);
  }
  if (!response.ok) {
    let body: unknown = null;
    try {
      body = await response.json();
    } catch {
      // empty or non-JSON body
    }
    throw new ApiError(response.status, body);
  }
  return (await response.json()) as T;
}

export const fetchSystem = (signal?: AbortSignal) => getJson<SystemFacts>("/v1/system", signal);

export const fetchProvision = (id: string, lang: Lang, signal?: AbortSignal) =>
  getJson<ProvisionView>(`/v1/provision/${provisionPath(id)}?lang=${lang}`, signal);

/** `aia/art_50/par_1#en` -> `aia/art_50/par_1`, each segment URL-encoded. */
export function provisionPath(id: string): string {
  return id.split("#")[0].split("/").map(encodeURIComponent).join("/");
}

export const fetchScenarios = (signal?: AbortSignal) =>
  getJson<Scenario[]>("/v1/demo/scenarios", signal);

/** Sum of a count field over the rows that match. */
export function total(
  counts: CorpusCount[],
  field: "chunks" | "provisions",
  where: Partial<Pick<CorpusCount, "lang" | "kind">> = {},
): number {
  return counts
    .filter((c) => (where.lang ? c.lang === where.lang : true) && (where.kind ? c.kind === where.kind : true))
    .reduce((sum, c) => sum + c[field], 0);
}

export function formatBytes(n: number): string {
  if (n >= 1024 ** 3) return `${(n / 1024 ** 3).toFixed(1)} GB`;
  if (n >= 1024 ** 2) return `${(n / 1024 ** 2).toFixed(1)} MB`;
  if (n >= 1024) return `${Math.round(n / 1024)} kB`;
  return `${n} B`;
}

/** `ollama_chat/gemma4:26b` -> `gemma4:26b`. */
export function shortModel(name: string): string {
  return name.includes("/") ? name.slice(name.indexOf("/") + 1) : name;
}
