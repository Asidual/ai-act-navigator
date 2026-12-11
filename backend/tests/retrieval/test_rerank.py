import pytest
import torch

from navigator.retrieval.rerank import RERANKERS, CrossEncoderReranker, get_reranker


class FakeModel:
    def __init__(self, fail=False):
        self.fail, self.seen = fail, []

    def predict(self, pairs, batch_size, show_progress_bar):
        self.seen.append((batch_size, torch.get_num_threads()))
        if self.fail:
            raise RuntimeError("boom")
        return [0.5] * len(pairs)


def test_variants_share_the_model_and_differ_only_in_how_it_runs():
    ref = RERANKERS["bge-reranker-v2-m3"]
    assert (ref.backend, ref.dtype, ref.batch_size, ref.threads) == ("torch", "fp32", 16, None)
    assert {s.model_id for s in RERANKERS.values()} == {"BAAI/bge-reranker-v2-m3"}
    assert RERANKERS["bge-reranker-v2-m3-b50"].batch_size == 50
    assert RERANKERS["bge-reranker-v2-m3-t24"].threads == 24
    assert RERANKERS["bge-reranker-v2-m3-bf16"].dtype == "bf16"
    assert RERANKERS["bge-reranker-v2-m3-int8"].dtype == "int8"
    assert RERANKERS["bge-reranker-v2-m3-onnx"].onnx_file == "onnx/model.onnx"
    assert (
        RERANKERS["bge-reranker-v2-m3-onnx-int8"].onnx_file == "onnx/model_qint8_avx512_vnni.onnx"
    )


def test_batch_size_and_threads_reach_predict():
    model = FakeModel()
    before = torch.get_num_threads()
    rr = CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3-t24"], "t24", model=model)
    assert rr.score("q", ["a", "b"]) == [0.5, 0.5]
    assert model.seen == [(16, 24)]
    assert torch.get_num_threads() == before


def test_reference_keeps_torch_threads():
    model = FakeModel()
    before = torch.get_num_threads()
    CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3"], "ref", model=model).score("q", ["a"])
    assert model.seen == [(16, before)]


def test_threads_are_restored_after_an_error():
    before = torch.get_num_threads()
    rr = CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3-t24"], "t24", model=FakeModel(True))
    with pytest.raises(RuntimeError):
        rr.score("q", ["a"])
    assert torch.get_num_threads() == before


def test_empty_texts_score_nothing():
    model = FakeModel()
    rr = CrossEncoderReranker(RERANKERS["bge-reranker-v2-m3"], "r", model=model)
    assert rr.score("q", []) == []
    assert model.seen == []


def test_onnx_key_without_export_names_the_command(tmp_path):
    with pytest.raises(FileNotFoundError, match="navigator index export-reranker"):
        get_reranker("bge-reranker-v2-m3-onnx-int8", models_dir=tmp_path)


def test_none_and_unknown_keys():
    assert get_reranker("none") is None
    with pytest.raises(KeyError):
        get_reranker("nope")


class FakeTokenizer:
    """Token ids = one id per word of query and text; pads to the longest in the batch."""

    def __call__(self, queries, texts, padding, truncation, max_length, return_tensors):
        import numpy as np

        rows = [
            [1] * len(q.split()) + [1] * len(t.split()) for q, t in zip(queries, texts, strict=True)
        ]
        width = max(len(r) for r in rows)
        ids = np.array([r + [0] * (width - len(r)) for r in rows], dtype=np.int64)
        return {"input_ids": ids, "attention_mask": (ids > 0).astype(np.int64)}


class FakeSession:
    """Logit = number of tokens; records the batch sizes it saw."""

    def __init__(self):
        self.batches = []

    def run(self, outputs, feeds):
        self.batches.append(len(feeds["input_ids"]))
        return [feeds["attention_mask"].sum(axis=1, keepdims=True).astype("float32") - 3.0]


def test_onnx_predict_keeps_input_order_and_applies_sigmoid():
    import math

    from navigator.retrieval.rerank import OnnxCrossEncoder

    session = FakeSession()
    model = OnnxCrossEncoder(session, FakeTokenizer(), max_length=512)
    pairs = [("q", "a b c d"), ("q", "a"), ("q", "a b")]  # 5, 2 and 3 tokens
    scores = model.predict(pairs, batch_size=2, show_progress_bar=False)
    expected = [1 / (1 + math.exp(-(n - 3))) for n in (5, 2, 3)]
    assert [round(s, 6) for s in scores] == [round(e, 6) for e in expected]
    assert session.batches == [2, 1]
