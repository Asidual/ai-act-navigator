# Setup on a new machine

Everything this project downloads or installs, so it can be reproduced on another PC.
Update this file whenever a model, tool or dataset is added.

All of it is free. Nothing needs Docker, administrator rights or a paid account.

## 1. Tools

| Tool | Version used | Why | Install |
|---|---|---|---|
| Git | 2.55 | source control | https://git-scm.com |
| Python | 3.13 | runtime | managed by uv (`uv python install 3.13`) |
| uv | 0.12 | Python packages and virtualenv | https://docs.astral.sh/uv/ |
| Node.js + npm | 24.19 / 11.17 | web UI (Vite + React + TypeScript in `frontend/`) | https://nodejs.org (or `winget install OpenJS.NodeJS.LTS`) |
| Ollama | 0.40.19 | local LLMs (golden-set generation, chunk contexts; answers from milestone 1b) | https://ollama.com (or `winget install Ollama.Ollama`) |

Reference machine: AMD Ryzen AI MAX PRO 390, Radeon 8050S iGPU, 48 GB RAM, Windows 11.
Embeddings and reranking run on CPU. Ollama runs on the iGPU through ROCm (`gfx1151`,
~40 GB of shared memory): check `ollama ps` shows `100% GPU`. If the Ollama log says
`library=cpu` only, the install is missing its GPU backends: `lib\ollama` must contain
`rocm_v7_1` and `vulkan`; reinstall or `winget upgrade Ollama.Ollama` (0.40.14 lacked them
here). On GPU, `gemma4:26b` and the judge generate ~50-60 tokens/s, but they do not fit
in memory together: each switch reloads a model (~25-40 s), so the golden generator
groups its calls by model.

## 2. Python dependencies

`cd backend && uv sync` installs everything from `backend/uv.lock`, including:

- `pgembed` — embedded PostgreSQL 17.9 with pgvector 0.8.2 (Windows, Linux, macOS wheels);
  the database lives in `.pgdata/` at the repository root (git-ignored, ~75 MB after indexing).
  After an unclean shutdown (power loss, crash) the next start runs crash recovery, which can
  take ~35 s here: the first command may fail with `pg_ctl ... start timed out after 10
  seconds` while recovery is still running. Wait for `database system is ready to accept
  connections` in `.pgdata/log`, then run the command again; nothing needs repairing.
- `psycopg` with its connection pool (`psycopg_pool`): the API borrows a connection for each
  query, and a connection the server dropped is replaced.
- `torch` CPU build (from the PyTorch CPU index), `sentence-transformers`, `litellm`, FastAPI.
- Optional, for the ONNX reranker keys (`bge-reranker-v2-m3-onnx`, `-onnx-int8`):
  `uv sync --extra onnx` adds `onnxruntime` 1.32 and `onnx` 1.23 (~60 MB). Not
  `sentence-transformers[onnx]`: its `optimum-onnx` needs transformers < 4.58, this
  project runs transformers 5. A plain `uv sync` removes the extra again.

## 3. Models

Downloaded on first use into the Hugging Face cache (`~/.cache/huggingface/hub`) or Ollama's
store. Status as of the last update of this file:

| Model | Source | Size | Used for | Status |
|---|---|---|---|---|
| `intfloat/multilingual-e5-base` | Hugging Face (MIT) | 1.1 GB | embeddings (candidate) | downloaded |
| `BAAI/bge-m3` | Hugging Face (MIT) | ~2.3 GB (4.3 GB in the cache on Windows) | embeddings, tried on `dev`, not adopted (optional) | removed 2026-12-21 |
| `BAAI/bge-reranker-v2-m3` | Hugging Face (Apache-2.0) | 2.2 GB | cross-encoder reranker | downloaded |
| `gemma4:26b` | Ollama | 18 GB | cited answers, golden-set writer, contextual retrieval | already on the machine (`ollama pull gemma4:26b`) |
| `qwen3:30b-a3b-instruct-2507-q4_K_M` | Ollama | ~18 GB | golden-set blind judge (no thinking) | downloaded (`ollama pull qwen3:30b-a3b-instruct-2507-q4_K_M`) |
| `qwen3:30b` | Ollama | ~19 GB | not used: this tag always reasons (500-800 tokens per call, ignores `think=false`) | removed |

**Reranker exported to ONNX** (only for the ONNX keys, after `uv sync --extra onnx`):
`uv run navigator index export-reranker` (~2 minutes) exports `BAAI/bge-reranker-v2-m3`
from the Hugging Face cache to ONNX on this machine and quantizes it to int8 (dynamic,
AVX-512 VNNI). Nothing is downloaded from a third party. Files, outside the repository, in
`~/.cache/navigator/models/bge-reranker-v2-m3-onnx/` (setting `models_dir`):
`onnx/model.onnx` + `.data` (fp32, 2.3 GB), `onnx/model_qint8_avx512_vnni.onnx` + `.data`
(int8, 0.57 GB), the tokenizer (17 MB). Not kept on the reference machine (removed
2026-12-21): the default reranker key, `-bf16`, does not use them.

The final embedder/reranker choice comes from the benchmark in `eval/results/README.md`.
What each model is, how it is configured here and how fast it runs: `docs/MODELS.md`.

