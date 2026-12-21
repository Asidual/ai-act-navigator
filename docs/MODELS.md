# Models

Every model this project uses, tried or rejected, with what it does here and how it
behaves on the reference machine (AMD Ryzen AI MAX PRO 390, Radeon 8050S iGPU, 48 GB RAM,
Windows 11). All run locally and cost nothing; none is called through a paid API.

Architecture figures come from the model files on this machine (`ollama show --verbose`,
the Hugging Face `config.json` and `model.safetensors` header). Speeds and scores come from
`docs/STATUS.md` and `eval/results/`; they are measurements on this machine, not vendor
figures. Release dates and the stronger alternatives come from the publishers' pages
and are listed under Sources. Download sizes and install commands are in `docs/SETUP.md`.

Update this file whenever a model is added, replaced or removed.

## At a glance

| Model | Released | Role here | Runs on | Size on disk | License | Status |
|---|---|---|---|---|---|---|
| `intfloat/multilingual-e5-base` | May 2023 | embeddings (dense search) | CPU, sentence-transformers | 1.1 GB | MIT | in use (default) |
| `BAAI/bge-reranker-v2-m3` | March 2024 | cross-encoder reranker; relevance % in the UI | CPU, sentence-transformers (bfloat16) | 2.2 GB | Apache-2.0 | in use (default, key `-bf16`) |
| `gemma4:26b` | 31 March 2026 | golden-set writer; chunk contexts; answers from milestone 1b | iGPU, Ollama | 18 GB | Apache-2.0 | in use |
| `qwen3:30b-a3b-instruct-2507-q4_K_M` | 29-30 July 2025 | blind judge of the golden set | iGPU, Ollama | 18 GB | Apache-2.0 | in use |
| `BAAI/bge-m3` | 30 January 2024 | embeddings (alternative to e5) | CPU | ~2.3 GB | MIT | tried on `dev` 2026-12-20, not adopted; removed |
| `qwen3:30b` | April 2025 | was the judge | iGPU, Ollama | ~19 GB | Apache-2.0 | rejected, removed |
| `hash-64` | — | deterministic stand-in embedder for tests | CPU, no download | — | project code | tests only |

Release dates: e5-base is the date its weights were first uploaded to Hugging Face (the
technical report followed in 2024); bge-reranker-v2-m3 is the month BAAI announced the
rerankers built on bge-m3 (the announcement does not name the model, so the month is
likely but not confirmed); gemma4 is Google's release log (announced 2 April 2026); the
Qwen3 2507 date differs by a day between sources (time zones); `qwen3:30b` is the first
Qwen3 release, from memory and not checked.

## Embedder: `intfloat/multilingual-e5-base` (key `e5-base`)

- **Architecture:** XLM-RoBERTa base encoder, 12 layers, hidden size 768,
  278 M parameters (float32), vocabulary 250 002 tokens (multilingual, covers English and
  Italian).
- **Output:** 768-dimension vectors, L2-normalised; stored in pgvector and compared by
  cosine distance.
- **Input limit:** 512 tokens (`max_seq_length`); the longest chunk is 397 tokens with its
  heading, so nothing is cut.
- **Usage rules:** E5 expects prefixes: documents are embedded as `passage: …`, questions
  as `query: …` (`navigator/index/embed.py`).
- **Indexes:** `e5-base` (heading + chunk text) and `e5-base+ctx` (a generated context line
  + heading + chunk text).
- **Speed (CPU):** 2583 chunks in 129 s (+35 s model load); the `+ctx` index in 177 s; one
  question in ~30-40 ms; dense search p50 39 ms on the `dev` split.
