import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import RelevanceHelp from "./RelevanceHelp";
import SearchExplorer from "./SearchExplorer";

describe("RelevanceHelp", () => {
  it("names the cross-encoder and the measured range of the percentage", () => {
    const html = renderToStaticMarkup(<RelevanceHelp />);
    expect(html).toContain("<summary");
    expect(html).toContain("What does the relevance % mean?");
    expect(html).toContain("bge-reranker-v2-m3");
    expect(html).toContain("73–99 %");
    expect(html).toContain("not the probability that an answer is correct");
  });

  it("says when the percentage orders the results and why cosine is not a percentage", () => {
    const html = renderToStaticMarkup(<RelevanceHelp />);
    expect(html).toContain("Hybrid + rerank");
    expect(html).toContain("does not change the order");
    expect(html).toContain("0.73");
    expect(html).toContain("raw number");
  });

  it("is closed until opened, so the results keep the space", () => {
    const html = renderToStaticMarkup(<RelevanceHelp />);
    expect(html).not.toMatch(/<details[^>]*\sopen/);
  });

  it("sits in the search explorer, above the two columns", () => {
    const html = renderToStaticMarkup(<SearchExplorer />);
    const help = html.indexOf("What does the relevance % mean?");
    expect(help).toBeGreaterThan(-1);
    expect(help).toBeLessThan(html.indexOf('aria-label="Column A"'));
  });
});
