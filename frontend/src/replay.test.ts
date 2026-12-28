import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { parseSSE } from "./ask";
import { findSession, recordedFile, replayStream, skipWait, type RecordedEvent, type Recording } from "./replay";

declare const setImmediate: (run: (value: unknown) => void) => void; // no @types/node here

const recording: Recording = {
  recorded_at: "2026-12-28",
  commit: "abc",
  machine: "laptop",
  provisions: ["aia/art_50"],
  sessions: [
    { id: "clean", question: "Q", lang: "en", faults: [] },
    { id: "bad", question: "Q", lang: "en", faults: ["bad_citation"] },
  ],
};

const events: RecordedEvent[] = [
  { t: 0, event: "stage", data: { stage: "search", t_ms: 0 } },
  { t: 1000, event: "token", data: { text: "è\n[1]" } },
  { t: 5000, event: "final", data: { answer: "è" } },
];

/** Collects what a stream has sent so far, without waiting for its end. */
function collect(stream: ReadableStream<Uint8Array<ArrayBuffer>>) {
  const out = { text: "", done: false, error: null as unknown };
  const reader = stream.pipeThrough(new TextDecoderStream()).getReader();
  void (async () => {
    try {
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        out.text += value;
      }
      out.done = true;
    } catch (error) {
      out.error = error;
    }
  })();
  return out;
}
const names = (text: string) => parseSSE(text).events.map((e) => e.event);

describe("findSession", () => {
  it("matches question, language and faults", () => {
    expect(findSession(recording, { question: "Q", lang: "en" })).toBe("clean");
    expect(findSession(recording, { question: "Q", lang: "en", faults: ["bad_citation"] })).toBe("bad");
  });
  it("never answers a question that was not recorded", () => {
    expect(findSession(recording, { question: "Q", lang: "it" })).toBeNull();
    expect(findSession(recording, { question: "Q", lang: "en", faults: ["no_rerank"] })).toBeNull();
    expect(findSession(recording, { question: "Another", lang: "en" })).toBeNull();
  });
});

describe("recordedFile", () => {
  it("maps the API's GET calls to files", () => {
    expect(recordedFile("/v1/system")).toBe("system.json");
    expect(recordedFile("/v1/demo/scenarios")).toBe("scenarios.json");
    expect(recordedFile("/v1/provision/aia/art_50?lang=it")).toBe("provisions/aia_art_50.it.json");
    expect(recordedFile("/v1/search?q=x")).toBeNull();
  });
});

describe("replayStream", () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout", "performance"] });
  });
  afterEach(() => {
    vi.useRealTimers();
  });
  const settle = () => new Promise((resolve) => setImmediate(resolve));

  it("sends each event at its recorded time, unchanged", async () => {
    const out = collect(replayStream(events));
    await settle();
    expect(names(out.text)).toEqual(["stage"]);
    vi.advanceTimersByTime(1000);
    await settle();
    expect(parseSSE(out.text).events[1]).toEqual({ event: "token", data: { text: "è\n[1]" } });
    expect(out.done).toBe(false);
    vi.advanceTimersByTime(4000);
    await settle();
    expect(names(out.text)).toEqual(["stage", "token", "final"]);
    expect(out.done).toBe(true);
  });

  it("sends the rest at once when the wait is skipped", async () => {
    const out = collect(replayStream(events));
    skipWait();
    await settle();
    expect(names(out.text)).toEqual(["stage", "token", "final"]);
    expect(out.done).toBe(true);
  });

  it("stops when the question is abandoned", async () => {
    const own = new AbortController();
    const out = collect(replayStream(events, own.signal));
    await settle();
    own.abort();
    vi.advanceTimersByTime(10000);
    await settle();
    expect(names(out.text)).toEqual(["stage"]);
    expect((out.error as DOMException).name).toBe("AbortError");
  });
});
