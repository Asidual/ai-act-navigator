import { useEffect, useState, type FormEvent } from "react";
import { ApiError, type Lang } from "./api";
import { BLOCKS, type Block, type Lane } from "./architecture";
import { describeError } from "./logic";
import { loadRecording, SHOWCASE } from "./replay";
import { fetchProvision, fetchSystem, type ProvisionView, type SystemFacts } from "./system";

const LANES: { id: Lane; title: string; note: string }[] = [
  { id: "once", title: "Built once", note: "navigator corpus fetch · build · index build" },
  { id: "query", title: "Every question", note: "POST /v1/ask, streamed as Server-Sent Events" },
];

const DEFAULT_PROVISION = "aia/art_50";

/** The pipeline with live numbers, a panel per block, and one provision as it is stored. */
export default function ArchitectureView() {
  const [facts, setFacts] = useState<SystemFacts | null>(null);
  const [error, setError] = useState("");
  const [open, setOpen] = useState<string>("chunks");

  useEffect(() => {
    const controller = new AbortController();
    fetchSystem(controller.signal)
      .then(setFacts)
      .catch((err) => {
        if (controller.signal.aborted) return;
        setError(err instanceof ApiError ? describeError(err.status, err.body) : (err as Error).message);
      });
    return () => controller.abort();
  }, []);

  if (error) return <p className="status error">{error}</p>;
  if (!facts) return <p className="status">{SHOWCASE ? "Loading the recorded system…" : "Reading the running system…"}</p>;
  const block = BLOCKS.find((b) => b.id === open) ?? BLOCKS[0];

  return (
    <div className="arch">
      {LANES.map((lane) => (
        <section key={lane.id} className={`lane lane-${lane.id}`} aria-label={lane.title}>
          <header>
            <h2>{lane.title}</h2>
            <code>{lane.note}</code>
          </header>
          <ol className="blocks">
            {BLOCKS.filter((b) => b.lane === lane.id).map((b) => (
              <li key={b.id}>
                <button
                  type="button"
                  className={open === b.id ? "block on" : "block"}
                  aria-pressed={open === b.id}
                  onClick={() => setOpen(b.id)}
                >
                  <span className="block-title">{b.title}</span>
                  <span className="block-tech">{b.tech}</span>
                  <span className="block-figures">
                    {b.figures(facts).map((x) => (
                      <span key={x}>{x}</span>
                    ))}
                  </span>
                </button>
              </li>
            ))}
          </ol>
        </section>
      ))}

      <BlockPanel block={block} facts={facts} />
      <GraphDiagram />
      {block.drill && <StoredProvision />}
    </div>
  );
}

