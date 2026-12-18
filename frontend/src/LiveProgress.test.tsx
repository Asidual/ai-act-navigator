import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { AnswerResult, AskEvent } from "./ask";
import { reduceLive, startLive, type LiveState } from "./live";
import LiveProgress from "./LiveProgress";

function feed(events: AskEvent[]): LiveState {
  return events.reduce((s, e, i) => reduceLive(s, e, 1000 + i), startLive(0));
}

const running: AskEvent[] = [
  { event: "node", data: { node: "retrieve", status: "start", t_ms: 1 } },
  { event: "stage", data: { stage: "rerank", t_ms: 2, detail: { candidates: 50, reranker: "bge" } } },
  { event: "node", data: { node: "retrieve", status: "end", t_ms: 3 } },
  { event: "node", data: { node: "generate", status: "start", t_ms: 4 } },
  { event: "stage", data: { stage: "load", t_ms: 5, detail: { model: "gemma4:26b" } } },
];
const done: AskEvent[] = [
  ...running,
  { event: "node", data: { node: "generate", status: "end", t_ms: 30000 } },
  { event: "node", data: { node: "check", status: "start", t_ms: 30001 } },
  { event: "node", data: { node: "check", status: "end", t_ms: 30002 } },
  { event: "node", data: { node: "finalize", status: "start", t_ms: 30003 } },
  { event: "node", data: { node: "finalize", status: "end", t_ms: 30004 } },
  { event: "final", data: {} as AnswerResult },
];

describe("LiveProgress", () => {
  it("shows the running step, its facts and the graph while the answer runs", () => {
    const html = renderToStaticMarkup(<LiveProgress live={feed(running)} />);
    expect(html).toContain("Load the model, then read the prompt…");
    expect(html).toContain("not in memory");
    expect(html).toContain("50 candidates scored");
    expect(html).toContain('class="live-node running"');
    expect(html).toContain('class="live-node pending"');
  });

  it("collapses into the path the graph took once the answer is done", () => {
    const html = renderToStaticMarkup(<LiveProgress live={feed(done)} />);
    expect(html).toContain("retrieve 2 ms → generate 30.0 s → check 1 ms → finalize 1 ms");
    expect(html).toContain("Show the 2 steps");
    expect(html).not.toContain("live-runs"); // the timeline is folded away
  });

  it("renders nothing when the request failed before any event", () => {
    const failed = reduceLive(startLive(0), { event: "error", data: { detail: "HTTP 409" } }, 5);
    expect(renderToStaticMarkup(<LiveProgress live={failed} />)).toBe("");
  });
});
