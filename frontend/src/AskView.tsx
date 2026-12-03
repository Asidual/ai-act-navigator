import { useRef, useState, type FormEvent } from "react";
import { ApiError, type Hit, type Lang } from "./api";
import { ask, partialText, reasonText, splitCitations, splitTimings, type AnswerResult, type Grade } from "./ask";
import { canSearch, describeError, formatRelevance } from "./logic";

type Phase = "idle" | "searching" | "writing" | "done" | "error";

const EXAMPLES: Record<Lang, string[]> = {
  en: [
    "Who must carry out a fundamental rights impact assessment?",
    "When do the obligations for high-risk AI systems start to apply?",
  ],
  it: ["Quali pratiche di IA sono vietate?", "Quali obblighi hanno i deployer di sistemi ad alto rischio?"],
};

const MODEL_HINT = "Writing the answer with the local model; the first answer may take longer while it loads.";

function seconds(ms: number): string {
  return `${(ms / 1000).toFixed(1)} s`;
}

export default function AskView() {
  const [question, setQuestion] = useState("");
  const [lang, setLang] = useState<Lang>("en");
  const [phase, setPhase] = useState<Phase>("idle");
  const [hits, setHits] = useState<Hit[]>([]);
  const [text, setText] = useState("");
  const [result, setResult] = useState<AnswerResult | null>(null);
  const [error, setError] = useState("");
  const [retried, setRetried] = useState<string[] | null>(null);
  const [grade, setGrade] = useState<Grade | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const controller = useRef<AbortController | null>(null);

  const run = async (q: string) => {
    controller.current?.abort(); // a new question drops the stream of the previous one
    const own = new AbortController();
    controller.current = own;
    setPhase("searching");
    setHits([]);
    setText("");
    setResult(null);
    setError("");
    setRetried(null);
    setGrade(null);
    setSelected(null);
    try {
      await ask(
        { question: q, lang },
        (e) => {
          if (own.signal.aborted) return;
          if (e.event === "passages") {
            setHits(e.data.hits);
            setPhase("writing");
          } else if (e.event === "graded") setGrade(e.data);
          else if (e.event === "token") setText((prev) => prev + e.data.text);
          else if (e.event === "retry") {
            setRetried(e.data.problems);
            setText("");
          } else if (e.event === "final") {
            setResult(e.data);
            setHits(e.data.passages);
            setPhase("done");
          } else if (e.event === "error") {
            setText(""); // an unchecked draft must not stay on screen as if it were an answer
            setError(e.data.detail);
            setPhase("error");
          }
        },
        own.signal,
      );
    } catch (err) {
      if (own.signal.aborted) return;
      setText("");
      setError(err instanceof ApiError ? describeError(err.status, err.body) : (err as Error).message);
      setPhase("error");
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (canSearch(question)) void run(question.trim());
  };

  const cited = new Map((result?.citations ?? []).map((c) => [c.n, c]));
  const shownText = result ? (result.abstained ? "" : result.answer) : text;
  const busy = phase === "searching" || phase === "writing";
  const open = (n: number) => {
    setSelected(n);
    document.getElementById(`source-${n}`)?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  };

  return (
    <>
      <section className="toolbar">
        <form className="ask" onSubmit={submit}>
          <input
            className="question"
            type="search"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about the AI Act"
            aria-label="Question"
            maxLength={1000}
            autoFocus
          />
          <div className="lang" role="radiogroup" aria-label="Language of the provisions and the answer">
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
          <button type="submit" className="go" disabled={!canSearch(question)}>
            Ask
          </button>
        </form>
      </section>

      <main className="answer-layout">
        <section className="answer-card" aria-live="polite" aria-busy={busy}>
          {phase === "idle" && (
            <div className="intro">
              <p>
                Answers come only from the text of the AI Act. Every sentence cites the provision it
                rests on; when the provisions do not answer, the assistant says so.
              </p>
              <p className="examples">
                Try:{" "}
                {EXAMPLES[lang].map((ex) => (
                  <button
                    key={ex}
                    type="button"
                    className="example"
                    onClick={() => {
                      setQuestion(ex);
                      void run(ex);
                    }}
                  >
                    {ex}
                  </button>
                ))}
              </p>
            </div>
          )}
          {phase === "searching" && <p className="status">Finding the relevant provisions…</p>}
          {phase === "writing" && !text && (
            <p className="status">{grade ? MODEL_HINT : "Reading the retrieved provisions…"}</p>
          )}
          {retried && phase !== "done" && (
            <p className="status">
              The first draft failed the citation check ({retried.join("; ")}); rewriting it.
            </p>
          )}

          {shownText && (
            <p className="answer">
              {splitCitations(shownText).map((piece, i) =>
                "text" in piece ? (
                  <span key={i}>{piece.text}</span>
                ) : (
                  <button
                    key={i}
                    type="button"
                    className={selected === piece.cite ? "cite on" : "cite"}
                    title={cited.get(piece.cite)?.label ?? `Passage ${piece.cite}`}
                    onClick={() => open(piece.cite)}
                    disabled={piece.cite < 1 || piece.cite > hits.length}
                  >
                    {cited.get(piece.cite)?.label ?? piece.cite}
                  </button>
                ),
              )}
              {phase === "writing" && <span className="caret" aria-hidden="true" />}
            </p>
          )}

          {result && !result.abstained && result.coverage === "partial" && (
            <div className="partial" role="status">
              {partialText(result.missing)}
            </div>
          )}

          {result?.abstained && (
            <div className="abstain" role="status">
              <strong>{result.answer}</strong>
              <span>{reasonText(result.reason)}</span>
            </div>
          )}

          {phase === "error" && <p className="status error">{error}</p>}

          {result && (
            <p className="timings">
              <span>
                Search <strong>{seconds(splitTimings(result.timings_ms).search)}</strong>
              </span>
              {result.timings_ms.grade !== undefined && (
                <span>
                  Source check <strong>{seconds(splitTimings(result.timings_ms).check)}</strong>
                </span>
              )}
              {splitTimings(result.timings_ms).answer > 0 ? (
                <span>
                  Answer <strong>{seconds(splitTimings(result.timings_ms).answer)}</strong>
                </span>
              ) : null}
              <span>
                Best relevance <strong>{formatRelevance(result.top_relevance)}</strong>
              </span>
              {result.retried && <span>Rewritten once after the citation check</span>}
            </p>
          )}
          <p className="notice">Informational, not legal advice. Check the cited text before relying on it.</p>
        </section>

        <aside className="sources" aria-label="Retrieved provisions">
          <h2>Retrieved provisions</h2>
          {hits.length === 0 && <p className="status">The provisions found for the question appear here.</p>}
          <ol>
            {hits.map((hit, i) => {
              const n = i + 1;
              const citation = cited.get(n);
              const recital = hit.provision_id.includes("/rct_");
              const used = grade?.relevant ? grade.relevant.includes(n) : true;
              const isOpen = selected === n;
              return (
                <li
                  key={hit.chunk_id}
                  id={`source-${n}`}
                  className={[isOpen ? "open" : "", citation ? "is-cited" : "", used ? "" : "unused"].join(" ")}
                >
                  <button
                    type="button"
                    className="source-head"
                    aria-expanded={isOpen}
                    onClick={() => setSelected(isOpen ? null : n)}
                  >
                    <span className="source-n">{n}</span>
                    <span className="source-title">
                      <span className="source-label">{citation?.label ?? hit.heading.split(" › ").slice(1).join(" › ")}</span>
                      <span className="source-tags">
                        {citation && <span className="tag cited">Cited</span>}
                        {recital && <span className="tag">Not binding</span>}
                        {!used && (
                          <span className="tag" title="The check before the answer found this passage does not help answer the question">
                            Not used
                          </span>
                        )}
                        <span className="source-rel">relevance {formatRelevance(hit.relevance)}</span>
                      </span>
                    </span>
                  </button>
                  {isOpen && (
                    <div className="source-text">
                      <div className="heading">{hit.heading}</div>
                      <p>{hit.passage ? hit.passage.split("\n").slice(1).join("\n") : hit.text}</p>
                    </div>
                  )}
                </li>
              );
            })}
          </ol>
        </aside>
      </main>
    </>
  );
}
