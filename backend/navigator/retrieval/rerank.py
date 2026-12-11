"""Cross-encoder rerankers, run locally on CPU.

Every key runs the same model, `BAAI/bge-reranker-v2-m3`; the keys differ only in how it
runs: precision (fp32, bf16, int8), runtime (PyTorch or ONNX Runtime), batch size and
threads. Phase D chose
among them with `navigator eval rerank-bench` (see eval/results/notes.md).
"""

from functools import cache
from pathlib import Path
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict

MODEL_ID = "BAAI/bge-reranker-v2-m3"
ONNX_EXPORT = "bge-reranker-v2-m3-onnx"  # folder under Settings.models_dir
ONNX_FP32 = "onnx/model.onnx"
ONNX_INT8 = "onnx/model_qint8_avx512_vnni.onnx"
MAX_LENGTH = 512


class RerankerSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    model_id: str = MODEL_ID
    backend: Literal["torch", "onnx"] = "torch"
    dtype: Literal["fp32", "bf16", "int8"] = "fp32"  # int8: PyTorch dynamic quantization
    onnx_file: str | None = None  # inside <models_dir>/<ONNX_EXPORT>
    batch_size: int = 16
    threads: int | None = None  # torch intra-op threads; None keeps torch's default


RERANKERS: dict[str, RerankerSpec] = {
    "bge-reranker-v2-m3": RerankerSpec(),  # the reference: fp32, batch 16
    "bge-reranker-v2-m3-b32": RerankerSpec(batch_size=32),
    "bge-reranker-v2-m3-b50": RerankerSpec(batch_size=50),
    "bge-reranker-v2-m3-t24": RerankerSpec(threads=24),
    "bge-reranker-v2-m3-bf16": RerankerSpec(dtype="bf16"),
    "bge-reranker-v2-m3-int8": RerankerSpec(dtype="int8"),
    "bge-reranker-v2-m3-onnx": RerankerSpec(backend="onnx", onnx_file=ONNX_FP32),
    "bge-reranker-v2-m3-onnx-int8": RerankerSpec(backend="onnx", onnx_file=ONNX_INT8),
}


class Reranker(Protocol):
    name: str

    def score(self, query: str, texts: list[str]) -> list[float]: ...


def _models_dir() -> Path:
    from navigator.config import get_settings

    return get_settings().models_dir


@cache
def _load(model_id: str, backend: str, dtype: str, onnx_file: str | None, models_dir: Path):
    from sentence_transformers import CrossEncoder

    if backend == "onnx":
        folder = models_dir / ONNX_EXPORT
        if not (folder / onnx_file).exists():
            raise FileNotFoundError(
                f"{folder / onnx_file} not found: run `uv run navigator index export-reranker`"
                " (needs `uv sync --extra onnx`)"
            )
        return OnnxCrossEncoder.load(folder, onnx_file)
    kwargs = {}
    if dtype == "bf16":
        import torch

        kwargs["model_kwargs"] = {"torch_dtype": torch.bfloat16}
    model = CrossEncoder(model_id, max_length=MAX_LENGTH, device="cpu", **kwargs)
    if dtype == "int8":
        import torch
        from torch.ao.quantization import quantize_dynamic

        # in place: the Linear layers are swapped wherever CrossEncoder keeps them
        quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8, inplace=True)
    return model


def load_cross_encoder(spec: RerankerSpec, models_dir: Path):
    """The CrossEncoder for `spec`; keys that differ only in batch size or threads share one
    loaded model in a process."""
    model_dir = models_dir if spec.backend == "onnx" else Path()
    return _load(spec.model_id, spec.backend, spec.dtype, spec.onnx_file, model_dir)


