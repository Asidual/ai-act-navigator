import { useState } from "react";
import ArchitectureView from "./ArchitectureView";
import AskView from "./AskView";
import SearchExplorer from "./SearchExplorer";

const CORPUS_VERSION = "02024R1689-20260727";
const TABS = [
  { id: "architecture", label: "Architecture" },
  { id: "ask", label: "Ask" },
  { id: "search", label: "Search explorer" },
] as const;
type Tab = (typeof TABS)[number]["id"];

export default function App() {
  const [tab, setTab] = useState<Tab>("architecture");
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

      {/* Both views stay mounted, so switching tabs keeps their questions and results. */}
      {TABS.map((t) => (
        <div
          key={t.id}
          role="tabpanel"
          id={`panel-${t.id}`}
          aria-labelledby={`tab-${t.id}`}
          hidden={tab !== t.id}
        >
          {t.id === "ask" ? <AskView /> : t.id === "architecture" ? <ArchitectureView /> : <SearchExplorer />}
        </div>
      ))}

      <footer>
        <span>Informational, not legal advice.</span>
        <span>Corpus {CORPUS_VERSION}: AI Act as amended by the Digital Omnibus on AI.</span>
      </footer>
    </div>
  );
}