function BlockPanel({ block, facts }: { block: Block; facts: SystemFacts }) {
  return (
    <section className="block-panel" aria-live="polite">
      <h3>
        {block.title} <small>{block.tech}</small>
      </h3>
      <p>{block.what}</p>
      <dl>
        {block.details(facts).map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
      <h4>Known limits</h4>
      <ul className="limits">
        {block.limits.map((l) => (
          <li key={l.text}>
            {l.text} <cite>{l.source}</cite>
          </li>
        ))}
      </ul>
      {block.drill && <p className="hint">Below: one provision, from the official text to the stored row.</p>}
    </section>
  );
}

/** The answer graph as LangGraph runs it (`backend/navigator/answer/graph.py`). */
function GraphDiagram() {
  return (
    <section className="graph-diagram" aria-label="Answer graph">
      <h3>
        Answer graph <small>LangGraph StateGraph · backend/navigator/answer/graph.py</small>
      </h3>
      <svg viewBox="0 0 860 150" role="img" aria-label="retrieve, relevance gate, optional source check, generate, citation check, finalize; an invalid citation loops back to generate once">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" className="arrowhead" />
          </marker>
        </defs>
        {[
          ["retrieve", 20, "search + rerank"],
          ["gate", 160, "relevance ≥ threshold?"],
          ["grade", 300, "source check (off)"],
          ["generate", 440, "LLM, cited draft"],
          ["check", 580, "every [n] shown?"],
          ["finalize", 720, "answer or abstain"],
        ].map(([name, x, note]) => (
          <g key={name as string} className={name === "grade" || name === "gate" ? "node optional" : "node"}>
            <rect x={x as number} y={40} width={120} height={46} rx={8} />
            <text x={(x as number) + 60} y={60} textAnchor="middle" className="node-name">
              {name}
            </text>
            <text x={(x as number) + 60} y={76} textAnchor="middle" className="node-note">
              {note}
            </text>
          </g>
        ))}
        {[140, 280, 420, 560, 700].map((x) => (
          <line key={x} x1={x} y1={63} x2={x + 20} y2={63} markerEnd="url(#arrow)" className="edge" />
        ))}
        <path d="M640,86 C640,130 500,130 500,90" className="edge loop" markerEnd="url(#arrow)" />
        <text x={570} y={138} textAnchor="middle" className="edge-note">
          invalid citation → rewrite once
        </text>
        <path d="M220,40 C220,8 780,8 780,38" className="edge skip" markerEnd="url(#arrow)" />
        <text x={500} y={14} textAnchor="middle" className="edge-note">
          nothing relevant / no source → abstain
        </text>
      </svg>
    </section>
  );
}

/** One provision as stored: chunks, embedded text, vector head, lexemes. */
function StoredProvision() {
  const [id, setId] = useState(DEFAULT_PROVISION);
  const [lang, setLang] = useState<Lang>("en");
  const [view, setView] = useState<ProvisionView | null>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState({ id: DEFAULT_PROVISION, lang: "en" as Lang });

  useEffect(() => {
    const controller = new AbortController();
    setError("");
    fetchProvision(query.id, query.lang, controller.signal)
      .then(setView)
      .catch((err) => {
        if (controller.signal.aborted) return;
        setView(null);
        setError(err instanceof ApiError ? describeError(err.status, err.body) : (err as Error).message);
      });
    return () => controller.abort();
  }, [query]);

  // The showcase has only the recorded provisions to choose from.
  const [recorded, setRecorded] = useState<string[]>([DEFAULT_PROVISION]);
  useEffect(() => {
    if (SHOWCASE) loadRecording().then((r) => setRecorded(r.provisions)).catch(() => undefined);
  }, []);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    setQuery({ id: id.trim(), lang });
  };

  return (
    <section className="stored" aria-label="A provision as stored">
      <form className="stored-form" onSubmit={submit}>
        <h3>A provision as stored</h3>
        {SHOWCASE ? (
          <select value={id} onChange={(e) => setId(e.target.value)} aria-label="Provision id">
            {recorded.map((r) => (
              <option key={r}>{r}</option>
            ))}
          </select>
        ) : (
          <input value={id} onChange={(e) => setId(e.target.value)} aria-label="Provision id" />
        )}
        <select value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label="Language">
          <option value="en">EN</option>
          <option value="it">IT</option>
        </select>
        <button type="submit" className="go">
          Show
        </button>
      </form>
      {error && <p className="status error">{error}</p>}
      {view && (
        <ol className="stored-chunks">
          {view.chunks.map((c) => (
            <li key={c.chunk_id}>
              <div className="stored-id">
                <code>{c.chunk_id}</code>
                <span className="tag">{c.kind}</span>
                {!c.binding && <span className="tag">not binding</span>}
                <span className="muted">from {c.sources.join(", ")}</span>
              </div>
              <div className="stored-grid">
                <div>
                  <h4>Embedded text</h4>
                  <pre>{c.embed_text}</pre>
                </div>
                <div>
                  <h4>Stored row</h4>
                  <dl>
                    <div>
                      <dt>embedding</dt>
                      <dd>
                        {c.embedding
                          ? `[${c.embedding.first.join(", ")}, …] ${c.embedding.dimensions} dims, norm ${c.embedding.norm}`
                          : "none"}
                      </dd>
                    </div>
                    <div>
                      <dt>tsvector</dt>
                      <dd>{c.lexemes.join(" · ")}</dd>
                    </div>
                    <div>
                      <dt>cross-refs</dt>
                      <dd>{c.cross_refs.length ? c.cross_refs.join(", ") : "—"}</dd>
                    </div>
                    <div>
                      <dt>sha256</dt>
                      <dd>{c.embed_sha256}…</dd>
                    </div>
                  </dl>
                </div>
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
