"""Cross-encoder rerankers, run locally on CPU."""

from typing import Protocol

RERANKERS = {"bge-reranker-v2-m3": "BAAI/bge-reranker-v2-m3"}


class Reranker(Protocol):
    name: str

    def score(self, query: str, texts: list[str]) -> list[float]: ...


class CrossEncoderReranker:
    def __init__(self, model_id: str = RERANKERS["bge-reranker-v2-m3"], name: str | None = None,
                 max_length: int = 512, batch_size: int = 16):  # fmt: skip
        from sentence_transformers import CrossEncoder

        self.name = name or model_id
        self.batch_size = batch_size
        self.model = CrossEncoder(model_id, max_length=max_length, device="cpu")

    def score(self, query: str, texts: list[str]) -> list[float]:
        if not texts:
            return []
        scores = self.model.predict(
            [(query, t) for t in texts], batch_size=self.batch_size, show_progress_bar=False
        )
        return [float(s) for s in scores]


def get_reranker(name: str) -> Reranker | None:
    """`none` disables reranking; otherwise a key of RERANKERS."""
    if name == "none":
        return None
    return CrossEncoderReranker(RERANKERS[name], name=name)
