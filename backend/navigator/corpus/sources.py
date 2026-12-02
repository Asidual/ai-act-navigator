"""Fetch the official texts from the Publications Office Cellar API.

EUR-Lex itself answers automated requests with an anti-bot challenge, so it is not used.
Cellar (`/resource/celex/{CELEX}`) is the machine-access endpoint for the same documents.
Every fetched file is recorded in `manifest.json` with its sha256, so the corpus is
reproducible and silent upstream changes are caught.
"""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel

CELLAR_URL = "http://publications.europa.eu/resource/celex/{celex}"
USER_AGENT = "ai-act-navigator/0.1 (+https://github.com/Asidual/ai-act-navigator)"
LANGS = {"en": "eng", "it": "ita"}


class ManifestError(RuntimeError):
    """The corpus on disk does not match its manifest, or a download is not a valid text."""


class Source(BaseModel):
    key: str
    celex: str
    act: str
    kind: Literal["consolidated", "oj"]
    use: Literal["provisions", "recitals"]


SOURCES: list[Source] = [
    Source(
        key="aia-consolidated",
        celex="02024R1689-20260727",
        act="aia",
        kind="consolidated",
        use="provisions",
    ),
    Source(key="aia-oj", celex="32024R1689", act="aia", kind="oj", use="recitals"),
    Source(key="aiomni-oj", celex="32026R1744", act="aiomni", kind="oj", use="recitals"),
]


OJ_DATES = {"32024R1689": "2024-07-12", "32026R1744": "2026-07-24"}  # publication in the OJ


class ManifestEntry(BaseModel):
    key: str
    celex: str
    lang: str
    url: str
    resolved_url: str
    sha256: str
    fetched_at: str


def raw_path(corpus_dir: Path, key: str, lang: str) -> Path:
    return corpus_dir / "raw" / f"{key}.{lang}.xhtml"


def load_manifest(corpus_dir: Path) -> list[ManifestEntry]:
    path = corpus_dir / "manifest.json"
    if not path.exists():
        return []
    return [ManifestEntry(**e) for e in json.loads(path.read_text(encoding="utf-8"))]


def _write_manifest(corpus_dir: Path, entries: list[ManifestEntry]) -> None:
    data = [e.model_dump() for e in entries]
    (corpus_dir / "manifest.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )


def _download(client: httpx.Client, url: str, lang_code: str) -> httpx.Response:
    response = client.get(
        url,
        headers={
            "Accept": "application/xhtml+xml, text/html;q=0.9",
            "Accept-Language": lang_code,
            "User-Agent": USER_AGENT,
        },
        follow_redirects=True,
        timeout=60,
    )
    if response.status_code != 200 or not response.content:
        raise ManifestError(f"{url} [{lang_code}]: HTTP {response.status_code}, no document")
    if "html" not in response.headers.get("content-type", ""):
        raise ManifestError(f"{url} [{lang_code}]: unexpected {response.headers['content-type']}")
    return response


def fetch_all(dest: Path, client: httpx.Client, update: bool = False) -> list[ManifestEntry]:
    """Download every source in every language into `dest/raw/` and write `dest/manifest.json`.

    An existing file whose content changed upstream is an error unless `update` is true.
    """
    previous = {(e.key, e.lang): e for e in load_manifest(dest)}
    (dest / "raw").mkdir(parents=True, exist_ok=True)
    entries: list[ManifestEntry] = []
    for source in SOURCES:
        url = CELLAR_URL.format(celex=source.celex)
        for lang, code in LANGS.items():
            response = _download(client, url, code)
            digest = hashlib.sha256(response.content).hexdigest()
            old = previous.get((source.key, lang))
            if old and old.sha256 != digest and not update:
                raise ManifestError(
                    f"{source.key}.{lang} changed upstream ({old.sha256[:12]} -> {digest[:12]}); "
                    "rerun with --update to accept the new version"
                )
            raw_path(dest, source.key, lang).write_bytes(response.content)
            entries.append(
                ManifestEntry(
                    key=source.key,
                    celex=source.celex,
                    lang=lang,
                    url=url,
                    resolved_url=str(response.url),
                    sha256=digest,
                    fetched_at=datetime.now(UTC).date().isoformat(),
                )
            )
    _write_manifest(dest, entries)
    return entries


def verify_manifest(corpus_dir: Path) -> None:
    """Raise ManifestError if a raw file is missing or differs from its recorded hash."""
    entries = load_manifest(corpus_dir)
    if not entries:
        raise ManifestError(f"no manifest in {corpus_dir}")
    for e in entries:
        path = raw_path(corpus_dir, e.key, e.lang)
        if not path.exists():
            raise ManifestError(f"missing {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != e.sha256:
            raise ManifestError(f"hash mismatch for {path}")
