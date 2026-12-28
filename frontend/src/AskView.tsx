import { useEffect, useRef, useState, type FormEvent } from "react";
import { ApiError, type Hit, type Lang } from "./api";
import {
  ask,
  partialNote,
  reasonText,
  splitCitations,
  splitTimings,
  type AnswerResult,
  type Grade,
} from "./ask";
import { reduceLive, startLive, type LiveState } from "./live";
import LiveProgress from "./LiveProgress";
import { SHOWCASE, skipWait } from "./replay";
import { canSearch, describeError, formatRelevance } from "./logic";
import { fetchScenarios, fetchSystem, type Scenario } from "./system";
import TracePanel from "./TracePanel";

const FAULT_LABELS: Record<string, string> = {
  bad_citation: "Invalid citation",
  no_rerank: "No rerank",
  cold_model: "Cold model",
  model_down: "Model down",
};

type Phase = "idle" | "searching" | "writing" | "done" | "error";

const EXAMPLES: Record<Lang, string[]> = {
  en: [
    "Who must carry out a fundamental rights impact assessment?",
    "When do the obligations for high-risk AI systems start to apply?",
  ],
  it: ["Quali pratiche di IA sono vietate?", "Quali obblighi hanno i deployer di sistemi ad alto rischio?"],
};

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
  // The fused list shown while the reranker runs: dimmed, marked, replaced by `passages`.
  const [provisional, setProvisional] = useState(false);
  const provisionalRef = useRef(false);
  // The LangGraph nodes and the steps inside them, as the events arrive (live.ts).
  const [live, setLive] = useState<LiveState | null>(null);
  const controller = useRef<AbortController | null>(null);
  // Interview demo: curated scenarios, and faults when the API runs in demo mode.
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [faultKeys, setFaultKeys] = useState<string[]>([]);
  const [faults, setFaults] = useState<string[]>([]);
  const [scenario, setScenario] = useState<Scenario | null>(null);
  const [sentFaults, setSentFaults] = useState<string[]>([]);

  useEffect(() => {
    const own = new AbortController();
    fetchScenarios(own.signal).then(setScenarios).catch(() => setScenarios([]));
    fetchSystem(own.signal)
      .then((f) => setFaultKeys(f.demo.keys))
      .catch(() => setFaultKeys([]));
    return () => own.abort();
  }, []);

  const markProvisional = (value: boolean) => {
    provisionalRef.current = value;
    setProvisional(value);
  };

  const run = async (q: string, qLang: Lang = lang, qFaults: string[] = faults) => {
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
    markProvisional(false);
    setLive(startLive(performance.now()));
    setSentFaults(qFaults);
    try {
      await ask(
        { question: q, lang: qLang, ...(qFaults.length ? { faults: qFaults } : {}) },
        (e) => {
          if (own.signal.aborted) return;
          const at = performance.now();
          setLive((s) => (s ? reduceLive(s, e, at) : s));
          if (e.event === "candidates") {
            setHits(e.data.hits);
            markProvisional(true);
          } else if (e.event === "passages") {
            setHits(e.data.hits);
            markProvisional(false);
            setPhase("writing");
          } else if (e.event === "graded") setGrade(e.data);
          else if (e.event === "token") setText((prev) => prev + e.data.text);
          else if (e.event === "retry") {
            setRetried(e.data.problems);
            setText("");
          } else if (e.event === "final") {
            setResult(e.data);
            setHits(e.data.passages);
            markProvisional(false);
            setPhase("done");
          } else if (e.event === "error") {
            setText(""); // an unchecked draft must not stay on screen as if it were an answer
            if (provisionalRef.current) setHits([]); // nor an order that was never reranked
            markProvisional(false);
            setError(e.data.detail);
            setPhase("error");
          }
        },
        own.signal,
      );
    } catch (err) {
      if (own.signal.aborted) return;
      setText("");
      if (provisionalRef.current) setHits([]);
      markProvisional(false);
      const detail = err instanceof ApiError ? describeError(err.status, err.body) : (err as Error).message;
      const at = performance.now();
      setLive((s) => (s ? reduceLive(s, { event: "error", data: { detail } }, at) : s));
      setError(detail);
      setPhase("error");
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    // Faults chosen by a scenario end with it; switches ticked by hand stay on.
    const own = scenario ? faults.filter((f) => !scenario.faults.includes(f)) : faults;
    setScenario(null);
    setFaults(own);
    if (canSearch(question)) void run(question.trim(), lang, own);
  };

  const play = (s: Scenario) => {
    const usable = s.faults.filter((f) => faultKeys.includes(f));
    setScenario(s);
    setQuestion(s.question);
    setLang(s.lang);
    setFaults(usable);
    void run(s.question, s.lang, usable);
  };

  const toggleFault = (key: string) =>
    setFaults((prev) => (prev.includes(key) ? prev.filter((f) => f !== key) : [...prev, key]));

  // Fault scenarios are listed only when the API can provoke them.
  const shownScenarios = scenarios.filter((s) => s.faults.every((f) => faultKeys.includes(f)));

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
        {!SHOWCASE && (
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
        )}
        {(shownScenarios.length > 0 || faultKeys.length > 0) && (
          <div className="demo-bar">
            {shownScenarios.length > 0 && (
              <div className="scenarios" role="group" aria-label="Demo scenarios">
                <span className="label">{SHOWCASE ? "Questions" : "Scenarios"}</span>
                {shownScenarios.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    className={[
                      "scenario",
                      scenario?.id === s.id ? "on" : "",
                      s.faults.length ? "provoked" : "",
                    ].join(" ")}
                    title={s.watch}
                    onClick={() => play(s)}
                  >
                    {s.title}
                  </button>
                ))}
              </div>
            )}
            {!SHOWCASE && faultKeys.length > 0 && (
              <div className="faults" role="group" aria-label="Provoke a fault (demo mode)">
                <span className="label">Provoke</span>
                {faultKeys.map((key) => (
                  <label key={key}>
                    <input type="checkbox" checked={faults.includes(key)} onChange={() => toggleFault(key)} />
                    <span>{FAULT_LABELS[key] ?? key}</span>
                  </label>
                ))}
              </div>
            )}
            {scenario && (
              <p className="watch">
                <strong>What to watch:</strong> {scenario.watch}
                <cite>Source: {scenario.source}</cite>
              </p>
            )}
          </div>
        )}
      </section>

      <main className="answer-layout">
        <section className="answer-card" aria-live="polite" aria-busy={busy}>
          {phase !== "idle" && sentFaults.length > 0 && (
            <p className="provoked-banner" role="status">
              Provoked on purpose (demo): {sentFaults.map((f) => FAULT_LABELS[f] ?? f).join(", ")}
            </p>
          )}
          {phase === "idle" && (
            <div className="intro">
              <p>
                Answers come only from the text of the AI Act. Every sentence cites the provision it
                rests on; when the provisions do not answer, the assistant says so.
              </p>
              {SHOWCASE && <p>Pick one of the recorded questions above.</p>}
              {!SHOWCASE && (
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
              )}
            </div>
          )}
          {SHOWCASE && scenario && phase !== "idle" && (
            <div className="asked">
              <p>{scenario.question}</p>
              {busy && (
                <button type="button" className="skip" onClick={skipWait}>
                  Skip the wait
                </button>
              )}
            </div>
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

          {result && partialNote(result) && (
            <div className="partial" role="status">
              {partialNote(result)}
            </div>
          )}

          {result?.abstained && (
            <div className="abstain" role="status">
              <strong>{result.answer}</strong>
              <span>{reasonText(result.reason)}</span>
            </div>
          )}

          {phase === "error" && <p className="status error">{error}</p>}

          {live && phase !== "idle" && <LiveProgress key={live.sentAt} live={live} />}

          {result && (
            <p className="timings">
              {result.marks_ms?.first_passages_ms !== undefined && (
                <span>
                  Passages after <strong>{seconds(result.marks_ms.first_passages_ms)}</strong>
                </span>
              )}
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
          {result && <TracePanel result={result} />}
          <p className="notice">Informational, not legal advice. Check the cited text before relying on it.</p>
        </section>

        <aside className="sources" aria-label="Retrieved provisions">
          <h2>Retrieved provisions</h2>
          {hits.length === 0 && <p className="status">The provisions found for the question appear here.</p>}
          {provisional && (
            <p className="provisional-note" role="status">
              Provisional order — re-ranking…
            </p>
          )}
          <ol className={provisional ? "provisional" : undefined}>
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
                        {!provisional && (
                          <span className="source-rel">relevance {formatRelevance(hit.relevance)}</span>
                        )}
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
