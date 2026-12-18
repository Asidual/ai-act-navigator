import { describe, expect, it } from "vitest";
import type { Hit } from "./api";
import type { AnswerResult, AskEvent, NodeStatus, Stage } from "./ask";
import {
  currentRun,
  currentStep,
  elapsedMs,
  graphNodes,
  reduceLive,
  rewrote,
  startLive,
  stepFacts,
  stepText,
  summaryText,
  totalMs,
  type LiveState,
} from "./live";

const SENT = 1000; // browser clock when the question was sent
const LAG = 1001; // browser clock minus server clock, for an event that is not delayed

const node = (name: string, status: NodeStatus, t_ms: number): AskEvent => ({
  event: "node",
  data: { node: name, status, t_ms },
});
const stage = (name: Stage, t_ms: number, detail?: Record<string, unknown>): AskEvent => ({
  event: "stage",
  data: { stage: name, t_ms, ...(detail ? { detail } : {}) },
});
const hit = (relevance: number | null): Hit => ({
  chunk_id: "c",
  provision_id: "aia/art_1",
  heading: "h",
  text: "t",
  score: 1,
  rank: 1,
  relevance,
  cosine: null,
});
const token: AskEvent = { event: "token", data: { text: "x" } };
const final: AskEvent = { event: "final", data: {} as AnswerResult };

/** Events at their server time plus LAG on the browser clock (or an explicit time). */
function feed(events: (AskEvent | [AskEvent, number])[], from: LiveState = startLive(SENT)): LiveState {
  let s = from;
  let at = SENT;
  for (const item of events) {
    const [e, explicit] = Array.isArray(item) ? item : [item, undefined];
    const t = e.event === "node" || e.event === "stage" ? e.data.t_ms : null;
    at = explicit ?? (t === null ? at : t + LAG);
    s = reduceLive(s, e, at);
  }
  return s;
}

// A cold model whose first draft cites a passage that was not shown: one rewrite.
const UNTIL_LOAD: (AskEvent | [AskEvent, number])[] = [
  node("retrieve", "start", 1),
  stage("search", 2, { mode: "hybrid_rerank", candidates: 50, k: 8 }),
  { event: "candidates", data: { hits: [hit(null)] } },
  [stage("rerank", 60, { candidates: 50, reranker: "bge-reranker-v2-m3-bf16" }), 60 + LAG + 40], // delayed
  stage("expand", 4600, { top: 3, references: 2 }),
  { event: "passages", data: { hits: [hit(0.93), hit(0.5), hit(null)] } },
  node("retrieve", "end", 6050),
  node("generate", "start", 6052),
  stage("generate", 6053, { attempt: 1, passages: 8, prompt_chars: 7412 }),
  stage("load", 6054, { model: "gemma4:26b" }),
];
const REST: AskEvent[] = [
  stage("write", 38000),
  token,
  token,
  token,
  node("generate", "end", 41000),
  node("check", "start", 41001),
  stage("check", 41001, { cited: [2, 99], shown: 8, abstained: false, problems: ["unknown passage [99]"] }),
  node("check", "end", 41002),
  node("generate", "start", 41003),
  { event: "retry", data: { problems: ["unknown passage [99]"] } },
  stage("generate", 41004, { attempt: 2, passages: 8, prompt_chars: 7500 }),
  stage("prefill", 41005, { model: "gemma4:26b", loaded: true }),
  stage("write", 46000),
  token,
  token,
  node("generate", "end", 50000),
  node("check", "start", 50001),
  stage("check", 50001, { cited: [2], shown: 8, abstained: false, problems: [] }),
  node("check", "end", 50002),
  node("finalize", "start", 50003),
  node("finalize", "end", 50004),
  final,
];

