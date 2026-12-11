import { describe, expect, it } from "vitest";
import { ask, parseSSE, partialNote, partialText, reasonText, splitCitations, splitTimings, stageText, STREAM_INTERRUPTED } from "./ask";

describe("parseSSE", () => {
  it("returns complete events and keeps a partial one", () => {
    const buffer =
      'event: token\ndata: {"text":"A"}\n\nevent: token\ndata: {"text":"B"}\n\nevent: fin';
    const { events, rest } = parseSSE(buffer);
    expect(events).toEqual([
      { event: "token", data: { text: "A" } },
      { event: "token", data: { text: "B" } },
    ]);
    expect(rest).toBe("event: fin");
  });

  it("accepts CRLF line endings", () => {
    const { events, rest } = parseSSE('event: final\r\ndata: {"answer":"x"}\r\n\r\n');
    expect(events).toEqual([{ event: "final", data: { answer: "x" } }]);
    expect(rest).toBe("");
  });
});

describe("splitCitations", () => {
  it("splits grouped and adjacent citations into chips", () => {
    expect(splitCitations("A [1][3]. B [1, 2].")).toEqual([
      { text: "A " },
      { cite: 1 },
      { cite: 3 },
      { text: ". B " },
      { cite: 1 },
      { cite: 2 },
      { text: "." },
    ]);
  });

  it("leaves text without citations whole", () => {
    expect(splitCitations("No citation")).toEqual([{ text: "No citation" }]);
  });
});

describe("reasonText", () => {
  it("explains each abstention reason in plain words", () => {
    expect(reasonText("low_relevance")).toMatch(/relevant/);
    expect(reasonText("model")).toMatch(/passages/);
    expect(reasonText("citation_check")).toMatch(/citation/);
    expect(reasonText("no_relevant_source")).toMatch(/answers this question/);
  });

  it("describes a partial answer with what is missing", () => {
    expect(partialText("the deadline")).toBe("Partial answer: the provisions do not say the deadline.");
    expect(partialText(null)).toBe("Partial answer: the provisions cover only part of the question.");
  });
});

describe("ask", () => {
  const respond = (body: string) => {
    globalThis.fetch = (async () =>
      new Response(body, { status: 200, headers: { "Content-Type": "text/event-stream" } })) as typeof fetch;
  };

  it("delivers events until final", async () => {
    respond('event: token\ndata: {"text":"A [1]"}\n\nevent: final\ndata: {"answer":"A [1]"}\n\n');
    const seen: string[] = [];
    await ask({ question: "q", lang: "en" }, (e) => seen.push(e.event));
    expect(seen).toEqual(["token", "final"]);
  });

  it("delivers the provisional list and the steps before the passages", async () => {
    respond(
      'event: candidates\ndata: {"hits":[]}\n\n' +
        'event: stage\ndata: {"stage":"rerank","t_ms":40}\n\n' +
        'event: passages\ndata: {"hits":[]}\n\n' +
        'event: stage\ndata: {"stage":"generate","t_ms":9000}\n\n' +
        'event: final\ndata: {"answer":"A [1]"}\n\n',
    );
    const seen: string[] = [];
    await ask({ question: "q", lang: "en" }, (e) => {
      seen.push(e.event === "stage" ? `stage:${e.data.stage}` : e.event);
    });
    expect(seen).toEqual(["candidates", "stage:rerank", "passages", "stage:generate", "final"]);
  });

  it("rejects when the stream ends without a final or error event", async () => {
    respond('event: token\ndata: {"text":"A [1]"}\n\n');
    await expect(ask({ question: "q", lang: "en" }, () => {})).rejects.toThrow(STREAM_INTERRUPTED);
  });
});

describe("splitTimings", () => {
  it("separates search, source check and answer writing", () => {
    expect(
      splitTimings({ embed: 20, rerank: 10000, cosine: 2, grade: 6000, generate: 7000, generate_2: 500 }),
    ).toEqual({ search: 10022, check: 6000, answer: 7500 });
  });
});

describe("partialNote", () => {
  it("shows a note only when the answer says what is missing (partial mode)", () => {
    expect(partialNote({ abstained: false, coverage: "partial", missing: "the deadline" })).toBe(
      "Partial answer: the provisions do not say the deadline.",
    );
    expect(partialNote({ abstained: false, coverage: "partial", missing: null })).toBeNull(); // filter mode
    expect(partialNote({ abstained: false, coverage: "full", missing: null })).toBeNull();
    expect(partialNote({ abstained: true, coverage: "partial", missing: "x" })).toBeNull();
  });
});

describe("stageText", () => {
  it("names each step of the answer in plain words", () => {
    expect(stageText(null)).toBe("Finding the relevant provisions");
    expect(stageText("rerank")).toBe("Re-ranking the passages");
    expect(stageText("expand")).toBe("Following cross-references");
    expect(stageText("grade")).toBe("Checking the sources");
    expect(stageText("generate")).toBe("Writing the answer");
  });
});
