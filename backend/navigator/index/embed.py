"""Text embedders. All run locally on CPU so local runs and CI produce the same vectors."""

import hashlib
import re
from typing import Protocol

import numpy as np
from sentence_transformers import SentenceTransformer

EMBEDDERS = {
    "e5-base": "intfloat/multilingual-e5-base",
    "bge-m3": "BAAI/bge-m3",
}


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


class SentenceTransformerEmbedder:
    """L2-normalised float32 embeddings; E5 models get their "passage: "/"query: " prefixes."""

    def __init__(self, model_id: str, name: str | None = None, batch_size: int = 16):
        self.model_id = model_id
        self.name = name or model_id
        self.batch_size = batch_size
        self._e5 = "e5" in model_id.lower()
        self.model = SentenceTransformer(model_id, device="cpu")

    def _encode(self, texts: list[str]) -> np.ndarray:
        vectors = self.model.encode(
            texts,
            batch_size=self.batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return np.asarray(vectors, dtype=np.float32)

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return self._encode([f"passage: {t}" if self._e5 else t for t in texts])

    def embed_query(self, text: str) -> np.ndarray:
        return self._encode([f"query: {text}" if self._e5 else text])[0]


class HashEmbedder:
    """Deterministic bag-of-words hashing embedder for tests (no model download)."""

    def __init__(self, dim: int = 64):
        self.dim = dim
        self.name = f"hash-{dim}"

    def _one(self, text: str) -> np.ndarray:
        vec = np.zeros(self.dim, dtype=np.float32)
        for token in re.findall(r"\w+", text.lower()):
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            vec[int.from_bytes(digest[:4], "little") % self.dim] += 1.0
        norm = np.linalg.norm(vec)
        if norm == 0:
            vec[0] = 1.0
            norm = 1.0
        return vec / norm

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return np.stack([self._one(t) for t in texts]) if texts else np.zeros((0, self.dim))

    def embed_query(self, text: str) -> np.ndarray:
        return self._one(text)


def get_embedder(name: str) -> Embedder:
    if name.startswith("hash-"):
        return HashEmbedder(int(name.split("-")[1]))
    return SentenceTransformerEmbedder(EMBEDDERS[name], name=name)