describe("reduceLive: a cold model and one rewrite", () => {
  const s = feed([...UNTIL_LOAD, ...REST]);
  const step = (name: string, attempt = 1) => s.steps.find((x) => x.stage === name && x.attempt === attempt)!;

  it("follows the LangGraph nodes in the order they ran", () => {
    expect(s.nodes.map((r) => r.node)).toEqual(["retrieve", "generate", "check", "generate", "check", "finalize"]);
    expect(s.nodes.every((r) => r.state === "done")).toBe(true);
    expect(s.finished).toBe(true);
  });

  it("puts each step in its node run, with the draft it belongs to", () => {
    expect(s.steps.map((x) => `${x.stage}${x.attempt}@${x.run}`)).toEqual([
      "search1@0",
      "rerank1@0",
      "expand1@0",
      "generate1@1",
      "load1@1",
      "write1@1",
      "check1@2",
      "generate2@3",
      "prefill2@3",
      "write2@3",
      "check2@4",
    ]);
  });

  it("times finished steps on the server clock: to the next step or the node's end", () => {
    expect(elapsedMs(step("rerank"), s, 0)).toBe(4540);
    expect(elapsedMs(step("load"), s, 0)).toBe(38000 - 6054);
    expect(elapsedMs(step("write"), s, 0)).toBe(3000);
    expect(step("write").chunks).toBe(3);
    expect(step("write", 2).chunks).toBe(2);
  });

  it("states only facts the events carry", () => {
    expect(stepFacts(step("search"), s)).toEqual(["top 50 from each search"]);
    expect(stepFacts(step("rerank"), s)).toEqual(["50 candidates scored", "bge-reranker-v2-m3-bf16", "best relevance 93 %"]);
    expect(stepFacts(step("expand"), s)).toEqual(["2 references in the top 3"]);
    expect(stepFacts(step("generate"), s)).toEqual(["8 passages", "prompt 7,412 characters"]);
    expect(stepFacts(step("load"), s)).toEqual(["gemma4:26b", "not in memory"]);
    expect(stepFacts(step("write"), s)).toEqual(["3 chunks streamed (≈ tokens)"]);
    expect(stepFacts(step("check"), s)).toEqual(["cited [2] [99]", "rejected: unknown passage [99]"]);
    expect(stepFacts(step("generate", 2), s)).toContain("rejected: unknown passage [99]");
    expect(stepFacts(step("prefill", 2), s)).toEqual(["gemma4:26b", "already in memory"]);
    expect(stepFacts(step("check", 2), s)).toEqual(["cited [2]", "all among the 8 shown"]);
  });

  it("names the rewrite steps as such", () => {
    expect(stepText(step("generate")).title).toBe("Build the prompt");
    expect(stepText(step("generate", 2)).title).toBe("Build the rewrite prompt");
    expect(stepText(step("write", 2)).title).toBe("The model rewrites the answer");
    expect(stepText(step("load")).explain).toMatch(/not in memory/);
  });

  it("shows the graph with the loop taken and sums it up", () => {
    const graph = graphNodes(s);
    expect(graph.map((n) => [n.node, n.state, n.runs.length])).toEqual([
      ["retrieve", "done", 1],
      ["generate", "done", 2],
      ["check", "done", 2],
      ["finalize", "done", 1],
    ]);
    expect(rewrote(s)).toBe(true);
    expect(totalMs(s, 999999)).toBe(50004); // the server's total once done
    expect(summaryText(s)).toBe(
      "retrieve 6.0 s → generate 34.9 s → check 1 ms → generate 9.0 s → check 1 ms → finalize 1 ms" +
        " · 50.0 s in the graph · the model was loaded first · one rewrite after the citation check",
    );
  });
});

describe("reduceLive while the answer runs", () => {
  const s = feed(UNTIL_LOAD);

  it("ticks the running step on the browser clock, from the least delayed event", () => {
    expect(s.offset).toBe(LAG); // the delayed rerank event did not move it
    const now = 10054 + LAG;
    expect(currentStep(s)?.stage).toBe("load");
    expect(elapsedMs(currentStep(s)!, s, now)).toBe(4000);
    expect(currentRun(s)?.node).toBe("generate");
    expect(elapsedMs(currentRun(s)!, s, now)).toBe(4002);
    expect(totalMs(s, now)).toBe(now - SENT);
  });

  it("does not report the best relevance while the reranker still runs", () => {
    const early = feed(UNTIL_LOAD.slice(0, 4));
    expect(stepFacts(currentStep(early)!, early)).toEqual(["50 candidates scored", "bge-reranker-v2-m3-bf16"]);
  });

  it("marks nodes not reached yet as pending, not skipped", () => {
    expect(graphNodes(s).map((n) => [n.node, n.state])).toEqual([
      ["retrieve", "done"],
      ["generate", "running"],
      ["check", "pending"],
      ["finalize", "pending"],
    ]);
  });
});

