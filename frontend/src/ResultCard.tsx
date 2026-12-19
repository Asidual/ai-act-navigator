import { useState } from "react";
import type { Hit } from "./api";
import { formatCosine, formatRelevance } from "./logic";

interface Props {
  hit: Hit;
  otherRank?: number;
  otherLabel: string;
}

export default function ResultCard({ hit, otherRank, otherLabel }: Props) {
  const [open, setOpen] = useState(false);
  const relevance = hit.relevance;
  return (
    <li className="hit">
      <div
        className="hit-relevance"
        title="Relevance: cross-encoder bge-reranker-v2-m3, the question and this chunk read together (see “What does the relevance % mean?” above)"
      >
        <span className={relevance === null ? "pct pct-none" : "pct"}>
          {formatRelevance(relevance)}
        </span>
        <span className="bar" aria-hidden="true">
          <span style={{ width: `${Math.round((relevance ?? 0) * 100)}%` }} />
        </span>
      </div>
      <div className="hit-body">
        <div className="hit-head">
          <span className="rank">#{hit.rank}</span>
          <span className="pid">{hit.provision_id}</span>
          {otherRank !== undefined && (
            <span className="shared" title={`Also returned by column ${otherLabel} at rank ${otherRank}`}>
              ↔ {otherLabel} #{otherRank}
            </span>
          )}
        </div>
        <div className="heading">{hit.heading}</div>
        <button
          type="button"
          className={open ? "passage open" : "passage"}
          aria-expanded={open}
          onClick={() => setOpen(!open)}
        >
          {hit.text}
        </button>
        <div className="scores">
          <span title="Raw embedding similarity; not a percentage. Unrelated questions still score about 0.73">
            cosine {formatCosine(hit.cosine)}
          </span>
          <span title="The score this mode ranks by">rank score {hit.score.toFixed(3)}</span>
        </div>
      </div>
    </li>
  );
}
