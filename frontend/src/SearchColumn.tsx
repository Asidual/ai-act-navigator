import { useEffect, useRef, useState } from "react";
import { ApiError, search, type Hit, type Lang, type Mode, type SearchResult } from "./api";
import ResultCard from "./ResultCard";
import { createLatest, describeError, otherRanks, sendsRelevance, totalMs } from "./logic";

export interface ColumnSettings {
  mode: Mode;
  contextual: boolean;
  candidates: number;
  relevance: boolean;
}

export interface SubmittedQuery {
  q: string;
  lang: Lang;
  k: number;
  seq: number;
}

interface Props {
  label: string;
  otherLabel: string;
  query: SubmittedQuery | null;
  settings: ColumnSettings;
  onSettings(s: ColumnSettings): void;
  otherHits: Hit[];
  onHits(h: Hit[]): void;
}

const MODES: { value: Mode; label: string }[] = [
  { value: "dense", label: "Dense (embeddings)" },
  { value: "lexical", label: "Lexical (full text)" },
  { value: "hybrid", label: "Hybrid (dense + lexical)" },
  { value: "hybrid_rerank", label: "Hybrid + rerank" },
];

export default function SearchColumn(props: Props) {
  const { label, otherLabel, query, settings, onSettings, otherHits } = props;
  const [result, setResult] = useState<SearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const latest = useRef(createLatest());
  const onHits = useRef(props.onHits);
  onHits.current = props.onHits;

  useEffect(() => {
    if (query === null) return;
    const id = latest.current.next();
    setLoading(true);
    setError(null);
    search({ q: query.q, lang: query.lang, k: query.k, ...settings, relevance: sendsRelevance(settings) })
      .then((found) => {
        if (!latest.current.isLatest(id)) return;
        setResult(found);
        onHits.current(found.hits);
      })
      .catch((e: unknown) => {
        if (!latest.current.isLatest(id)) return;
        setResult(null);
        onHits.current([]);
        setError(e instanceof ApiError ? describeError(e.status, e.body) : String(e));
      })
      .finally(() => {
        if (latest.current.isLatest(id)) setLoading(false);
      });
  }, [query, settings]);

  const rerank = settings.mode === "hybrid_rerank";
  const shared = result ? otherRanks(result.hits, otherHits) : new Map<string, number>();
  const set = (patch: Partial<ColumnSettings>) => onSettings({ ...settings, ...patch });

  return (
    <section className="column" aria-label={`Column ${label}`}>
      <div className="settings">
        <span className="col-label">{label}</span>
        <label>
          Mode{" "}
          <select value={settings.mode} onChange={(e) => set({ mode: e.target.value as Mode })}>
            {MODES.map((m) => (
              <option key={m.value} value={m.value}>
                {m.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Candidates{" "}
          <select
            value={settings.candidates}
            onChange={(e) => set({ candidates: Number(e.target.value) })}
          >
            {[20, 50, 100].map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={settings.contextual}
            onChange={(e) => set({ contextual: e.target.checked })}
          />
          Contexts
        </label>
        <label className="check" title={rerank ? "Hybrid + rerank always scores relevance" : undefined}>
          <input
            type="checkbox"
            checked={sendsRelevance(settings)}
            disabled={rerank}
            onChange={(e) => set({ relevance: e.target.checked })}
          />
          Relevance
        </label>
      </div>

      {result && (
        <p className="timings">
          {Object.entries(result.timings_ms).map(([key, ms]) => (
            <span key={key}>
              {key} {Math.round(ms)} ms
            </span>
          ))}
          <strong>total {Math.round(totalMs(result.timings_ms))} ms</strong>
        </p>
      )}

      {loading && <p className="status">Searching…</p>}
      {error && <p className="status error">{error}</p>}
      {!loading && !error && query === null && <p className="status">Enter a question</p>}
      {!error && result && result.hits.length === 0 && !loading && (
        <p className="status">No results</p>
      )}
      {result && result.hits.length > 0 && (
        <ol className={loading ? "hits stale" : "hits"}>
          {result.hits.map((hit) => (
            <ResultCard
              key={hit.chunk_id}
              hit={hit}
              otherRank={shared.get(hit.chunk_id)}
              otherLabel={otherLabel}
            />
          ))}
        </ol>
      )}
    </section>
  );
}
