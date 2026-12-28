import { createElement, useState, type ComponentType } from "react";
import ArchitectureView from "./ArchitectureView";
import AskView from "./AskView";
import ResultsView from "./ResultsView";
import SearchExplorer from "./SearchExplorer";
import ShowcaseNotice from "./ShowcaseNotice";
import { SHOWCASE } from "./replay";

const CORPUS_VERSION = "02024R1689-20260727";
type Tab = "architecture" | "ask" | "search" | "results";
// The static showcase replays recorded answers: no free search, and the measured results.
const TABS: { id: Tab; label: string }[] = SHOWCASE
  ? [
      { id: "ask", label: "Ask" },
      { id: "architecture", label: "Architecture" },
      { id: "results", label: "Results" },
    ]
  : [
      { id: "architecture", label: "Architecture" },
      { id: "ask", label: "Ask" },
      { id: "search", label: "Search explorer" },
    ];
const VIEWS: Record<Tab, ComponentType> = {
  architecture: ArchitectureView,
  ask: AskView,
  search: SearchExplorer,
  results: ResultsView,
};

export default function App() {
  const [tab, setTab] = useState<Tab>(TABS[0].id);
  return (
    <div className="page">
      <header className="masthead">
        <h1>AI Act Navigator</h1>
        <nav className="tabs" role="tablist" aria-label="View">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              role="tab"
              id={`tab-${t.id}`}
              aria-selected={tab === t.id}
              aria-controls={`panel-${t.id}`}
              className={tab === t.id ? "on" : ""}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </nav>
      </header>

      {SHOWCASE && <ShowcaseNotice />}

      {/* All views stay mounted, so switching tabs keeps their questions and results. */}
      {TABS.map((t) => (
        <div
          key={t.id}
          role="tabpanel"
          id={`panel-${t.id}`}
          aria-labelledby={`tab-${t.id}`}
          hidden={tab !== t.id}
        >
          {createElement(VIEWS[t.id])}
        </div>
      ))}

      <footer>
        <span>Informational, not legal advice.</span>
        <span>Corpus {CORPUS_VERSION}: AI Act as amended by the Digital Omnibus on AI.</span>
        {SHOWCASE && (
          <span>
            Legal texts © European Union, <a href="https://eur-lex.europa.eu/">eur-lex.europa.eu</a>; only the
            Official Journal is authentic.
          </span>
        )}
      </footer>
    </div>
  );
}
