"""Reranker benchmark (phase D): every reranker key scores the same fused candidates.

The fused candidates of each question are computed once (hybrid search, as before the
rerank in `hybrid_rerank`). The keys run in one process, interleaved per question and
rotated (`bench_order`), because the timing of the same rerank drifts by seconds between
runs on the reference machine. Agreement is measured against the fp32 reference key.
"""

import json
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from navigator.eval.metrics import recall_at_k, reciprocal_rank

REFERENCE = "bge-reranker-v2-m3"
FIXED_QUESTIONS = [
    ("What is the capital of France?", "en"),  # must stay irrelevant (rule: top < 0.05)
    ("Who must carry out a fundamental rights impact assessment?", "en"),
    ("Quali pratiche di IA sono vietate?", "it"),
]


def bench_order(n_questions: int, variants: list[str]) -> list[list[str]]:
    """For question i, the variants rotated by i: each one comes first equally often."""
    m = len(variants)
    return [variants[i % m :] + variants[: i % m] for i in range(n_questions)]


def _order(values: list[float]) -> np.ndarray:
    return np.argsort(-np.asarray(values, dtype=np.float64), kind="stable")


def agreement(ref: list[float], other: list[float], set_k: int = 8, order_k: int = 5) -> dict:
    """Spearman correlation of the two score lists (ranks, no tie correction), whether the
    top `set_k` holds the same chunks and whether the top `order_k` is in the same order."""
    a, b = _order(ref), _order(other)
    if len(ref) > 1:
        ranks_a, ranks_b = np.empty(len(ref)), np.empty(len(ref))
        ranks_a[a], ranks_b[b] = np.arange(len(ref)), np.arange(len(ref))
        spearman = round(float(np.corrcoef(ranks_a, ranks_b)[0, 1]), 6)
    else:
        spearman = 1.0
    return {
        "spearman": spearman,
        "same_top8": set(a[:set_k].tolist()) == set(b[:set_k].tolist()),
        "same_top5_order": a[:order_k].tolist() == b[:order_k].tolist(),
    }


def ranked_provisions(provision_ids: list[str], scores: list[float]) -> list[str]:
    return [provision_ids[i] for i in _order(scores)]


def summarize(
    variant: str,
    ref_scores: list[list[float]],
    scores: list[list[float]],
    ms: list[float],
    expected: list[list[str]],
    provision_ids: list[list[str]],
    ref_p50: float,
) -> dict[str, Any]:
    """One row of the bench table. Recall@5 and MRR ignore partial-chunk flags (the
    retrieval eval uses them), the same way for every variant."""
    agree = [agreement(r, s) for r, s in zip(ref_scores, scores, strict=True)]
    ranked = [ranked_provisions(p, s) for p, s in zip(provision_ids, scores, strict=True)]
    p50 = float(np.percentile(ms, 50))
    return {
        "variant": variant,
        "n": len(ms),
        "p50_ms": round(p50, 1),
        "p95_ms": round(float(np.percentile(ms, 95)), 1),
        "speedup_p50": round(ref_p50 / p50, 3) if p50 else None,
        "spearman_mean": round(float(np.mean([a["spearman"] for a in agree])), 4),
        "same_top8_share": round(float(np.mean([a["same_top8"] for a in agree])), 4),
        "same_top5_order_share": round(float(np.mean([a["same_top5_order"] for a in agree])), 4),
        "recall@5": round(
            float(np.mean([recall_at_k(r, e, 5) for r, e in zip(ranked, expected, strict=True)])),
            4,
        ),
        "mrr": round(
            float(np.mean([reciprocal_rank(r, e) for r, e in zip(ranked, expected, strict=True)])),
            4,
        ),
    }