- **Quality (dev, synthetic golden set):** dense recall@5 0.51, with contexts 0.65.
- **Caveat:** cosine values are compressed in a narrow band: 0.85-0.88 for questions the
  corpus answers, still 0.73-0.74 for an unrelated question ("What is the capital of
  France?"). The UI therefore shows cosine as a raw number, never as a percentage.


## Embedder: `BAAI/bge-m3` (key `bge-m3`), tried, not adopted

- **Architecture:** XLM-RoBERTa large encoder (the model the reranker is built on), dense
  output only here (no sparse or multi-vector), 1024-dimension vectors, L2-normalised; no
  prefixes.
- **Speed (CPU):** 2583 chunks in 359 s (+72 s model load); one question p50 82 ms on
  the `dev` run (e5-base: 23 ms); the eval process held 3.7 GB resident with it and the
  reranker loaded.
- **Quality (dev, golden v4, synthetic):** with the reranker, recall@5 Italian 0.691
  (e5-base 0.694), English 0.714 (same). It finds more Italian multi-hop provisions among
  the candidates and fewer factual ones; it failed the Italian gate fixed before the run
  (`eval/results/notes.md`, Italian diagnosis).
- **Disk:** took 4.3 GB in the Hugging Face cache here (Windows without symlinks stores
  files twice); removed on 2026-12-21 with its vectors in the local database. To try it
  again: `navigator index build --embedder bge-m3` downloads it.
## Reranker: `BAAI/bge-reranker-v2-m3` (default key `bge-reranker-v2-m3-bf16`)

- **Architecture:** cross-encoder on XLM-RoBERTa large (from bge-m3), 24 layers, hidden
  size 1024, 568 M parameters (float32), a single output label.
- **Output:** one score per (question, passage) pair; sentence-transformers applies a
  sigmoid for a single-label model, so scores are 0-1. Used as the ranking in
  `hybrid_rerank` and as the **relevance %** in the search explorer.
- **Input limit:** the model accepts up to 8192 positions; the project caps pairs at 512
  tokens (`max_length=512`), enough for the longest chunk plus a question.
- **Speed (CPU):** fp32 ~12.5 s for 50 candidates (p50 13.5 s in the first `dev` runs, 10.7 s
  on `test` in phase D), p50 6.4 s for 20 candidates; scoring the 8 shown results for
  relevance takes 0.8-3.2 s. **bfloat16 (the default since 2026-12-17): rerank p50 4.3 s,
  p95 5.3 s on `test`** (50 candidates), with the same recall@5 and MRR as fp32.
- **Quality (dev, synthetic golden set):** hybrid + rerank recall@5 0.81 (50 candidates),
  0.77 (20 candidates), the best configuration so far.
- **Separation:** 0.73-0.99 for passages that answer the question, 0.00 for an unrelated
  question.
- **Ways to run it (phase D keys, same weights):** `bge-reranker-v2-m3` (PyTorch fp32,
  batch 16, the reference), `-b32` / `-b50` (batch size), `-t24` (24 threads instead of
  torch's 12), `-bf16` (bfloat16 weights), `-int8` (PyTorch dynamic int8 on the Linear
  layers), `-onnx` (ONNX Runtime fp32) and `-onnx-int8` (ONNX Runtime, dynamic int8). The
  ONNX files are exported locally (`navigator index export-reranker`, see `docs/SETUP.md`;
  removed from this machine on 2026-12-21, since no default key uses them);
  ONNX fp32 gives the same scores as PyTorch fp32 (largest difference 0.0000 on a padded
  batch of six pairs), int8 differs by up to 0.02-0.03 on that batch. Default: `-bf16`, the
  only candidate that lost no item on `dev` (`onnx-int8` lost 1, `int8` lost 4) and then
  passed `test`; details in `eval/results/notes.md`, phase D.

## Writer and context model: `gemma4:26b` (Ollama)

- **Architecture:** Gemma 4 26B-A4B instruct, mixture of experts: 25.2 B parameters, 128
  experts with 8 used per token (~4 B active), 30 layers, sliding-window attention (1024)
  on most layers. Also has a vision projector (573 M parameters), unused here.
- **Quantization:** Q4_K_M. **Context window:** 262 144 tokens supported; the project runs
  it with `num_ctx = 8192` (fits the longest prompt, a ~12 000-character article window).
- **Capabilities:** completion, tools, vision, thinking (on by default in Ollama).
- **Settings used:** `temperature 0.3`, `num_ctx 8192`, **thinking off**
  (`litellm_complete(..., think=False)`, the project default). With thinking on it spends
  ~1500 tokens reasoning per call, is ~4x slower and sometimes returns an empty answer.
- **Used for:** writing the synthetic golden set (questions, reference answers,
  unanswerable items); writing one context line (≤ 60 words, in the chunk's language) per
  chunk for contextual retrieval; answers with citations from milestone 1b.
- **Speed:** 50-60 tokens/s on the iGPU (ROCm, `100% GPU` in `ollama ps`). Cited answers
  (8 passages, ~3 000 prompt tokens): 7.4 s p50, 9.2 s p95 on the 63 `dev` questions.
  Source check (optional, one call over the 8 passages, short JSON reply): 6.3 s p50,
  7.3 s p95; with `format="json"` (constrained decoding) it was 3-4x slower.
  Contexts:
  1.6 s per chunk in the full run (~1 hour for 2583); an earlier 10-chunk sample measured
  6.1 s on the iGPU and 14.8 s on CPU.

## Judge: `qwen3:30b-a3b-instruct-2507-q4_K_M` (Ollama)

- **Architecture:** Qwen3 30B-A3B Instruct 2507, mixture of experts: 30.5 B parameters,
  128 experts with 8 used per token (~3 B active), 48 layers.
- **Quantization:** Q4_K_M. **Context window:** 262 144 tokens supported; run with
  `num_ctx = 8192`.
- **Why this one:** a different model family from the writer, so the golden set is judged
  blind by a model that did not write it; the 2507 instruct variant does not reason, so it
  stays fast with `think=false`.
- **Speed:** 50-60 tokens/s on the iGPU. It and `gemma4:26b` do not fit in GPU memory
  together: each switch reloads a model (25-180 s), so the golden generator groups its
  calls by model.

## Candidate: `BAAI/bge-m3` (key `bge-m3`)

Multilingual embedder (per its model card: XLM-RoBERTa large base, 1024 dimensions,
8192-token input; not checked locally since it is not downloaded), wired in
`navigator/index/embed.py` as the alternative to e5. Not downloaded and not benchmarked
yet; the embedder choice stays open until it is (`docs/STATUS.md`).

## Rejected: `qwen3:30b`

The first judge. This tag always reasons (500-800 tokens per call) and ignores
`think=false`, which made judging slow; replaced by the 2507 instruct variant and removed
from the machine.

## Test stand-in: `hash-64`

`HashEmbedder` in `navigator/index/embed.py`: hashes words into a 64-dimension vector.
Deterministic and instant, with no download; used by the database tests so they do not
need a real model. It has no semantic quality and is never used for results.

## With a more powerful machine

What could replace each model if more memory or a discrete GPU were available. These are
candidates, not measurements: every swap goes through the `dev` benchmark first (the
golden set stays frozen), and the judge must stay in a different model family from the
writer. Scores below are the publishers' own figures.

Memory rule of thumb, from the two models on this machine: Q4_K_M takes about 0.6-0.7 GB
per billion parameters (25.2 B → 18 GB, 30.5 B → 18 GB), plus the context cache.

### Embedder

| Model | Released | Size | Why | Cost of switching |
|---|---|---|---|---|
| `BAAI/bge-m3` | 30 January 2024 | 568 M | already wired in; 8192-token input; dense + lexical + multi-vector in one model | re-embed the corpus; runs on CPU, about twice the parameters of e5 (568 M vs 278 M), so slower (not measured) |
| `Qwen/Qwen3-Embedding-4B` | June 2025 | 4 B | MTEB multilingual 69.45 | needs a GPU for indexing in reasonable time; new vectors, new index |
| `Qwen/Qwen3-Embedding-8B` | June 2025 | 8 B | MTEB multilingual 70.58, first on that leaderboard at release | as above, more memory |

`Qwen3-Embedding-0.6B` (64.34) is the light option of the same family.

### Reranker

| Model | Released | Size | Why | Cost of switching |
|---|---|---|---|---|
| `Qwen/Qwen3-Reranker-4B` | June 2025 | 4 B | MTEB-R 69.76 against 57.03 for bge-reranker-v2-m3 (publisher's table) | LLM-based: scores from yes/no logits, so it needs its own wrapper, not `CrossEncoder`; needs a GPU (the current reranker already takes ~12 s for 50 candidates on CPU) |
| `Qwen/Qwen3-Reranker-8B` | June 2025 | 8 B | MTEB-R 69.02, no gain over the 4B in that table | as above, more memory |

The relevance % in the UI would then come from a different model, so its scale must be
checked again (the 0.00 for an unrelated question is a property of the current reranker).

### Writer, context model and answers (now `gemma4:26b`)

| Model | Released | Size | Q4 memory (estimate) | Fits this machine | Notes |
|---|---|---|---|---|---|
| `gemma4:31b` (Gemma 4 31B) | 31 March 2026 | 30.7 B dense, 60 layers, 256K context | ~20 GB | yes, slower (all weights active) | same family, stronger; the smallest step up |
| Qwen3.5-27B | 24 February 2026 | 27 B dense | ~18 GB | yes | other family: would then need a judge outside Qwen |
| Qwen3.5-35B-A3B | 24 February 2026 | 35 B, ~3 B active | ~23 GB | yes | fast MoE like the current models |
| Qwen3.5-122B-A10B | 24 February 2026 | 122 B, ~10 B active | ~75-85 GB | no | needs a 96-128 GB machine |
| `gpt-oss-120b` | 5 August 2025 | 120 B-class MoE, MXFP4 weights | runs on one 80 GB GPU | no | Apache-2.0; reasoning model |
| Qwen3.5-397B-A17B | February 2026 | 397 B, ~17 B active | ~250 GB | no | server-class only |

All are Apache-2.0. For the judge, the same table applies with the family rule: if the
writer becomes a Qwen model, the judge moves to Gemma or gpt-oss, and vice versa.

## Later

- An LLM relevance grader between retrieval and the answer (a local model such as
  `gemma4:26b` judging each source against the question), proposed for milestone 1b.
- Cheap/strong routing with hosted models on free tiers (milestone 3), only after
  checking limits and terms.

## Sources

- e5: [model page](https://huggingface.co/intfloat/multilingual-e5-base) and its commit history
- BGE: [FlagEmbedding news](https://github.com/FlagOpen/FlagEmbedding),
  [bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3)
- Gemma 4: [release log](https://ai.google.dev/gemma/docs/releases?hl=en),
  [model card](https://ai.google.dev/gemma/docs/core/model_card_4),
  [launch post](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)
- Qwen3 2507: [model page](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507),
  [Qwen3 repository](https://github.com/qwenLM/qwen3)
- Qwen3 Embedding/Reranker: [repository](https://github.com/QwenLM/Qwen3-Embedding),
  [paper](https://arxiv.org/pdf/2506.05176)
- Qwen3.5: [Alibaba Cloud blog](https://www.alibabacloud.com/blog/qwen3-5-towards-native-multimodal-agents_602894),
  [medium series](https://venturebeat.com/technology/alibabas-new-open-source-qwen3-5-medium-models-offer-sonnet-4-5-performance)
- gpt-oss: [announcement](https://openai.com/index/introducing-gpt-oss/)