describe("reduceLive: other paths", () => {
  it("skips generate and check when retrieval finds nothing relevant", () => {
    const s = feed([
      node("retrieve", "start", 1),
      stage("search", 2),
      node("retrieve", "end", 900),
      node("finalize", "start", 901),
      node("finalize", "end", 902),
      final,
    ]);
    expect(graphNodes(s).map((n) => [n.node, n.state])).toEqual([
      ["retrieve", "done"],
      ["generate", "skipped"],
      ["check", "skipped"],
      ["finalize", "done"],
    ]);
    expect(rewrote(s)).toBe(false);
  });

  it("lists the source check only when it ran", () => {
    const s = feed([node("retrieve", "start", 1), node("retrieve", "end", 5), node("grade", "start", 6), stage("grade", 6, { passages: 8 })]);
    expect(graphNodes(s).map((n) => n.node)).toEqual(["retrieve", "grade", "generate", "check", "finalize"]);
    const graded = reduceLive(s, { event: "graded", data: { relevant: [1, 3], coverage: "full" } }, 2000);
    expect(stepFacts(currentStep(graded)!, graded)).toEqual(["8 passages", "kept [1] [3]", "coverage full"]);
  });

  it("marks the failing node and its step, and keeps the time until the failure", () => {
    const s = feed([
      node("retrieve", "start", 1),
      node("retrieve", "end", 5000),
      node("generate", "start", 5001),
      stage("generate", 5002, { attempt: 1, passages: 8, prompt_chars: 100 }),
      stage("prefill", 5003, { model: "gemma4:26b", loaded: null }),
      node("generate", "error", 5010),
      [{ event: "error", data: { detail: "Local model not reachable." } }, 6100],
    ]);
    expect(s.error).toBe("Local model not reachable.");
    expect(graphNodes(s).map((n) => [n.node, n.state])).toEqual([
      ["retrieve", "done"],
      ["generate", "error"],
      ["check", "skipped"],
      ["finalize", "skipped"],
    ]);
    const prefill = s.steps[1];
    expect([prefill.state, prefill.endMs]).toEqual(["error", 5010]);
    expect(stepFacts(prefill, s)).toEqual(["gemma4:26b", "memory state unknown"]);
    expect(totalMs(s, 999999)).toBe(5010);
  });

  it("stops the clock where the connection dropped", () => {
    const s = feed([
      node("retrieve", "start", 1),
      node("retrieve", "end", 5000),
      node("generate", "start", 5001),
      stage("write", 9000),
      token,
      [{ event: "error", data: { detail: "The answer stream was interrupted" } }, 12000 + LAG],
    ]);
    const write = s.steps[0];
    expect([write.state, write.endMs, write.chunks]).toEqual(["error", 12000, 1]);
    expect(elapsedMs(write, s, 999999)).toBe(3000); // no longer ticking
    expect(currentStep(s)).toBeNull();
  });

  it("still lists steps from a server that sends no node events", () => {
    const s = feed([stage("rerank", 50), token, stage("generate", 5000), final]);
    expect(s.steps.map((x) => [x.stage, x.run, x.endMs])).toEqual([
      ["rerank", -1, 5000],
      ["generate", -1, 5000],
    ]);
    expect(summaryText(s)).toBe("no graph events · 5.0 s in the graph");
  });

  it("says when the expansion found nothing to follow", () => {
    const s = feed([stage("expand", 10, { top: 3, references: 0 })]);
    expect(stepFacts(s.steps[0], s)).toEqual(["no references in the top 3"]);
  });

  it("says when the rerank was skipped on purpose", () => {
    const s = feed([stage("search", 1, { mode: "hybrid", candidates: 50, k: 8 })]);
    expect(stepFacts(s.steps[0], s)).toEqual(["top 50 from each search", "no rerank: fused order"]);
  });

  it("reports an abstention by the model at the check", () => {
    const s = feed([stage("check", 1, { cited: [], shown: 8, abstained: true, problems: [] })]);
    expect(stepFacts(s.steps[0], s)).toEqual(["the model replied NO_ANSWER"]);
  });
});
