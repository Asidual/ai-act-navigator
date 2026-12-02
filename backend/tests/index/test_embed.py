import numpy as np

from navigator.index import embed
from navigator.index.embed import EMBEDDERS, HashEmbedder, SentenceTransformerEmbedder


class RecordingModel:
    def __init__(self, *args, **kwargs):
        self.inputs: list[list[str]] = []

    def encode(self, texts, **kwargs):
        self.inputs.append(list(texts))
        return np.ones((len(texts), 4), dtype=np.float32) / 2.0


def test_e5_prefixes(monkeypatch):
    monkeypatch.setattr(embed, "SentenceTransformer", RecordingModel)
    embedder = SentenceTransformerEmbedder(EMBEDDERS["e5-base"], name="e5-base")
    embedder.embed_documents(["a text"])
    embedder.embed_query("a question")
    assert embedder.model.inputs == [["passage: a text"], ["query: a question"]]
    assert embedder.name == "e5-base"


def test_bge_has_no_prefix(monkeypatch):
    monkeypatch.setattr(embed, "SentenceTransformer", RecordingModel)
    embedder = SentenceTransformerEmbedder(EMBEDDERS["bge-m3"], name="bge-m3")
    embedder.embed_documents(["a text"])
    assert embedder.model.inputs == [["a text"]]


def test_hash_embedder_normalised_and_deterministic():
    e = HashEmbedder(dim=64)
    a = e.embed_documents(["prohibited AI practices", "other"])
    b = e.embed_documents(["prohibited AI practices", "other"])
    assert a.shape == (2, 64) and a.dtype == np.float32
    assert np.allclose(a, b)
    assert np.allclose(np.linalg.norm(a, axis=1), 1.0)
    assert np.allclose(e.embed_query("prohibited AI practices"), a[0])


def test_explicit_database_url_is_used_as_is():
    from navigator.index.db import resolve_database_url

    url = "postgresql://user:pw@db:5432/x"
    assert resolve_database_url(url) == url