class OnnxCrossEncoder:
    """The model exported to ONNX, scored with ONNX Runtime: the same tokenizer, pairs and
    sigmoid as sentence-transformers' CrossEncoder (which cannot load ONNX here: its
    `onnx` extra needs an older transformers). Pairs are scored in order of length, as
    CrossEncoder does, so a batch pads little."""

    def __init__(self, session, tokenizer, max_length: int = MAX_LENGTH):
        self.session, self.tokenizer, self.max_length = session, tokenizer, max_length

    @classmethod
    def load(cls, folder: Path, onnx_file: str) -> "OnnxCrossEncoder":
        import onnxruntime as ort
        from transformers import AutoTokenizer

        session = ort.InferenceSession(str(folder / onnx_file), providers=["CPUExecutionProvider"])
        return cls(session, AutoTokenizer.from_pretrained(str(folder)))

    def predict(self, pairs, batch_size: int, show_progress_bar: bool = False) -> list[float]:
        import numpy as np

        order = sorted(range(len(pairs)), key=lambda i: -len(pairs[i][0]) - len(pairs[i][1]))
        scores = np.zeros(len(pairs), dtype=np.float64)
        for start in range(0, len(order), batch_size):
            batch = order[start : start + batch_size]
            enc = self.tokenizer(
                [pairs[i][0] for i in batch], [pairs[i][1] for i in batch], padding=True,
                truncation=True, max_length=self.max_length, return_tensors="np",
            )  # fmt: skip
            feeds = {k: enc[k].astype(np.int64) for k in ("input_ids", "attention_mask")}
            logits = self.session.run(None, feeds)[0][:, 0].astype(np.float64)
            scores[batch] = 1 / (1 + np.exp(-logits))
        return scores.tolist()


class CrossEncoderReranker:
    def __init__(self, spec: RerankerSpec, name: str, model=None):
        """`model`: an object with CrossEncoder's `predict`; loaded from `spec` if omitted."""
        self.spec = spec
        self.name = name
        self.model = model if model is not None else load_cross_encoder(spec, _models_dir())

    def score(self, query: str, texts: list[str]) -> list[float]:
        if not texts:
            return []
        pairs = [(query, t) for t in texts]
        if self.spec.threads is None:
            scores = self._predict(pairs)
        else:
            import torch

            before = torch.get_num_threads()
            torch.set_num_threads(self.spec.threads)
            try:
                scores = self._predict(pairs)
            finally:
                torch.set_num_threads(before)
        return [float(s) for s in scores]

    def _predict(self, pairs):
        return self.model.predict(pairs, batch_size=self.spec.batch_size, show_progress_bar=False)


def get_reranker(name: str, models_dir: Path | None = None) -> Reranker | None:
    """`none` disables reranking; otherwise a key of RERANKERS."""
    if name == "none":
        return None
    spec = RERANKERS[name]
    model = load_cross_encoder(spec, models_dir if models_dir is not None else _models_dir())
    return CrossEncoderReranker(spec, name=name, model=model)


def export_onnx(models_dir: Path) -> Path:
    """Export the model to ONNX locally (fp32), then quantize it to int8 with ONNX Runtime's
    dynamic quantization, into `<models_dir>/<ONNX_EXPORT>`. Needs the `onnx` extra.

    The trace runs eager attention on a padded batch of two pairs, so the attention mask is
    part of the graph (traced on one unpadded pair, it could be dropped as a constant). The
    weights pass the 2 GB protobuf limit, so each model keeps them in one `.data` file."""
    import shutil
    import tempfile

    import onnx
    import torch
    from onnxruntime.quantization import QuantType, quantize_dynamic
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    folder = models_dir / ONNX_EXPORT
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "onnx").mkdir(parents=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_ID, attn_implementation="eager"
    ).eval()
    tokenizer.save_pretrained(str(folder))
    sample = tokenizer(
        ["a question", "a longer question about high-risk systems"],
        ["a passage", "a much longer passage of legal text with many more words in it"],
        padding=True, return_tensors="pt",
    )  # fmt: skip
    with tempfile.TemporaryDirectory() as tmp:
        traced = Path(tmp) / "model.onnx"
        with torch.no_grad():
            torch.onnx.export(
                model, (sample["input_ids"], sample["attention_mask"]), str(traced),
                input_names=["input_ids", "attention_mask"], output_names=["logits"],
                dynamic_axes={"input_ids": {0: "batch", 1: "seq"},
                              "attention_mask": {0: "batch", 1: "seq"}, "logits": {0: "batch"}},
                opset_version=17, dynamo=False,
            )  # fmt: skip
        onnx.save_model(
            onnx.load(str(traced)), str(folder / ONNX_FP32), save_as_external_data=True,
            all_tensors_to_one_file=True, location=Path(ONNX_FP32).name + ".data",
        )  # fmt: skip
    quantize_dynamic(
        str(folder / ONNX_FP32), str(folder / ONNX_INT8), weight_type=QuantType.QInt8,
        use_external_data_format=True,
    )  # fmt: skip
    return folder
