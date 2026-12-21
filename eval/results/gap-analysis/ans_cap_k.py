"""Scratch experiment (dev only, never test): the product answer path, except that the 8
passages shown hold at most MAXREC recitals (recitals beyond that give way to the next
binding provisions in the reranked order). Nothing in the repository is changed."""
import json, sys
from pathlib import Path
from navigator.config import get_settings
from navigator.answer.graph import build_answer_graph
from navigator.answer.grade import grading_options
from navigator.answer.llm import ollama_stream
from navigator.eval.answers import run_answer_eval
from navigator.eval.retrieval import select_items
from navigator.golden.schema import load_golden, golden_sha256
from navigator.index.db import connect
from navigator.index.embed import get_embedder
from navigator.retrieval.rerank import get_reranker
from navigator.retrieval.search import Retriever, SearchResult

OUT = Path(sys.argv[1]); MAXREC = int(sys.argv[2]); K = int(sys.argv[3])
s = get_settings()
gp = s.eval_dir / "golden" / "qa.jsonl"
items = [i for i in select_items(load_golden(gp), "dev", False) if not i.id.startswith("tr-")]
assert all(i.split == "dev" for i in items) and len(items) == 86, len(items)

class Capped(Retriever):
    def search(self, query, lang, mode="hybrid_rerank", k=8, candidates=50, **kw):
        res = super().search(query, lang, mode=mode, k=candidates, candidates=candidates, **kw)
        out, n = [], 0
        for h in res.hits:
            if len(out) >= k: break
            if "/rct_" in h.provision_id:
                if n >= MAXREC: continue
                n += 1
            out.append(h)
        out = [h.model_copy(update={"rank": r}) for r, h in enumerate(out, 1)]
        return SearchResult(hits=out, timings_ms=res.timings_ms, stages=res.stages)

meta = {"split": "dev", "scratch_experiment": f"{K} passages shown, at most {MAXREC} recitals", "model": s.answer_model,
        "reranker": s.reranker, "candidates": 50, "grade": "off", "search_expand": s.search_expand,
        "search_expand_langs": s.search_expand_langs, "golden_sha256": golden_sha256(gp)}
def progress(n, total, item): print(f"{n}/{total} {item.id} {item.type} -> {item.reason}", flush=True)
with connect(s.database_url) as conn:
    r = Capped(conn, get_embedder(s.embedder), get_reranker(s.reranker))
    graph = build_answer_graph(r, ollama_stream(s.answer_model), threshold=0.0, k=K, candidates=50,
                               search_options=s.search_options, **grading_options("off", s.answer_model))
    run = run_answer_eval(items, graph, meta, progress=progress, checkpoint=OUT.with_suffix(".partial.jsonl"))
OUT.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
OUT.with_suffix(".partial.jsonl").unlink(missing_ok=True)
print(json.dumps(run.metrics))
