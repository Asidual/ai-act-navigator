// The blocks of the Architecture tab: what each does, its technology, its known limits.
// Live numbers come from GET /v1/system (`facts`); limits cite the file that measured them.
import { formatBytes, shortModel, total, type SystemFacts } from "./system";

export type Lane = "once" | "query";

export interface Block {
  id: string;
  lane: Lane;
  title: string;
  tech: string;
  /** One or two live figures for the block face. */
  figures: (f: SystemFacts) => string[];
  what: string;
  details: (f: SystemFacts) => [string, string][];
  limits: { text: string; source: string }[];
  /** Opens the stored-provision view. */
  drill?: boolean;
}

const embedding = (f: SystemFacts) =>
  f.index.embeddings.find((e) => e.model === f.models.embedder) ?? f.index.embeddings[0];

export const BLOCKS: Block[] = [
  {
    id: "sources",
    lane: "once",
    title: "Official texts",
    tech: "Publications Office Cellar API",
    figures: (f) => [
      `${new Set(f.corpus.acts.map((a) => a.celex)).size} acts`,
      `${new Set(f.corpus.acts.map((a) => a.lang)).size} languages`,
    ],
    what:
      "The AI Act as amended by the Digital Omnibus on AI (consolidated text) and the recitals of both acts, fetched as XML/HTML from the Cellar API — never scraped from EUR-Lex. Every raw file is committed byte for byte, with its sha256 in corpus/manifest.json; a changed upstream file stops the build.",
    details: (f) =>
      f.corpus.acts.map((a) => [`${a.celex} (${a.lang})`, `sha256 ${a.sha256}… · fetched ${a.fetched_at}`]),
    limits: [
      {
        text: "One snapshot (2026-07-27). A later amendment is a new version to ingest, not an update in place.",
        source: "docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md §4",
      },
    ],
  },
  {
    id: "provisions",
    lane: "once",
    title: "Provisions",
    tech: "Parsers (lxml) · cross-references",
    figures: (f) => [
      `${total(f.corpus.counts, "provisions", { lang: "en" }).toLocaleString("en-US")} EN`,
      `${total(f.corpus.counts, "provisions", { lang: "it" }).toLocaleString("en-US")} IT`,
    ],
    what:
      "The consolidated text is split into articles, paragraphs, points and annex sections, keeping the marker of the act each fragment comes from (▼B original, ▼M1 Omnibus). English and Italian share the same ids, so a citation is the same in both languages. Cross-references (\"referred to in Article 6(2)\") are parsed and resolved to provision ids.",
    details: (f) =>
      f.corpus.counts.map((c) => [`${c.lang.toUpperCase()} ${c.kind}`, `${c.provisions} provisions`]),
    limits: [
      {
        text: "EN and IT reference sets are identical for 1299 of 1375 provisions; the rest differ in granularity.",
        source: "docs/STATUS.md, facts measured",
      },
    ],
  },
  {
    id: "chunks",
    lane: "once",
    title: "Chunks",
    tech: "Structure-aware chunker",
    figures: (f) => [`${total(f.corpus.counts, "chunks").toLocaleString("en-US")} chunks`, "no fixed size"],
    what:
      "One chunk per paragraph or point, never cut at a fixed length. Each keeps its heading chain and the lead-in of its paragraph, without which \"(f) the measures…\" means nothing. The heading + text is what gets embedded and indexed.",
    details: (f) => f.corpus.counts.map((c) => [`${c.lang.toUpperCase()} ${c.kind}`, `${c.chunks} chunks`]),
    limits: [
      {
        text: "A contextual line per chunk (written by gemma4) lifted dense recall@5 0.51 → 0.65 on dev, but nothing once reranked: not adopted.",
        source: "eval/results/notes.md, contextual ablation",
      },
    ],
    drill: true,
  },
  {
    id: "store",
    lane: "once",
    title: "Postgres + pgvector",
    tech: "Embedded Postgres 17 (pgembed), no Docker",
    figures: (f) => {
      const e = embedding(f);
      return [e ? `${e.dimensions}-dim vectors` : "no index", formatBytes(f.index.table_bytes.chunks + f.index.table_bytes.embeddings)];
    },
    what:
      "Two tables: chunks (text, ids, cross-references, a tsvector for full text) and embeddings (one vector per chunk and per model, so several indexes live side by side). Vector search is exact: a few thousand rows do not need an approximate index. No separate vector database.",
    details: (f) => [
      ["Database", f.index.database],
      ...f.index.embeddings.map((e): [string, string] => [`Index ${e.model}`, `${e.vectors} vectors × ${e.dimensions}`]),
      ["Vector search", f.index.vector_search],
      ["Lexical search", f.index.lexical_search],
      ["Table chunks", formatBytes(f.index.table_bytes.chunks)],
      ["Table embeddings", formatBytes(f.index.table_bytes.embeddings)],
    ],
    limits: [
      {
        text: "The API borrows connections from a pool of at most 4, but one local model and a CPU reranker still make concurrent questions queue.",
        source: "docs/ROADMAP.md, questions this project invites",
      },
    ],
    drill: true,
  },
  {
    id: "hybrid",
    lane: "query",
    title: "Dense + lexical",
    tech: "multilingual-e5-base · Postgres full text · RRF",
    figures: (f) => [`top ${f.settings.candidates} fused`, shortModel(f.models.embedder)],
    what:
      "The question is embedded (E5, 'query:' prefix) and compared by cosine; in parallel Postgres full text ranks by term frequency normalised by length. Reciprocal rank fusion merges the two lists; the top candidates go to the reranker. These candidates are streamed to the UI at once, as a provisional list.",
    details: (f) => [
      ["Embedder", f.models.embedder],
      ["Candidates", String(f.settings.candidates)],
    ],
    limits: [
      {
        text: "Cosine is compressed: 0.85–0.88 for answerable questions, still 0.73 for 'capital of France'. The UI never shows it as a percentage.",
        source: "docs/MODELS.md, embedder",
      },
      {
        text: "Unnormalised ts_rank_cd favoured long list chunks; normalising by length took lexical recall@5 0.14 → 0.49 on dev.",
        source: "docs/STATUS.md, known weak cases",
      },
    ],
  },
  {
    id: "rerank",
    lane: "query",
    title: "Rerank",
    tech: "bge-reranker-v2-m3 cross-encoder, CPU",
    figures: (f) => [f.models.reranker.replace("bge-reranker-v2-m3", "bge-v2-m3") || "fp32", "slowest stage"],
    what:
      "A cross-encoder reads question and passage together and scores each pair 0–1; that score orders the passages and is the relevance % in the UI. It carries the quality: dev recall@5 0.61 hybrid → 0.81 with the rerank.",
    details: (f) => [
      ["Reranker key", f.models.reranker],
      ["Pairs per question", String(f.settings.candidates)],
    ],
    limits: [
      {
        text: "The slowest stage on CPU: rerank p50 11–12 s in fp32, 4.5 s in bfloat16 (same weights, same quality by the phase D rule on dev).",
        source: "eval/results/notes.md, phase D",
      },
      {
        text: "It scores topicality, not answerability: an on-topic question the law does not answer still gets ~0.7.",
        source: "docs/ROADMAP.md, questions this project invites",
      },
    ],
  },
  {
    id: "expand",
    lane: "query",
    title: "Cross-ref expansion",
    tech: "Parsed cross-references, pin top 3",
    figures: (f) => [f.settings.search_expand ?? "off", (f.settings.search_expand_langs ?? []).join(", ").toUpperCase() || "—"],
    what:
      "After the rerank, the provision that each of the top 3 passages refers to is placed right after it. A multi-hop question (\"the importer must… as in Article 79\") then sees both provisions.",
    details: (f) => [
      ["Setting", f.settings.search_expand ?? "off"],
      ["Languages", (f.settings.search_expand_langs ?? []).join(", ")],
    ],
    limits: [
      {
        text: "test English multi-hop recall@5 0.522 → 0.573; the gain is only on questions built from cross-references. Italian was never measured, so it is off there.",
        source: "eval/results/notes.md, phase C",
      },
    ],
  },
  {
    id: "graph",
    lane: "query",
    title: "LangGraph answer",
    tech: "gemma4:26b on Ollama (iGPU), LiteLLM",
    figures: (f) => [
      shortModel(f.models.answer_model),
      f.models.answer_model_loaded === null ? "Ollama off" : f.models.answer_model_loaded ? "loaded" : "not loaded",
    ],
    what:
      "A LangGraph state graph: retrieve → (relevance gate) → (source check) → generate → citation check → finalize. The model writes only from the passages it is given, a [n] citation on every claim, or says the provisions do not answer. Tokens stream to the UI as they are written.",
    details: (f) => [
      ["Answer model", f.models.answer_model],
      ["Passages given", String(f.settings.passages)],
      ["Relevance gate", f.settings.answer_threshold ? String(f.settings.answer_threshold) : "off (0)"],
      ["Source check", f.settings.answer_grade],
      ["Judge (eval only)", f.models.judge_model],
    ],
    limits: [
      {
        text: "The relevance gate and the source check were measured and are off: the gate cannot separate on-topic unanswerables, and the check lost on test.",
        source: "eval/results/notes.md",
      },
    ],
  },
  {
    id: "check",
    lane: "query",
    title: "Citation check",
    tech: "Deterministic, one rewrite",
    figures: () => ["every [n] shown?", "1 rewrite max"],
    what:
      "Every [n] must point to a passage that was shown. If not, the graph sends the problems back to the model for one rewrite; a second failure becomes an abstention. Nothing unchecked reaches the reader.",
    details: () => [
      ["Rewrites", "1, then abstention"],
      ["Natural rate", "1 rewrite in 258 dev answers (3 runs)"],
    ],
    limits: [
      {
        text: "A valid citation points to a shown passage; it does not prove the passage supports the sentence. The faithfulness judge built for that is not validated (kappa below 0.6).",
        source: "eval/results/notes.md, judge",
      },
    ],
  },
];

export const GRAPH_NODES = ["retrieve", "gate", "grade", "generate", "check", "finalize"] as const;
