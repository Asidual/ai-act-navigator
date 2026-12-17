import type { AnswerResult } from "./ask";
import {
  countBySeverity,
  formatCount,
  formatMs,
  SEVERITY_TEXT,
  stageLabel,
  waterfall,
} from "./trace";

const MARKS: [string, string][] = [
  ["first_candidates_ms", "First candidates"],
  ["first_passages_ms", "Reranked passages"],
  ["first_token_ms", "First answer token"],
];

/** Under the answer: where the time went, what the model cost, what went wrong. */
export default function TracePanel({ result }: { result: AnswerResult }) {
  const { bars, totalMs } = waterfall(result.timings_ms);
  const calls = result.calls ?? [];
  const diagnostics = result.diagnostics ?? [];
  const counts = countBySeverity(diagnostics);
  const marks = MARKS.filter(([key]) => result.marks_ms?.[key] !== undefined);

  return (
    <section className="trace" aria-label="Trace of this answer">
      <header className="trace-head">
        <h3>Trace of this answer</h3>
        <span>
          total <strong>{formatMs(totalMs)}</strong>
        </span>
        {counts.problem > 0 && <span className="sev problem">{counts.problem} problem{counts.problem > 1 ? "s" : ""}</span>}
        {counts.warning > 0 && <span className="sev warning">{counts.warning} warning{counts.warning > 1 ? "s" : ""}</span>}
        {(result.faults ?? []).length > 0 && <span className="sev provoked">provoked: {result.faults!.join(", ")}</span>}
      </header>

      {marks.length > 0 && (
        <p className="trace-marks">
          {marks.map(([key, label]) => (
            <span key={key}>
              {label} after <strong>{formatMs(result.marks_ms![key])}</strong>
            </span>
          ))}
        </p>
      )}

      <ol className="waterfall" aria-label="Time per stage">
        {bars.map((bar) => (
          <li key={bar.key} className={bar.share >= 0.5 ? "hot" : bar.key.startsWith("generate") ? "llm" : ""}>
            <span className="wf-label">{bar.label}</span>
            <span className="wf-track">
              <span
                className="wf-bar"
                style={{
                  marginLeft: `${totalMs ? (bar.startMs / totalMs) * 100 : 0}%`,
                  width: `${Math.max(bar.share * 100, 0.4)}%`,
                }}
              />
            </span>
            <span className="wf-ms">
              {formatMs(bar.ms)}
              {bar.share >= 0.05 && <small> · {Math.round(bar.share * 100)} %</small>}
            </span>
          </li>
        ))}
      </ol>

      {calls.length > 0 && (
        <table className="calls">
          <caption>LLM calls (tokens as reported by Ollama)</caption>
          <thead>
            <tr>
              <th>Step</th>
              <th>Model</th>
              <th>Prompt tok.</th>
              <th>Output tok.</th>
              <th>Time</th>
              <th>First token</th>
              <th>Speed</th>
              <th>Loaded?</th>
            </tr>
          </thead>
          <tbody>
            {calls.map((c, i) => (
              <tr key={i}>
                <td>{stageLabel(c.node)}</td>
                <td>{c.model ?? "—"}</td>
                <td>{formatCount(c.prompt_tokens)}</td>
                <td>{formatCount(c.completion_tokens)}</td>
                <td>{formatMs(c.ms)}</td>
                <td>{c.first_token_ms === null ? "—" : formatMs(c.first_token_ms)}</td>
                <td>{c.tokens_per_s === null ? "—" : `${c.tokens_per_s.toFixed(0)} tok/s`}</td>
                <td>{c.cold === null ? "—" : c.cold ? "cold: loaded first" : "warm"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {diagnostics.length > 0 ? (
        <ul className="diagnostics" aria-label="Diagnostics">
          {diagnostics.map((d, i) => (
            <li key={i} className={`${d.severity}${d.kind === "fault" ? " provoked" : ""}`}>
              <span className={`sev ${d.kind === "fault" ? "provoked" : d.severity}`}>
                {d.kind === "fault" ? "Provoked" : SEVERITY_TEXT[d.severity]}
              </span>
              <span>{d.message}</span>
              {d.stage && <code>{d.stage}</code>}
            </li>
          ))}
        </ul>
      ) : (
        <p className="status">No problems in this answer.</p>
      )}
    </section>
  );
}
