# Milestone 1a — AI Act ingestion, hybrid retrieval, retrieval eval and CI gate

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ingest the AI Act (as amended by the Digital Omnibus on AI) in English and Italian,
split along legal structure, index it in Postgres for dense + full-text search with RRF fusion
and a local cross-encoder reranker, and measure retrieval on a frozen golden set with a CI gate.

**Architecture:** A Python package `navigator` in `backend/` replaces the old skeleton. Raw
official XHTML is fetched from the Publications Office Cellar API and committed; parsers turn
it into `Provision` records, a chunker turns provisions into `Chunk`s, and an indexer stores
chunks, embeddings and `tsvector`s in Postgres + pgvector (exact vector search, no ANN index:
the corpus is a few thousand rows). A `Retriever` runs dense, lexical, hybrid (RRF) or
hybrid + rerank. An eval CLI scores retrieval against `eval/golden/qa.jsonl` and a CI job gates
pull requests on a fast subset.

**Tech Stack:** Python 3.13, uv, FastAPI, httpx, lxml, pydantic v2, psycopg 3 + pgvector,
numpy, sentence-transformers (CPU), typer, litellm (Ollama only), pytest, ruff; Postgres 17
with pgvector (`pgvector/pgvector:pg17`); GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-02-ai-regulation-assistant-design.md` (sections 0,
4, 6, 9, 12 step 1a).

## Decisions taken while planning (need the author's OK; see D1)

- **D1 — Source of the in-force text.** Regulation (EU) 2026/1744 (Digital Omnibus on AI,
  OJ 24.7.2026) amends the AI Act; Cellar has the consolidated text
  `02024R1689-20260727`. Rebuilding the in-force text by applying amending instructions
  ourselves is error-prone, so articles and annexes are parsed from the consolidated text.
  Every consolidated fragment carries an `▼B`/`▼M1` marker whose link names the authentic act
  (`32024R1689` or `32026R1744`); each provision records those CELEX ids in `sources`, and
  citations point to the authentic act(s). Recitals are not in consolidated texts, so they
  come from the OJ texts of both acts. This refines spec section 4 ("consolidated text for
  display only"); the spec is updated in Task 1 once the author agrees.
- **D2 — Fetching.** `eur-lex.europa.eu` answers automated requests with an anti-bot
  challenge (HTTP 202, empty body); it is not bypassed. Cellar
  (`http://publications.europa.eu/resource/celex/{CELEX}` with
  `Accept: application/xhtml+xml` and `Accept-Language: eng|ita`) is the Publications Office's
  machine-access endpoint and returns the same documents.
