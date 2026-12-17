import { describe, expect, it } from "vitest";
import { countBySeverity, formatMs, stageLabel, waterfall } from "./trace";
import { formatBytes, provisionPath, shortModel, total } from "./system";

describe("waterfall", () => {
  it("orders stages as they run and stacks them", () => {
    const { bars, totalMs } = waterfall({ generate: 400, rerank: 500, embed: 100 });
    expect(bars.map((b) => b.key)).toEqual(["embed", "rerank", "generate"]);
    expect(bars.map((b) => b.startMs)).toEqual([0, 100, 600]);
    expect(totalMs).toBe(1000);
    expect(bars[1].share).toBeCloseTo(0.5);
  });

  it("puts unknown stages last and handles an empty trace", () => {
    expect(waterfall({ odd: 1, embed: 1 }).bars.map((b) => b.key)).toEqual(["embed", "odd"]);
    expect(waterfall({})).toEqual({ bars: [], totalMs: 0 });
  });
});

describe("labels and formats", () => {
  it("names stages", () => {
    expect(stageLabel("generate_2")).toBe("Rewrite (LLM)");
    expect(stageLabel("odd")).toBe("odd");
  });

  it("formats durations", () => {
    expect(formatMs(0.4)).toBe("<1 ms");
    expect(formatMs(42.4)).toBe("42 ms");
    expect(formatMs(12_345)).toBe("12.3 s");
  });

  it("counts diagnostics by severity", () => {
    const d = (severity: "problem" | "warning" | "info") => ({ kind: "k", severity, stage: null, message: "" });
    expect(countBySeverity([d("problem"), d("info"), d("info")])).toEqual({ problem: 1, warning: 0, info: 2 });
  });
});

describe("system helpers", () => {
  const counts = [
    { lang: "en" as const, kind: "article", chunks: 10, provisions: 8 },
    { lang: "en" as const, kind: "recital", chunks: 3, provisions: 3 },
    { lang: "it" as const, kind: "article", chunks: 11, provisions: 8 },
  ];

  it("sums counts with filters", () => {
    expect(total(counts, "chunks")).toBe(24);
    expect(total(counts, "chunks", { lang: "en" })).toBe(13);
    expect(total(counts, "provisions", { kind: "article" })).toBe(16);
  });

  it("formats bytes and model names", () => {
    expect(formatBytes(512)).toBe("512 B");
    expect(formatBytes(3 * 1024 ** 2)).toBe("3.0 MB");
    expect(shortModel("ollama_chat/gemma4:26b")).toBe("gemma4:26b");
    expect(shortModel("e5-base")).toBe("e5-base");
  });
});

describe("provisionPath", () => {
  it("drops the language suffix and encodes each segment", () => {
    expect(provisionPath("aia/art_50/par_1#en")).toBe("aia/art_50/par_1");
    expect(provisionPath("aia/a b?")).toBe("aia/a%20b%3F");
  });
});
