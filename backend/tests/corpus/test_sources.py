import hashlib
import json

import httpx
import pytest

from navigator.corpus.sources import (
    SOURCES,
    ManifestError,
    fetch_all,
    verify_manifest,
)

XHTML = b'<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><body>x</body></html>'


def make_client(body: bytes = XHTML, status: int = 200, seen: list | None = None):
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(request)
        return httpx.Response(
            status, content=body, headers={"content-type": "application/xhtml+xml;charset=UTF-8"}
        )

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_fetch_sends_cellar_headers(tmp_path):
    seen: list[httpx.Request] = []
    fetch_all(tmp_path, make_client(seen=seen))
    urls = {str(r.url) for r in seen}
    assert "http://publications.europa.eu/resource/celex/02024R1689-20260727" in urls
    assert all("application/xhtml+xml" in r.headers["accept"] for r in seen)
    langs = {r.headers["accept-language"] for r in seen}
    assert langs == {"eng", "ita"}


def test_fetch_writes_manifest_with_sha256(tmp_path):
    fetch_all(tmp_path, make_client())
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert len(manifest) == len(SOURCES) * 2 == 6
    for entry in manifest:
        assert entry["sha256"] == hashlib.sha256(XHTML).hexdigest()
        assert (tmp_path / "raw" / f"{entry['key']}.{entry['lang']}.xhtml").read_bytes() == XHTML


def test_fetch_refuses_changed_content_without_update(tmp_path):
    fetch_all(tmp_path, make_client())
    changed = XHTML.replace(b"x</body>", b"y</body>")
    with pytest.raises(ManifestError):
        fetch_all(tmp_path, make_client(body=changed))
    fetch_all(tmp_path, make_client(body=changed), update=True)
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest[0]["sha256"] == hashlib.sha256(changed).hexdigest()


def test_fetch_rejects_non_xhtml(tmp_path):
    with pytest.raises(ManifestError):
        fetch_all(tmp_path, make_client(body=b"", status=202))


def test_verify_manifest_detects_tampering(tmp_path):
    fetch_all(tmp_path, make_client())
    verify_manifest(tmp_path)
    victim = next((tmp_path / "raw").iterdir())
    victim.write_bytes(b"tampered")
    with pytest.raises(ManifestError):
        verify_manifest(tmp_path)


def test_manifest_uses_lf_line_endings(tmp_path):
    fetch_all(tmp_path, make_client())
    assert b"\r\n" not in (tmp_path / "manifest.json").read_bytes()
