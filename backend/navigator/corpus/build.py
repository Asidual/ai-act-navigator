"""Build `corpus/processed/chunks.jsonl` from the committed raw texts."""

from pathlib import Path

from navigator.corpus.chunk import Chunk, build_chunks
from navigator.corpus.crossrefs import resolve_cross_refs
from navigator.corpus.model import Provision
from navigator.corpus.parse_consolidated import parse_consolidated
from navigator.corpus.parse_oj import parse_oj_recitals
from navigator.corpus.sources import LANGS, OJ_DATES, SOURCES, raw_path, verify_manifest


def consolidated_version(celex: str) -> str:
    """'02024R1689-20260727' -> '2026-07-27'."""
    date = celex.rsplit("-", 1)[1]
    return f"{date[:4]}-{date[4:6]}-{date[6:]}"


def load_provisions(corpus_dir: Path) -> list[Provision]:
    verify_manifest(corpus_dir)
    provisions: list[Provision] = []
    for source in SOURCES:
        for lang in LANGS:
            raw = raw_path(corpus_dir, source.key, lang).read_bytes()
            if source.use == "provisions":
                version = consolidated_version(source.celex)
                provisions += parse_consolidated(raw, source.act, lang, version)
            else:
                version = OJ_DATES[source.celex]
                provisions += parse_oj_recitals(raw, source.act, lang, version, source.celex)
    return resolve_cross_refs(provisions)


def build_corpus(corpus_dir: Path, max_tokens: int = 350) -> Path:
    """Parse, resolve cross-references, chunk, and write chunks.jsonl (deterministic, LF)."""
    chunks = build_chunks(load_provisions(corpus_dir), max_tokens=max_tokens)
    out = corpus_dir / "processed" / "chunks.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for chunk in chunks:
            f.write(chunk.model_dump_json() + "\n")
    return out


def load_chunks(path: Path) -> list[Chunk]:
    with path.open(encoding="utf-8") as f:
        return [Chunk.model_validate_json(line) for line in f if line.strip()]
