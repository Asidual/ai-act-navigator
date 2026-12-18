# Interview demo: run sheet

About ten minutes on a shared screen: first the architecture, then live questions with their
times and their problems, some of them provoked on purpose. Design:
`docs/superpowers/specs/2026-12-17-demo-transparency-design.md`.

All numbers quoted below come from committed files; the golden set is synthetic (written and
judged by local models, audited by Claude agents, not reviewed by a person). Say so when you
quote one.

## Before the call (5 minutes)

From the repository root, three terminals:

```
ollama serve                                   # if it is not already running
cd backend && DEMO_FAULTS=true uv run uvicorn navigator.api.main:app   # PowerShell: $env:DEMO_FAULTS="true"; uv run uvicorn ...
cd frontend && npm run dev                     # http://localhost:5173
```

`DEMO_FAULTS=true` shows the "Provoke" switches and the fault scenarios; without it the API
refuses faults (HTTP 400) and the UI hides them.

The API loads the embedder, the reranker, the database pool and gemma4 as soon as it
starts, in the background (`API_PRELOAD`, on by default): wait for `preload: gemma4:26b
loaded in Ollama` in its log (about a minute) before the call. After every answer Ollama
keeps gemma4 loaded for 30 minutes (`ANSWER_KEEP_ALIVE`), so the questions in the call
start warm; after a longer pause, one question reloads it.

If the API fails to start with `Timeout starting server` from `pg_ctl`, embedded Postgres is
recovering after an unclean shutdown: wait for `.pgdata/log` to say `database system is
ready to accept connections`, stop it with
`backend/.venv/Lib/site-packages/pgembed/pginstall/bin/pg_ctl.exe -D .pgdata stop -m fast`,
and start the API again.

## 1. Architecture (3–4 minutes)

Architecture tab. Every figure on a block is read from the running system (`/v1/system`):
database counts, the manifest, the models Ollama has loaded.

1. **Built once**, left to right: Official texts (Cellar API, byte-exact files with sha256)
   → Provisions (parsed along the legal structure, same ids in English and Italian,
   cross-references resolved) → Chunks (one per paragraph or point, never a fixed size) →
   Postgres + pgvector (embedded, two tables, exact vector search).
2. Click **Chunks**: below, *A provision as stored* shows Article 50 chunk by chunk — the
   text that was embedded, the first numbers of its 768-dimension vector, the lexemes of
   its full-text vector, its cross-references, the act it comes from.
3. **Every question**: Dense + lexical → Rerank → Cross-ref expansion → LangGraph answer →
   Citation check. Click each one; read one "known limit" per block, with its source file.
4. **Answer graph**: the LangGraph nodes. Point at the loop: an invalid citation goes back
   to `generate` once, then the assistant abstains.

What to say: "Every block is a choice I measured. The reranker carries the quality and
costs the time; contextual retrieval helped dense search but nothing after the rerank, so
it is off; the relevance gate and the source check were measured and are off."

## 2. Live questions (5–6 minutes)

Ask tab. Each scenario fills the question and shows *What to watch* with its source.
While the answer runs, **Inside the answer** shows the LangGraph nodes as they start and
end (from LangGraph's own task stream) and the steps inside them, each with one line on
what happens and its live time: search, rerank, cross-references, prompt, the model
loading (cold) or reading the prompt, writing, the citation check, a rewrite. When the
answer arrives it folds into the path the graph took. Under each answer the **trace**: a
waterfall of the stages, the LLM calls (tokens as reported by Ollama, speed, cold or warm)
and the diagnostics.

| Scenario | What happens | Point to |
|---|---|---|
| A clean cited answer | Art. 5(1)(a) cited | the waterfall and the LLM row: ~2000 prompt tokens take ~5-6 s before the first token on the iGPU, then ~60 tok/s; passages arrive before the answer is written |
| On topic, but the law does not say | abstains | best relevance ≈ 0.7: the reranker measures topicality, not answerability |
| Off topic | abstains | relevance ≈ 0 everywhere |
| Two provisions, joined by a cross-reference | cites Art. 23(2) and Art. 79(1) | the expansion bar and its note |
| Italian: confident, but from the wrong provisions | answers from recitals | the "recitals only" warning; the known weakness: answered is not answered right |
| Provoked: an invalid citation | `[99]` appears, then the rewrite | live: check rejects the draft and the graph goes back to generate; then two LLM calls in the table, the "Provoked" line |
| Provoked: no rerank | faster, worse passages | compare the relevance of the passages with a normal run |
| Provoked: model down | clean error, no half answer | retrieval still worked; the answer never shows unchecked text |
| Provoked: cold model | long first token | live: the "model loading" step ticking; then the call marked cold — do it last, it reloads 18 GB |

The switches under **Provoke** can be combined with any question.

## 3. If they ask

- *Why so slow?* CPU reranker: rerank p50 11–12 s in fp32 on `dev`; phase D measured
  bfloat16 at 4.5 s with the same quality on `dev` (`eval/results/notes.md`, phase D).
- *Why not LangChain?* LangGraph runs the flow (state, branches, the retry loop,
  streaming); the RAG pieces are written by hand so that each one can be measured.
- *How do you know it works?* `eval/results/README.md`: recall@k, MRR, abstention,
  citation precision and recall, with 95 % intervals, on a frozen, synthetic golden set.