def run_bench(
    retriever,
    items: list,
    variants: list[str],
    load: Callable[[str], Any],
    out_dir: Path,
    split: str,
    meta: dict[str, Any],
    echo: Callable[[str], None] = print,
    candidates: int = 50,
) -> dict[str, dict]:
    """Score `items` (golden items) with every key in `variants` (the reference first) and
    write `<split>-candidates.json` and one `<split>-<key>.json` per key into `out_dir`.
    `load(key)` returns a reranker. Returns the summary row of each key."""
    import psutil
    import torch

    if variants[0] != REFERENCE:
        raise ValueError(f"the first variant must be the reference {REFERENCE!r}")
    out_dir.mkdir(parents=True, exist_ok=True)

    def fused(question: str, lang: str):
        return retriever.search(
            question, lang, mode="hybrid", k=candidates, candidates=candidates
        ).hits

    questions = []
    for item in items:
        hits = fused(item.question, item.lang)
        questions.append({
            "id": item.id, "lang": item.lang, "question": item.question,
            "expected": item.expected_provisions,
            "chunk_ids": [h.chunk_id for h in hits],
            "provision_ids": [h.provision_id for h in hits],
            "passages": [h.passage for h in hits],
        })  # fmt: skip
    saved = [{k: v for k, v in q.items() if k != "passages"} for q in questions]
    (out_dir / f"{split}-candidates.json").write_text(
        json.dumps({"meta": meta, "items": saved}, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8", newline="\n",
    )  # fmt: skip
    echo(f"{len(questions)} questions, fused candidates saved")

    process = psutil.Process()
    rerankers, loading = {}, {}
    for key in variants:
        rss, start = process.memory_info().rss, time.perf_counter()
        rerankers[key] = load(key)
        loading[key] = {
            "load_s": round(time.perf_counter() - start, 2),
            "rss_load_mb": round((process.memory_info().rss - rss) / 1e6, 1),
        }
        echo(f"loaded {key}: {loading[key]}")

    first = questions[0]
    for key in variants:  # warm-up, not counted
        rerankers[key].score(first["question"], first["passages"])

    scores: dict[str, list[list[float]]] = {k: [] for k in variants}
    ms: dict[str, list[float]] = {k: [] for k in variants}
    for i, order in enumerate(bench_order(len(questions), variants)):
        q = questions[i]
        for key in order:
            start = time.perf_counter()
            s = rerankers[key].score(q["question"], q["passages"])
            ms[key].append(round((time.perf_counter() - start) * 1000, 1))
            scores[key].append([round(x, 6) for x in s])
        echo(f"{i + 1}/{len(questions)} {q['id']} " + " ".join(
            f"{k.removeprefix(REFERENCE) or 'fp32'}={ms[k][-1] / 1000:.1f}s" for k in variants
        ))  # fmt: skip

    fixed: dict[str, list[dict]] = {k: [] for k in variants}
    for question, lang in FIXED_QUESTIONS:
        passages = [h.passage for h in fused(question, lang)]
        for key in variants:
            top = max(rerankers[key].score(question, passages), default=None)
            fixed[key].append({"question": question, "lang": lang, "top": top})

    memory = process.memory_info()
    run_meta = {
        **meta,
        "split": split,
        "variants": variants,
        "candidates": candidates,
        "torch_threads": torch.get_num_threads(),
        "cpu_capability": torch.backends.cpu.get_cpu_capability(),
        "peak_memory_mb": round(memory.peak_wset / 1e6, 1)
        if hasattr(memory, "peak_wset")
        else None,
        "note": "keys run interleaved in one process; recall@5 and MRR ignore partial chunks",
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    ref_p50 = float(np.percentile(ms[REFERENCE], 50))
    summaries = {}
    for key in variants:
        summaries[key] = summarize(
            key, scores[REFERENCE], scores[key], ms[key],
            [q["expected"] for q in questions], [q["provision_ids"] for q in questions], ref_p50,
        )  # fmt: skip
        body = {
            "meta": run_meta,
            **loading[key],
            "summary": summaries[key],
            "fixed": fixed[key],
            "items": [
                {"id": q["id"], "ms": t, "scores": s}
                for q, t, s in zip(questions, ms[key], scores[key], strict=True)
            ],
        }
        (out_dir / f"{split}-{key}.json").write_text(
            json.dumps(body, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    return summaries
