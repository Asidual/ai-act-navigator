import { useState, type FormEvent } from "react";
import type { Hit, Lang } from "./api";
import SearchColumn, { type ColumnSettings, type SubmittedQuery } from "./SearchColumn";
import { canSearch, parseK } from "./logic";

const CORPUS_VERSION = "02024R1689-20260727";

const DEFAULTS: [ColumnSettings, ColumnSettings] = [
  { mode: "hybrid_rerank", contextual: false, candidates: 50, relevance: true },
  { mode: "dense", contextual: true, candidates: 50, relevance: true },
];

export default function App() {
  const [question, setQuestion] = useState("");
  const [lang, setLang] = useState<Lang>("en");
  const [kText, setKText] = useState("8");
  const k = parseK(kText, 8);
  const [submitted, setSubmitted] = useState<SubmittedQuery | null>(null);
  const [settings, setSettings] = useState(DEFAULTS);
  const [hits, setHits] = useState<[Hit[], Hit[]]>([[], []]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!canSearch(question)) return;
    setSubmitted((prev) => ({ q: question.trim(), lang, k, seq: (prev?.seq ?? 0) + 1 }));
  };
  const setColumn = (i: 0 | 1, s: ColumnSettings) =>
    setSettings((prev) => (i === 0 ? [s, prev[1]] : [prev[0], s]));
  const setColumnHits = (i: 0 | 1, h: Hit[]) =>
    setHits((prev) => (i === 0 ? [h, prev[1]] : [prev[0], h]));

  return (
    <div className="page">
      <header>
        <h1>
          AI Act Navigator <span>Search explorer</span>
        </h1>
        <form className="ask" onSubmit={submit}>
          <input
            className="question"
            type="search"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about the AI Act, in English or Italian"
            aria-label="Question"
            maxLength={1000}
            autoFocus
          />
          <div className="lang" role="radiogroup" aria-label="Language of the provisions">
            {(["en", "it"] as const).map((l) => (
              <button
                key={l}
                type="button"
                role="radio"
                aria-checked={lang === l}
                className={lang === l ? "on" : ""}
                onClick={() => setLang(l)}
              >
                {l.toUpperCase()}
              </button>
            ))}
          </div>
          <label className="k">
            Results{" "}
            <input
              type="number"
              min={1}
              max={50}
              value={kText}
              onChange={(e) => setKText(e.target.value)}
              onBlur={() => setKText(String(k))}
            />
          </label>
          <button type="submit" className="go" disabled={!canSearch(question)}>
            Search
          </button>
        </form>
      </header>

      <main className="columns">
        {([0, 1] as const).map((i) => (
          <SearchColumn
            key={i}
            label={i === 0 ? "A" : "B"}
            otherLabel={i === 0 ? "B" : "A"}
            query={submitted}
            settings={settings[i]}
            onSettings={(s) => setColumn(i, s)}
            otherHits={hits[i === 0 ? 1 : 0]}
            onHits={(h) => setColumnHits(i, h)}
          />
        ))}
      </main>

      <footer>
        <span>Informational, not legal advice.</span>
        <span>
          Corpus {CORPUS_VERSION}: AI Act as amended by the Digital Omnibus on AI.
        </span>
      </footer>
    </div>
  );
}
