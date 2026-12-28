import { useEffect, useState } from "react";
import {
  currentRun,
  currentStep,
  elapsedMs,
  graphNodes,
  NODE_NOTES,
  rewrote,
  stepFacts,
  stepText,
  summaryText,
  totalMs,
  type GraphNode,
  type LiveState,
  type LiveStep,
  type NodeRun,
} from "./live";
import { formatMs } from "./trace";
import { SHOWCASE } from "./replay";
import "./live.css";

/** A running time, ticking: always in seconds so the digits do not jump between units. */
function clock(ms: number): string {
  return `${(ms / 1000).toFixed(1)} s`;
}

/** The browser clock, refreshed every 100 ms while `running`. */
function useNow(running: boolean): number {
  const [now, setNow] = useState(() => performance.now());
  useEffect(() => {
    if (!running) return;
    setNow(performance.now());
    const timer = setInterval(() => setNow(performance.now()), 100);
    return () => clearInterval(timer);
  }, [running]);
  return now;
}

/** While an answer runs: the LangGraph nodes and the steps inside them, live. Once it is
 * over: the path the graph took, in one line; the trace under the answer has the details. */
export default function LiveProgress({ live }: { live: LiveState }) {
  const running = !live.finished && live.error === null;
  const now = useNow(running);
  const [open, setOpen] = useState(false);
  if (!running && live.nodes.length === 0 && live.steps.length === 0) return null; // e.g. HTTP 409
  const step = currentStep(live);
  const run = currentRun(live);
  const total = totalMs(live, now);

  return (
    <section className={running ? "live is-running" : "live is-over"} aria-label="Inside the answer">
      <header className="live-head">
        <h3>
          Inside the answer <small>LangGraph nodes and the steps inside them{running ? (SHOWCASE ? ", as recorded" : ", live") : ""}</small>
        </h3>
        {running && (
          <span className="live-now">
            {step ? stepText(step).title : run ? `Running ${run.node}` : "Sending the question"}…
          </span>
        )}
        {running && total !== null && (
          <span className="live-total" title="Since the question was sent">
            {clock(total)}
          </span>
        )}
      </header>

      <GraphStrip live={live} now={now} />

      {!running && (
        <p className="live-summary">
          <span>{summaryText(live)}</span>
          {live.steps.length > 0 && (
            <button type="button" className="live-toggle" aria-expanded={open} onClick={() => setOpen(!open)}>
              {open ? "Hide the steps" : `Show the ${live.steps.length} steps`}
            </button>
          )}
        </p>
      )}

      {(running || open) && <Timeline live={live} now={now} />}
    </section>
  );
}

function runTime(run: NodeRun, live: LiveState, now: number): string {
  const ms = elapsedMs(run, live, now);
  if (ms === null) return run.state === "error" ? "failed" : "";
  return run.state === "running" ? clock(ms) : formatMs(ms);
}

function NodeChip({ n, live, now }: { n: GraphNode; live: LiveState; now: number }) {
  const label =
    n.state === "pending"
      ? ""
      : n.state === "skipped"
        ? "skipped"
        : n.runs.map((r) => runTime(r, live, now)).join(" + ");
  return (
    <div className={`live-node ${n.state}`} aria-current={n.state === "running" ? "step" : undefined}>
      <code className="live-node-name">{n.node}</code>
      <span className="live-node-note">{NODE_NOTES[n.node] ?? ""}</span>
      <span className="live-node-time">{n.state === "error" && !label ? "failed" : label}</span>
    </div>
  );
}

/** retrieve → [grade] → generate → check → finalize, with the rewrite loop under the
 * generate / check pair (taken: highlighted). */
function GraphStrip({ live, now }: { live: LiveState; now: number }) {
  const nodes = graphNodes(live);
  const pair = nodes.filter((n) => n.node === "generate" || n.node === "check");
  const rest = nodes.filter((n) => n.node !== "generate" && n.node !== "check");
  const before = rest.filter((n) => n.node === "retrieve" || n.node === "grade");
  const after = rest.filter((n) => n.node !== "retrieve" && n.node !== "grade");
  const taken = rewrote(live);
  return (
    <ol className="live-graph" aria-label="Answer graph nodes">
      {before.map((n) => (
        <li key={n.node}>
          <NodeChip n={n} live={live} now={now} />
        </li>
      ))}
      <li className="live-pair">
        {pair.map((n, i) => (
          <span key={n.node} className="live-pair-item">
            {i > 0 && (
              <span className="live-arrow" aria-hidden="true">
                →
              </span>
            )}
            <NodeChip n={n} live={live} now={now} />
          </span>
        ))}
        <span className={taken ? "live-loop taken" : "live-loop"}>
          <span>{taken ? "invalid citation: rewritten once" : "invalid citation → rewrite once"}</span>
        </span>
      </li>
      {after.map((n) => (
        <li key={n.node}>
          <NodeChip n={n} live={live} now={now} />
        </li>
      ))}
    </ol>
  );
}

function Timeline({ live, now }: { live: LiveState; now: number }) {
  const loose = live.steps.filter((x) => x.run === -1); // a server without node events
  return (
    <ol className="live-runs" aria-label="Steps">
      {live.nodes.map((run, i) => {
        const steps = live.steps.filter((x) => x.run === i);
        const draft = steps.find((x) => x.stage === "generate")?.attempt ?? 1;
        return (
          <li key={i} className={`live-run ${run.state}`}>
            <div className="live-run-head">
              <code>{run.node}</code>
              {draft > 1 && <span>rewrite</span>}
              <span className="live-run-time">{runTime(run, live, now)}</span>
            </div>
            {steps.length > 0 && (
              <ol className="live-steps">
                {steps.map((step, j) => (
                  <StepRow key={j} step={step} live={live} now={now} />
                ))}
              </ol>
            )}
          </li>
        );
      })}
      {loose.length > 0 && (
        <li className="live-run">
          <ol className="live-steps">
            {loose.map((step, j) => (
              <StepRow key={j} step={step} live={live} now={now} />
            ))}
          </ol>
        </li>
      )}
    </ol>
  );
}

function StepRow({ step, live, now }: { step: LiveStep; live: LiveState; now: number }) {
  const { title, explain } = stepText(step);
  const ms = elapsedMs(step, live, now);
  return (
    <li className={`live-step ${step.state} stage-${step.stage}`} aria-current={step.state === "running" ? "step" : undefined}>
      <span className="live-dot" aria-hidden="true" />
      <div className="live-step-head">
        <span className="live-step-title">{title}</span>
        {stepFacts(step, live).map((fact) => (
          <span key={fact} className="live-fact">
            {fact}
          </span>
        ))}
        <span className="live-step-time">
          {ms === null ? (step.state === "error" ? "stopped" : "") : step.state === "running" ? clock(ms) : formatMs(ms)}
        </span>
      </div>
      {explain && <p className="live-step-explain">{explain}</p>}
    </li>
  );
}