- **D3 — Models (initial candidates, final pick by Task 11's benchmark).** Embedders:
  `intfloat/multilingual-e5-base` and `BAAI/bge-m3`; reranker: `BAAI/bge-reranker-v2-m3`
  (Apache-2.0; `jina-reranker-v2` excluded for its non-commercial licence). All run on CPU via
  sentence-transformers so local runs and CI produce the same vectors. Golden-set writer
  `ollama_chat/gemma4:26b` (already installed), blind judge `ollama_chat/qwen3:30b` (different
  family, free pull).
- **D4 — Exact vector search** (sequential scan with `<=>`), so dimensions can differ per
  embedder and recall is not limited by an ANN index.

## Global Constraints

- Zero cost (spec §0): no paid API, no paid hosting, no account with a payment method. Models
  are local (Ollama, Hugging Face downloads).
- Repository content in English. No code, data, prompts or names from the author's employers
  or their clients.
- Corpus sources: Cellar only (D2). Raw files committed under `corpus/raw/` with a manifest
  (URL, CELEX, language, sha256, fetch date) and `corpus/ATTRIBUTION.md` (EU reuse notice:
  "© European Union, https://eur-lex.europa.eu/").
- Corpus as-of date for this milestone: consolidated version `2026-07-27`.
- Recitals are `binding = false`; articles and annexes `binding = true`.
- Provision ids: `{act}/{segment}/...`, segments `art_{n}`, `anx_{roman}`, `rct_{n}`,
  `par_{n}`, `pt_{label}`; act keys `aia` (AI Act) and `aiomni` (Regulation 2026/1744).
  Examples: `aia/art_5/par_1/pt_a`, `aia/art_3/pt_12`, `aia/anx_III/pt_1/pt_a`, `aia/rct_42`.
  The same id in English and Italian.
- Golden set is committed and frozen before any tuning; tuning uses only `split = dev`;
  reported numbers use `split = test`.
- Commits: local commits at the end of each task only if the author approved them for this
  execution; never push; never rewrite history. `documents/Rapporto-Annuale-2024.pdf` is not
  touched in this plan (its removal needs the author's explicit OK).
- Every number written in a README comes from a results file committed in `eval/results/`.

## Review Focus

1. Non-breaking spaces (U+00A0) inside references ("Article 5(1)", "ANNEX III") — cross-reference extraction and headings must treat them as spaces. Test in Task 5.
2. Italian queries with apostrophes and accents ("Qual è l'obbligo dell'utilizzatore?") — lexical search must not raise and must return hits. Test in Task 8.
3. A query made only of stopwords or punctuation ("the of ?") — hybrid search returns dense results instead of failing on an empty `tsquery`. Test in Task 8.
4. Provisions deleted by the amendment (consolidated text shows only "deleted"/"soppresso") — not emitted as provisions, and references to them are dropped. Test in Task 3.
5. Marker and footnote text (`▼M1`, `►M1`, `◄`, footnote calls like "( 1 )") must never appear in provision text or embeddings. Test in Task 3.

---

### Task 1: Replace the skeleton with the `navigator` package

**Files:**
- Delete: `backend/app/` (all), `backend/requirements.txt`, `backend/README.md`
- Create: `backend/pyproject.toml`, `backend/.python-version` (`3.13`), `backend/navigator/__init__.py`, `backend/navigator/config.py`, `backend/navigator/api/main.py`, `backend/navigator/cli.py`, `docker-compose.yml`, `.env.example`
- Modify: `README.md` (lines 22, 35, 48: zero-cost phase 1, see spec §0 and §8), spec §4 "Boundaries" (D1 wording), `.gitignore` (add `corpus/processed/`, `.env`)
- Test: `backend/tests/test_api_health.py`

**Interfaces:**
- Produces: `navigator.config.Settings` (pydantic-settings; fields `database_url: str = "postgresql://navigator:navigator@localhost:5432/navigator"`, `corpus_dir: Path` = repo `corpus/`, `eval_dir: Path` = repo `eval/`); `navigator.api.main.app` (FastAPI); `navigator.cli.app` (typer root with sub-apps `corpus`, `index`, `search`, `golden`, `eval` registered by later tasks); console script `navigator = navigator.cli:app`.
- `docker-compose.yml`: one service `db`, image `pgvector/pgvector:pg17`, user/password/db `navigator`, port 5432, named volume. (The full stack arrives in 1b.)

- [ ] **Step 1: Write the failing test** — `test_health_ok`: `TestClient(app).get("/health")` → status 200, JSON `{"status": "ok"}`.
- [ ] **Step 2: Run** `uv run pytest tests/test_api_health.py -v` from `backend/` — expected FAIL (module missing).
- [ ] **Step 3: Implement** the files above; pytest config in `pyproject.toml` with markers `db` (needs Postgres) and `corpus` (needs committed raw files) and `addopts = "-m 'not db and not corpus'"` by default; ruff line length 100.
- [ ] **Step 4: Run** `uv run pytest -v` and `uv run ruff check .` — expected PASS, no lint errors.
- [ ] **Step 5: Commit** — `chore: replace FastAPI skeleton with navigator package`.

### Task 2: Fetch raw texts from Cellar with a manifest

**Files:**
- Create: `backend/navigator/corpus/sources.py`, `corpus/ATTRIBUTION.md`, `corpus/manifest.json`, `corpus/raw/*.xhtml`
- Test: `backend/tests/corpus/test_sources.py`

**Interfaces:**
- Produces:
  - `Source(key: str, celex: str, act: str, kind: Literal["consolidated","oj"], use: Literal["provisions","recitals"])`
  - `SOURCES: list[Source]` = `aia-consolidated` (`02024R1689-20260727`, act `aia`, consolidated, provisions), `aia-oj` (`32024R1689`, `aia`, oj, recitals), `aiomni-oj` (`32026R1744`, `aiomni`, oj, recitals)
  - `LANGS = {"en": "eng", "it": "ita"}`
  - `fetch_all(dest: Path, client: httpx.Client, update: bool = False) -> list[ManifestEntry]`
  - `ManifestEntry(key, celex, lang, url, resolved_url, sha256, fetched_at)`; file name `corpus/raw/{key}.{lang}.xhtml`
  - `verify_manifest(corpus_dir: Path) -> None` — raises `ManifestError` on missing file or hash mismatch.
  - CLI `navigator corpus fetch [--update]`.

- [ ] **Step 1: Write the failing tests** (httpx `MockTransport`, no network):
  - `test_fetch_sends_cellar_headers`: request URL is `http://publications.europa.eu/resource/celex/02024R1689-20260727`, headers `Accept` contains `application/xhtml+xml`, `Accept-Language == "ita"` for `it`.
  - `test_fetch_writes_manifest_with_sha256`: after `fetch_all`, manifest has 6 entries and `sha256` equals `hashlib.sha256(body).hexdigest()`.
  - `test_fetch_refuses_changed_content_without_update`: existing manifest with a different hash → `ManifestError`; with `update=True` → overwritten.
  - `test_fetch_rejects_non_xhtml`: response `202` with empty body (the EUR-Lex anti-bot answer) → `ManifestError`.
  - `test_verify_manifest_detects_tampering`.
- [ ] **Step 2: Run** `uv run pytest tests/corpus/test_sources.py -v` — expected FAIL.
- [ ] **Step 3: Implement** `sources.py` (follow redirects; timeout 60 s; user agent `ai-act-navigator/0.1 (+https://github.com/Asidual/ai-act-navigator)`).
- [ ] **Step 4: Run tests** — expected PASS.
- [ ] **Step 5: Run the real fetch** `uv run navigator corpus fetch` — expected 6 files of roughly 0.35–1.4 MB each, manifest written.
- [ ] **Step 6: Commit** raw files, manifest, attribution, code — `feat(corpus): fetch AI Act texts from Cellar with manifest`.

### Task 3: Provision model and consolidated-text parser

**Files:**
- Create: `backend/navigator/corpus/model.py`, `backend/navigator/corpus/parse_consolidated.py`
- Create fixtures (trimmed copies of the committed raw files, with the EUR-Lex attribution comment kept): `backend/tests/fixtures/cons_art5_en.xhtml` (Article 5, paragraph 1, points (a), (b), (ba) incl. the `▼M1` marker), `cons_art5_it.xhtml`, `cons_art3_en.xhtml` (Article 3 points (1)–(3)), `cons_anx3_en.xhtml` (Annex III point 1 (a)–(c) and point 2), plus one element shown as deleted, taken from the consolidated text (if it contains none, a synthetic snippet with the same markup, labelled as such)
- Test: `backend/tests/corpus/test_parse_consolidated.py`

**Interfaces:**
- Produces (`model.py`):
  ```python
  class Provision(BaseModel):
      id: str                      # e.g. "aia/art_5/par_1/pt_a"
      parent_id: str | None
      act: str                     # "aia"
      kind: Literal["article", "annex", "recital"]
      level: Literal["article", "paragraph", "point", "recital"]
      lang: Literal["en", "it"]
      version: str                 # "2026-07-27" or OJ date for recitals
      binding: bool
      title: str | None            # article/annex heading, e.g. "Prohibited AI practices"
      lead_in: str | None          # paragraph text before its points, for point-level nodes
      text: str                    # normalised text, points included for paragraph level
      sources: list[str]           # authentic CELEX ids, e.g. ["32024R1689", "32026R1744"]
      cross_refs: list[str] = []   # filled by Task 5
  ```
  `parse_consolidated(xhtml: bytes, act: str, lang: str, version: str) -> list[Provision]` — emits article-, paragraph- and point-level nodes for articles (`div[id^=art_]`) and annexes (`div[id^=anx_]`).
- Rules: paragraph number from `span.no-parag`; point label from `div.list span` stripped of brackets and dots (`(ba)` → `ba`, `1.` → `1`); articles without numbered paragraphs attach points directly to the article; a `p.modref` link's `title` (`"32026R1744: INSERTED"`) sets the source CELEX for following siblings until the next marker; inline `►M1 … ◄` spans add their CELEX to the enclosing node; text normalisation: NFC, U+00A0 → space, collapsed whitespace, markers and footnote calls removed; nodes whose whole text is `deleted` / `soppresso` (with or without brackets) are dropped.

- [ ] **Step 1: Write the failing tests:**
  - `test_article5_point_a`: node `aia/art_5/par_1/pt_a` exists, `lead_in == "The following AI practices shall be prohibited:"`, `text.startswith("the placing on the market")`, `sources == ["32024R1689"]`, `title == "Prohibited AI practices"`.
  - `test_inserted_point_ba_has_omnibus_source`: `aia/art_5/par_1/pt_ba` has `"32026R1744" in sources`.
  - `test_paragraph_text_contains_points`: `aia/art_5/par_1` text contains "(a)" and "(ba)".
  - `test_same_ids_in_italian`: ids from `cons_art5_it.xhtml` == ids from `cons_art5_en.xhtml`; Italian title `"Pratiche di IA vietate"`.
  - `test_article_without_paragraphs`: `aia/art_3/pt_1` exists with `parent_id == "aia/art_3"`.
  - `test_annex_iii_points`: `aia/anx_III/pt_1/pt_a` exists, kind `annex`, binding true.
  - `test_no_marker_or_footnote_text` (Review Focus 5): no node text contains `▼`, `►`, `◄`, `M1`, or matches `\(\s*\d+\s*\)\s*$`.
  - `test_deleted_elements_dropped` (Review Focus 4).
  - `@pytest.mark.corpus test_full_consolidated_counts`: on committed raw files, EN and IT id sets are equal; article-level ids include `aia/art_4a` and `aia/art_113`; 13 annex-level ids `aia/anx_I` … `aia/anx_XIII`.
- [ ] **Step 2: Run** `uv run pytest tests/corpus/test_parse_consolidated.py -v -m "not db"` — expected FAIL.
- [ ] **Step 3: Implement** with `lxml.html` and XPath.
- [ ] **Step 4: Run** the same command including `-m corpus` — expected PASS.
- [ ] **Step 5: Commit** — `feat(corpus): parse consolidated AI Act into provisions`.

### Task 4: Recitals from the Official Journal texts

**Files:**
- Create: `backend/navigator/corpus/parse_oj.py`; fixture `backend/tests/fixtures/oj_recitals_en.xhtml` (recitals 1–3 of 32024R1689)
- Test: `backend/tests/corpus/test_parse_oj.py`

**Interfaces:**
- Produces: `parse_oj_recitals(xhtml: bytes, act: str, lang: str, version: str, celex: str) -> list[Provision]` — one node per `div[id^=rct_]`, id `{act}/rct_{n}`, `kind = level = "recital"`, `binding = False`, `sources = [celex]`, leading "(n)" label removed from text.

- [ ] **Step 1: Failing tests:** `test_recital_ids_and_binding` (ids `aia/rct_1..3`, `binding is False`, text does not start with "(1)"); `@pytest.mark.corpus test_recital_counts` (180 for `aia` in both languages; `aiomni` EN and IT id sets equal and non-empty).
- [ ] **Step 2: Run** — expected FAIL.
- [ ] **Step 3: Implement.** OJ dates for `version`: `2024-07-12` (`aia`), `2026-07-24` (`aiomni`).
- [ ] **Step 4: Run** with `-m corpus` too — expected PASS.
- [ ] **Step 5: Commit** — `feat(corpus): parse recitals from OJ texts`.

### Task 5: Cross-references

**Files:**
- Create: `backend/navigator/corpus/crossrefs.py`
- Test: `backend/tests/corpus/test_crossrefs.py`

**Interfaces:**
- Produces: `extract_cross_refs(text: str, lang: Literal["en","it"], act: str, current_id: str) -> list[str]` (ordered, deduplicated, no filtering against the corpus) and `resolve_cross_refs(provisions: list[Provision]) -> list[Provision]` (fills `cross_refs`, keeps only ids that exist in the same language, never self-references).

- [ ] **Step 1: Failing tests** — parametrised `(text, lang, current_id) → expected`:
  - `"referred to in Article 6(2)"`, en → `["aia/art_6/par_2"]`
  - `"Article 5(1), point (a)"`, en → `["aia/art_5/par_1/pt_a"]`
  - `"Articles 8 to 10"`, en → `["aia/art_8", "aia/art_9", "aia/art_10"]`
  - `"listed in Annex III"`, en → `["aia/anx_III"]`
  - `"paragraph 3 of this Article"`, en, current `aia/art_26/par_1` → `["aia/art_26/par_3"]`
  - `"Article 9 of Regulation (EU) 2016/679"`, en → `[]` (other act)
  - `"di cui all'articolo 6, paragrafo 2"`, it → `["aia/art_6/par_2"]`
  - `"articolo 5, paragrafo 1, lettera a)"`, it → `["aia/art_5/par_1/pt_a"]`
  - `"gli articoli da 8 a 10"`, it → `["aia/art_8", "aia/art_9", "aia/art_10"]`
  - `"allegato III"`, it → `["aia/anx_III"]`
  - `"Article 6(2)"` and `"ANNEX III"` (Review Focus 1) → same as with normal spaces
  - `test_resolve_drops_unknown_and_self`.
- [ ] **Step 2: Run** — expected FAIL.
- [ ] **Step 3: Implement** with one compiled regex per language; "of this Regulation" / "del presente regolamento" counts as the current act, any other "of Regulation|Directive …" / "del regolamento|della direttiva …" within the same reference excludes it.
- [ ] **Step 4: Run** — expected PASS.
- [ ] **Step 5: Commit** — `feat(corpus): extract cross-references`.

### Task 6: Chunker and `corpus build`

**Files:**
- Create: `backend/navigator/corpus/chunk.py`, `backend/navigator/corpus/build.py`
- Test: `backend/tests/corpus/test_chunk.py`

**Interfaces:**
- Consumes: `Provision`, `parse_consolidated`, `parse_oj_recitals`, `resolve_cross_refs`, `SOURCES`.
- Produces:
  ```python
  class Chunk(BaseModel):
      id: str                # f"{provision_id}#{lang}"
      provision_id: str
      lang: Literal["en","it"]
      version: str
      kind: Literal["article","annex","recital"]
      binding: bool
      sources: list[str]
      heading: str           # "AI Act › Article 5 › Prohibited AI practices › paragraph 1" / "AI Act › Articolo 5 › …"
      text: str
      embed_text: str        # heading + "\n" + (lead_in + "\n" if point) + text
      cross_refs: list[str]
  ```
  `build_chunks(provisions: list[Provision], max_tokens: int = 350) -> list[Chunk]` and `build_corpus(corpus_dir: Path) -> Path` writing `corpus/processed/chunks.jsonl` (sorted by id, deterministic). CLI `navigator corpus build`.
- Rule: token estimate `len(text) // 4`. A paragraph (or a top-level annex point, or an article without paragraphs whose points are short) becomes one chunk if ≤ `max_tokens`; otherwise each child point becomes a chunk. Recitals are one chunk each. A leaf longer than `max_tokens` stays whole.

- [ ] **Step 1: Failing tests:** `test_short_paragraph_is_one_chunk`; `test_long_paragraph_splits_into_points_with_lead_in` (point chunk `embed_text` contains the lead-in); `test_heading_italian` (`"Articolo 5"`); `test_build_is_deterministic` (two runs → identical bytes); `@pytest.mark.corpus test_en_it_same_provisions` (sets of `provision_id` equal per language); `@pytest.mark.corpus test_every_provision_covered` (every article/annex leaf id is a chunk or has an ancestor chunk).
- [ ] **Step 2: Run** — FAIL. **Step 3: Implement.** **Step 4: Run** with `-m corpus` — PASS; print chunk count per language and kind (expected a few thousand in total).
- [ ] **Step 5: Commit** — `feat(corpus): legal-structure chunker and corpus build`.

### Task 7: Postgres schema, embedders and `index build`

**Files:**
- Create: `backend/navigator/index/schema.sql`, `backend/navigator/index/db.py`, `backend/navigator/index/embed.py`, `backend/navigator/index/build.py`
- Test: `backend/tests/index/test_embed.py`, `backend/tests/index/test_db.py` (`@pytest.mark.db`), `backend/tests/conftest.py` (fixture `db_conn` that applies the schema in a fresh schema per test session; skips if `DATABASE_URL` unreachable)

**Interfaces:**
- Schema: `chunks(id text primary key, provision_id text, lang text, version text, kind text, binding bool, sources text[], heading text, text text, embed_text text, cross_refs text[], tsv tsvector)` with GIN on `tsv` and btree on `(lang, provision_id)`; `embeddings(chunk_id text references chunks(id) on delete cascade, model text, text_sha256 text, embedding vector, primary key (chunk_id, model))`. `CREATE EXTENSION IF NOT EXISTS vector`.
- `connect(url: str) -> psycopg.Connection` (registers pgvector), `apply_schema(conn)`, `upsert_chunks(conn, chunks: list[Chunk]) -> int` (sets `tsv = to_tsvector(%s::regconfig, embed_text)` with `english`/`italian`), `missing_embeddings(conn, model: str) -> list[tuple[str, str]]` (chunk id, embed_text whose sha differs or is absent), `store_embeddings(conn, model, rows: list[tuple[str, str, np.ndarray]])`.
- `class Embedder(Protocol): name: str; def embed_documents(self, texts: list[str]) -> np.ndarray; def embed_query(self, text: str) -> np.ndarray` (L2-normalised float32).
- `SentenceTransformerEmbedder(model_id: str, batch_size: int = 16)`; prefixes `"passage: "` / `"query: "` when `model_id` contains `e5`, none otherwise. `EMBEDDERS = {"e5-base": "intfloat/multilingual-e5-base", "bge-m3": "BAAI/bge-m3"}`. `HashEmbedder(dim=64)` for tests (deterministic from sha256 of tokens).
- `export_embeddings(conn, model: str, path: Path) -> int` / `import_embeddings(conn, model: str, path: Path) -> int` (`.npz` with chunk ids, text sha256s and vectors), so CI can restore embeddings from `actions/cache` instead of recomputing them.
- CLI `navigator index build --embedder e5-base` (upsert chunks, embed only missing, print counts and seconds); `navigator index export|import --embedder e5-base --path <file>`.

- [ ] **Step 1: Failing tests:** `test_e5_prefixes` (monkeypatched model records inputs); `test_hash_embedder_normalised_and_deterministic`; db: `test_upsert_is_idempotent`, `test_tsv_uses_language_config` (Italian chunk with "obblighi" matches `to_tsquery('italian','obbligo')`), `test_missing_embeddings_after_text_change`, `test_export_import_roundtrip` (vectors equal, `missing_embeddings` empty after import).
- [ ] **Step 2: Run** `docker compose up -d db` then `uv run pytest -m "db or not db" tests/index -v` — FAIL.
- [ ] **Step 3: Implement.** **Step 4: Run** — PASS.
- [ ] **Step 5: Build the real index** `uv run navigator index build --embedder e5-base` — note the time on the reference machine.
- [ ] **Step 6: Commit** — `feat(index): postgres schema, embedders, index build`.

### Task 8: Retriever (dense, lexical, hybrid, rerank), CLI and API

**Files:**
- Create: `backend/navigator/retrieval/search.py`, `backend/navigator/retrieval/rerank.py`, `backend/navigator/api/routes_search.py`
- Test: `backend/tests/retrieval/test_rrf.py`, `backend/tests/retrieval/test_search_db.py` (`db`), `backend/tests/test_api_search.py`

**Interfaces:**
- Consumes: `connect`, `Embedder`, `Chunk` table.
- Produces:
  - `Hit(chunk_id: str, provision_id: str, heading: str, text: str, score: float, rank: int)`
  - `dense_search(conn, qvec: np.ndarray, model: str, lang: str, k: int) -> list[str]` (chunk ids by `embedding <=> qvec`)
  - `lexical_search(conn, query: str, lang: str, k: int) -> list[str]` (`websearch_to_tsquery`, `ts_rank_cd`)
  - `rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]` — score `Σ 1/(k + rank)`, ranks from 1, ties broken by first appearance.
  - `class Reranker(Protocol): name: str; def score(self, query: str, texts: list[str]) -> list[float]`; `CrossEncoderReranker(model_id="BAAI/bge-reranker-v2-m3", max_length=512)`; `RERANKERS = {"bge-reranker-v2-m3": "BAAI/bge-reranker-v2-m3"}` (`"none"` accepted by CLIs).
  - `Mode = Literal["dense", "lexical", "hybrid", "hybrid_rerank"]`
  - `Retriever(conn, embedder: Embedder, reranker: Reranker | None, index_model: str | None = None)` — `index_model` is the `embeddings.model` value to search (defaults to `embedder.name`; Task 12 passes `"{name}+ctx"`).
  - `Retriever.search(query: str, lang: str, mode: Mode = "hybrid_rerank", k: int = 8, candidates: int = 50) -> SearchResult` where `SearchResult(hits: list[Hit], timings_ms: dict[str, float])` with keys `embed`, `dense`, `lexical`, `fuse`, `rerank` (present only when run). Rerank scores `embed_text` of the top `candidates` fused ids.
  - CLI `navigator search "question" --lang en --mode hybrid_rerank -k 8`; API `GET /v1/search?q=&lang=en&mode=hybrid_rerank&k=8` → `{"hits": [...], "timings_ms": {...}}`; 422 on unknown mode or `lang` not in `en|it`.

- [ ] **Step 1: Failing tests:**
  - `test_rrf_exact`: `rrf_fuse([["a","b","c"],["b","c","d"]], k=60)` → order `["b","c","a","d"]`, score of `b` = `1/62 + 1/61`.
  - db (with `HashEmbedder` and a stub reranker that scores by keyword overlap): `test_lexical_finds_subliminal` (query "subliminal techniques" → `aia/art_5/par_1/pt_a` in top 3); `test_italian_apostrophes` (Review Focus 2: `"Qual è l'obbligo dell'utilizzatore?"`, lang it → no exception, ≥1 hit); `test_stopword_query_falls_back_to_dense` (Review Focus 3: `"the of ?"`, mode hybrid → `k` hits, no exception); `test_rerank_reorders` (stub reranker reverses order); `test_timings_keys`.
  - API: `test_search_rejects_bad_mode` (422).
- [ ] **Step 2: Run** — FAIL. **Step 3: Implement.** **Step 4: Run** — PASS.
- [ ] **Step 5: Smoke check** `uv run navigator search "Who must carry out a fundamental rights impact assessment?" --lang en` — expect an `aia/art_27` provision in the top 3; record the output in the task report.
- [ ] **Step 6: Commit** — `feat(retrieval): hybrid search with RRF and cross-encoder rerank`.

### Task 9: Golden set format, generator and review tool

**Files:**
- Create: `backend/navigator/golden/schema.py`, `backend/navigator/golden/generate.py`, `backend/navigator/golden/review.py`, `backend/navigator/golden/prompts/writer.md`, `backend/navigator/golden/prompts/judge.md`, `eval/golden/README.md` (how items are written, reviewed, frozen)
- Test: `backend/tests/golden/test_schema.py`, `backend/tests/golden/test_generate.py`

**Interfaces:**
- Produces:
  ```python
  class GoldenItem(BaseModel):
      id: str                                   # "qa-0001"
      lang: Literal["en","it"]
      question: str
      type: Literal["factual","multi_hop","unanswerable","recital"]
      expected_provisions: list[str]            # empty iff type == "unanswerable"
      reference_answer: str | None = None       # filled in 1b
      origin: Literal["hand","generated"]
      status: Literal["draft","approved","contested","rejected"]
      split: Literal["dev","test"]              # dev iff int(sha256(id),16) % 10 < 3
      fast: bool = False                        # member of the CI fast subset
      notes: str = ""
  ```
  `load_golden(path) -> list[GoldenItem]`; `validate_golden(items, chunk_provision_ids: set[str]) -> list[str]` (errors: duplicate id, unknown provision, wrong split, `unanswerable` with provisions, answerable without provisions); `golden_sha256(path) -> str`.
  - Generator: `generate(provisions: list[Provision], n: int, complete: Callable[[str, str], str], writer: str, judge: str, seed: int) -> list[GoldenItem]` — `complete(model, prompt) -> str` wraps `litellm.completion`; sampling stratified by kind (articles 60 %, annexes 25 %, recitals 15 %), half `en` half `it`; `multi_hop` items built from a provision and one of its `cross_refs`; writer returns JSON `{"question": ..., "type": ...}`; the judge sees only the question and the provision texts (not the writer prompt) and returns JSON `{"answerable": bool, "natural": bool, "self_contained": bool}`; items failing any check are dropped; survivors are `origin="generated", status="draft"`.
  - CLIs: `navigator golden generate --n 160 --writer ollama_chat/gemma4:26b --judge ollama_chat/qwen3:30b --seed 7` (appends to `eval/golden/qa.jsonl` with new ids); `navigator golden review` (shows each draft with its provision texts; keys `a` approve, `c` contested, `r` reject, `e` edit question, `s` skip; writes back atomically); `navigator golden validate`; `navigator golden freeze` (writes `eval/golden/FROZEN.json` with sha256, counts per lang/type/status, date).
- Unanswerable items: written by the author by hand (≥ 15), because a model judge cannot prove a negative over the whole corpus.

- [ ] **Step 1: Failing tests:** schema validation cases (one per error kind); `test_split_is_deterministic`; generator with a fake `complete` returning canned JSON: `test_judge_rejection_drops_item`, `test_invalid_json_is_skipped_not_fatal`, `test_language_balance` (n=10 → 5 en, 5 it), `test_multi_hop_has_two_provisions`.
- [ ] **Step 2: Run** — FAIL. **Step 3: Implement.** **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** — `feat(golden): golden-set schema, generator and review CLI`.

### Task 10: Author builds and freezes the golden set (human task)

Owner: the author. The agent prepares commands and checks, the author writes and decides.

- [ ] **Step 1:** `ollama pull qwen3:30b`, then `uv run navigator golden generate --n 160 ...` (overnight is fine).
- [ ] **Step 2:** Author writes by hand at least 30 answerable items (≥ 10 multi-hop) and at least 15 unanswerable items, half Italian, half English, directly in `qa.jsonl` with `origin="hand"`, `status="approved"`.
- [ ] **Step 3:** Author reviews generated drafts with `navigator golden review` until there are at least 120 approved answerable items in total (≥ 50 per language). Borderline items → `contested` (kept, reported separately, not scored).
- [ ] **Step 4:** Agent marks 40 `test` items as `fast = True` (stratified by language and type, fixed seed 7) and runs `navigator golden validate` — expected: no errors.
- [ ] **Step 5:** `navigator golden freeze`; commit — `data(golden): AI Act retrieval golden set v1 (frozen)`.

### Task 11: Retrieval eval harness, model benchmark, baseline and CI gate

**Files:**
- Create: `backend/navigator/eval/metrics.py`, `backend/navigator/eval/retrieval.py`, `backend/navigator/eval/report.py`, `backend/navigator/eval/gate.py`, `.github/workflows/ci.yml`, `eval/results/` (JSON + `README.md` tables), `eval/baselines/retrieval_fast.json`
- Modify: `README.md` (Evaluation section: link to `eval/results/README.md`; "Models" line with the chosen embedder and reranker and the reference machine: AMD Ryzen AI Max PRO 390, 48 GB RAM, CPU inference)
- Test: `backend/tests/eval/test_metrics.py`, `backend/tests/eval/test_gate.py`

**Interfaces:**
- Consumes: `Retriever`, `GoldenItem`, `load_golden`, `golden_sha256`, manifest.
- Produces:
  - `covers(chunk_provision_id: str, expected: str) -> bool` — true if equal or one is a `/`-path prefix of the other (`aia/art_5/par_1` covers `aia/art_5/par_1/pt_a` and vice versa; `aia/art_5` does not cover `aia/art_50`).
  - `recall_at_k(hit_pids: list[str], expected: list[str], k: int) -> float` — share of expected provisions covered by the top k; `reciprocal_rank(hit_pids, expected) -> float` — 1/rank of the first covering hit, 0 if none.
  - `run_retrieval_eval(items, retriever, mode, ks=(1,3,5,8), candidates=50) -> EvalRun` with per-item ranks, aggregate `recall@k`, `mrr`, by `lang` and `type`, p50/p95 of each timing key, and metadata: git sha, golden sha256, manifest sha256, embedder, reranker, mode, date. Only `status == "approved"` and `type != "unanswerable"` items are scored; `contested` counted and listed.
  - CLI `navigator eval retrieval --embedder e5-base --reranker bge-reranker-v2-m3 --mode hybrid_rerank --split dev|test [--fast] --out eval/results/<name>.json`; `navigator eval report` (regenerates `eval/results/README.md` from all JSON files); `navigator eval gate --run <json> --baseline eval/baselines/retrieval_fast.json --tolerance 0.02` → exit 1 if `recall@5` or `mrr` drops by more than the tolerance, or if golden/manifest sha differ from the baseline's.
  - CI (`ci.yml`, `ubuntu-latest`, standard runner only): job `lint-test` (uv sync, ruff, pytest default markers); job `retrieval-gate` with service `pgvector/pgvector:pg17`, `actions/cache` for `~/.cache/huggingface` (key: model ids) and for the embeddings `.npz` (key: sha256 of `chunks.jsonl` + embedder), then `navigator corpus build`, `navigator index import` on cache hit, `navigator index build --embedder <chosen>` (embeds only what is missing), `navigator index export` on cache miss, `navigator eval retrieval --split test --fast`, `navigator eval gate`; the run JSON uploaded as an artifact.

- [ ] **Step 1: Failing tests:** `test_covers_prefix_rules` (cases above, incl. `art_5` vs `art_50`); `test_recall_and_rr_exact` (hits `["x","aia/art_6/par_2","y"]`, expected `["aia/art_6/par_2","aia/anx_III"]` → recall@3 = 0.5, RR = 1/2); `test_gate_fails_on_drop`, `test_gate_passes_within_tolerance`, `test_gate_fails_on_changed_golden`.
- [ ] **Step 2: Run** — FAIL. **Step 3: Implement.** **Step 4: Run** — PASS.
- [ ] **Step 5: Benchmark on `dev`:** both embedders × modes `dense`, `lexical`, `hybrid`, `hybrid_rerank` (8 runs). Pick the embedder with the best `hybrid_rerank` recall@5; if within 0.02, the faster one. Write the choice and the reason in `eval/results/README.md`.
- [ ] **Step 6: Final runs on `test`** (full and `--fast`) with the chosen setup; copy the fast run to `eval/baselines/retrieval_fast.json`; `navigator eval report`.
- [ ] **Step 7: Verify CI locally where possible** (`uv run pytest`, `ruff`), then commit — `feat(eval): retrieval eval, model benchmark, baseline and CI gate`. The first push (author's OK) must show the `retrieval-gate` job green; record its duration with a cold and a warm cache in `eval/results/README.md`.

### Task 12: Contextual retrieval ablation

**Files:**
- Create: `backend/navigator/corpus/contextualize.py`, `backend/navigator/golden/prompts/context.md`, `corpus/contexts/<model-slug>.jsonl` (committed, so rebuilding the index costs nothing)
- Modify: `backend/navigator/corpus/chunk.py` (`build_chunks(..., contexts: dict[str, str] | None = None)` prepends the context line to `embed_text`), `backend/navigator/index/build.py` (`--contexts <file>` stores embeddings under model name `"{embedder}+ctx"`)
- Test: `backend/tests/corpus/test_contextualize.py`

**Interfaces:**
- Produces: `contextualize(chunks: list[Chunk], article_texts: dict[str, str], complete: Callable[[str, str], str], model: str) -> dict[str, str]` (chunk id → 1–2 sentence context in the chunk's language, ≤ 60 words; resumable: skips ids already in the output file). CLI `navigator corpus contextualize --model ollama_chat/gemma4:26b`.

- [ ] **Step 1: Failing tests:** `test_context_prepended_to_embed_text`; `test_resume_skips_done_ids`; `test_overlong_context_truncated_to_60_words`.
- [ ] **Step 2: Run** — FAIL. **Step 3: Implement.** **Step 4: Run** — PASS.
- [ ] **Step 5:** Generate contexts (long local run; resumable), build the `+ctx` index, run `dev` and `test` evals for `hybrid_rerank` with and without contexts; `navigator eval report`.
- [ ] **Step 6:** Keep contexts as the default only if `dev` recall@5 improves by ≥ 0.02; record the decision and the generation time in `eval/results/README.md`; if adopted, refresh the baseline.
- [ ] **Step 7: Commit** — `feat(corpus): contextual retrieval ablation`.
