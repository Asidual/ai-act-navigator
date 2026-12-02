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
| Ollama | 0.40 | local LLMs (golden-set generation; answers from milestone 1b) | https://ollama.com |

Reference machine: AMD Ryzen AI MAX PRO 390, Radeon 8050S iGPU, 48 GB RAM, Windows 11.
Embeddings and reranking run on CPU.

## 2. Python dependencies

`cd backend && uv sync` installs everything from `backend/uv.lock`, including:

- `pgembed` — embedded PostgreSQL 17.9 with pgvector 0.8.2 (Windows, Linux, macOS wheels);
  the database lives in `.pgdata/` at the repository root (git-ignored, ~75 MB after indexing).
- `torch` CPU build (from the PyTorch CPU index), `sentence-transformers`, `litellm`, FastAPI.

## 3. Models

Downloaded on first use into the Hugging Face cache (`~/.cache/huggingface/hub`) or Ollama's
store. Status as of the last update of this file:

| Model | Source | Size | Used for | Status |
|---|---|---|---|---|
| `intfloat/multilingual-e5-base` | Hugging Face (MIT) | 1.1 GB | embeddings (candidate) | downloaded |
| `BAAI/bge-m3` | Hugging Face (MIT) | ~2.3 GB | embeddings (candidate) | not yet |
| `BAAI/bge-reranker-v2-m3` | Hugging Face (Apache-2.0) | 2.2 GB | cross-encoder reranker | downloaded |
| `gemma4:26b` | Ollama | 18 GB | golden-set writer | already on the machine |
| `qwen3:30b` | Ollama | ~19 GB | golden-set blind judge | not yet (`ollama pull qwen3:30b`) |

The final embedder/reranker choice comes from the benchmark in `eval/results/README.md`.

## 4. Data

- Official texts are committed in `corpus/raw/` (fetched from the Publications Office Cellar
  API; see `corpus/ATTRIBUTION.md`). `uv run navigator corpus fetch` re-downloads and checks
  them against `corpus/manifest.json`.
- `corpus/processed/` and `.pgdata/` are generated, not committed.

## 5. From zero to a working search

```
cd backend
uv sync
uv run navigator corpus build
uv run navigator index build --embedder e5-base      # first run downloads the model
uv run navigator search "Who must carry out a fundamental rights impact assessment?" --lang en
```

## 6. Optional: Docker

`docker-compose.yml` starts Postgres + pgvector for machines that use Docker; then set
`DATABASE_URL=postgresql://navigator:navigator@localhost:5432/navigator` in `.env`.
The author's machine does not use Docker.
