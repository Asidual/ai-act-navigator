import { useEffect, useState } from "react";

export interface ResultRow {
  label: string;
  value: string;
  interval: string | null; // 95 %
  note: string | null;
}
export interface Results {
  golden: string;
  setup: string;
  rows: ResultRow[];
  sources: string[]; // committed run files the numbers come from
}

/** The measured quality, read from results.json (`navigator showcase results`). */
export default function ResultsView() {
  const [results, setResults] = useState<Results | null>(null);
  const [error, setError] = useState(false);
  useEffect(() => {
    fetch("results.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then(setResults)
      .catch(() => setError(true));
  }, []);
  if (error) return <p className="status error">The results file could not be loaded.</p>;
  if (!results) return <p className="status">Loading the results…</p>;
  return (
    <section className="results">
      <h2>Measured on the reporting split</h2>
      <p>{results.golden}</p>
      <table>
        <thead>
          <tr>
            <th scope="col">What</th>
            <th scope="col">Result</th>
            <th scope="col">95 % interval</th>
          </tr>
        </thead>
        <tbody>
          {results.rows.map((r) => (
            <tr key={r.label}>
              <th scope="row">
                {r.label}
                {r.note && <small>{r.note}</small>}
              </th>
              <td>{r.value}</td>
              <td>{r.interval ?? "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="muted">Setup: {results.setup}</p>
      <p className="muted">
        Source: {results.sources.map((s) => <code key={s}>{s}</code>)}
      </p>
    </section>
  );
}