## 4. Data

- Official texts are committed in `corpus/raw/` (fetched from the Publications Office Cellar
  API; see `corpus/ATTRIBUTION.md`). `uv run navigator corpus fetch` re-downloads and checks
  them against `corpus/manifest.json`.
- `corpus/contexts/ollama_chat_gemma4-26b.jsonl` holds one generated context per chunk (2583),
  each with the sha256 of its chunk text; committed, so the `+ctx` index can be rebuilt without
  Ollama. Regenerating it takes about 1 hour on the reference iGPU
  (`uv run navigator corpus contextualize`, resumable).
- `corpus/processed/` and `.pgdata/` are generated, not committed.

## 5. From zero to a working search

```
cd backend
uv sync
uv run navigator corpus build
uv run navigator index build --embedder e5-base      # first run downloads the model
uv run navigator search "Who must carry out a fundamental rights impact assessment?" --lang en
```

Optional, to repeat the `bge-m3` comparison (downloads the model, ~7 min on CPU):
`uv run navigator index build --embedder bge-m3`, then `uv run navigator eval retrieval
--split dev --embedder bge-m3 --stages`.

Optional, the contextual index (`e5-base+ctx`, ~3 min on CPU) from the committed contexts:

```
uv run navigator index build --embedder e5-base --contexts ../corpus/contexts/ollama_chat_gemma4-26b.jsonl
uv run navigator eval retrieval --split dev --contextual
```

## 6. Cited answers

Needs Ollama running with `gemma4:26b` pulled (section 3). The first answer loads the model
(tens of seconds); then about 10 s of retrieval (the rerank, on CPU) plus 5-15 s of writing.

```
uv run navigator ask "Who must carry out a fundamental rights impact assessment?" --lang en
uv run navigator eval answers --split dev          # ~20 min; -> eval/results/answers/
uv run navigator eval tune-gate --run ../eval/results/answers/dev-gemma4-26b-c50.json
```

The relevance gate (`ANSWER_THRESHOLD`, default in `backend/navigator/config.py`) is the
best reranker score below which the assistant abstains without calling the model; it is
tuned on `dev` with `eval tune-gate`. `ANSWER_GRADE` (or `--grade` on `ask` and
`eval answers`) sets the source check: one more call to the model reads the question and
the passages. `off` (default) skips it; `filter` drops the passages that do not help and
abstains when none answers; `partial` also answers as explicitly partial ("the provisions
do not say ..."). `ANSWER_MODEL` picks another local model. LiteLLM is loaded with
`LITELLM_LOCAL_MODEL_COST_MAP=True`, so it makes no network call at start-up.
After an API answer Ollama keeps the answer model loaded for `ANSWER_KEEP_ALIVE` (default
`30m`, Ollama's own default is 5 minutes): loading it again takes ~30-35 s here. Eval runs
and the judge keep Ollama's default. When the API starts it loads the embedder, the
reranker, the database pool and the answer model in the background (`API_PRELOAD`, default
`true`; the log says `preload: ... ready` and `preload: gemma4:26b loaded`), so the first
question does not wait for them; `API_PRELOAD=false` starts light (about 18 GB less in
memory until a question needs the model).

## 7. Web UI: Architecture, Ask and Search explorer

Three tabs: **Architecture** (the pipeline with live figures from `/v1/system`, and one
provision as stored), **Ask** (a cited answer that streams in, citations that open the provision text,
abstention when the texts do not answer) and **Search explorer** (one question against two
retrieval configurations side by side, with each source's relevance). Two terminals:

```
cd backend && uv run uvicorn navigator.api.main:app     # API on :8000
cd frontend && npm install && npm run dev               # UI on http://localhost:5173
```

The Vite dev server forwards `/v1/*` to the API. Columns with contexts on need the `+ctx`
index (section 5). The Ask tab needs Ollama (section 6); without it the tab says how to start
it. `npm test` runs the unit tests, `npm run build` type-checks and builds.

Interview demo (`docs/DEMO.md`): start the API with `DEMO_FAULTS=true` (PowerShell:
`$env:DEMO_FAULTS="true"`) to show the scenarios that provoke faults and the "Provoke"
switches in Ask. Off by default; without it the API refuses faults. Nothing to download.

Request traces: start the API with `TRACE_LOG=logs/traces.jsonl` (PowerShell:
`$env:TRACE_LOG="logs/traces.jsonl"`; a relative path is from the folder the API starts in)
to append one JSON line per `/v1/ask` answer: settings (search, source check, demo faults),
answer-prompt version, chunks shown, what the source check kept, provisions cited, step
timings, the answer-model calls with the tokens Ollama reported (the source check's call
has its time only), diagnostics, errors. The question is kept, the answer text is not.
Off by default, and blank, `off`, `none`, `false` or `0` keep it off; `logs/` is
git-ignored. A trace that cannot be made or written is logged and dropped, never costs the
answer. A stand-in for Langfuse, which needs Docker. Nothing to download.

## 8. Optional: Docker

`docker-compose.yml` starts Postgres + pgvector for machines that use Docker; then set
`DATABASE_URL=postgresql://navigator:navigator@localhost:5432/navigator` in `.env`.
The author's machine does not use Docker.
