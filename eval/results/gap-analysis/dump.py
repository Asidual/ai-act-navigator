"""Scratch: full ranked lists per stage for dev items (never test). Read-only on the DB."""
import json, sys, time
from navigator.config import get_settings
from navigator.golden.schema import load_golden
from navigator.eval.retrieval import select_items
from navigator.index.db import connect
from navigator.index.embed import get_embedder
from navigator.retrieval.rerank import get_reranker
from navigator.retrieval.search import Retriever, dense_search, lexical_search
from navigator.retrieval.expand import parse_expand

OUT = sys.argv[1]
s = get_settings()
items = select_items(load_golden(s.eval_dir / "golden" / "qa.jsonl"), "dev", False)
assert all(i.split == "dev" for i in items)
emb = get_embedder("e5-base")
base = get_reranker(s.reranker)
class Cached:
    name = base.name
    def __init__(self): self.c = {}
    def score(self, q, texts):
        miss = [t for t in texts if (q, t) not in self.c]
        if miss:
            for t, sc in zip(miss, base.score(q, miss), strict=True): self.c[(q, t)] = float(sc)
        return [self.c[(q, t)] for t in texts]
rr = Cached()
done = set()
try:
    for l in open(OUT, encoding="utf-8"): done.add(json.loads(l)["id"])
except FileNotFoundError: pass
with connect(s.database_url) as conn, open(OUT, "a", encoding="utf-8", newline="\n") as f:
    r = Retriever(conn, emb, rr)
    for n, it in enumerate(items):
        if it.id in done: continue
        t = time.time()
        qv = emb.embed_query(it.question)
        d200 = dense_search(conn, qv, "e5-base", it.lang, 300)
        l200 = lexical_search(conn, it.question, it.lang, 300)
        res = r.search(it.question, it.lang, k=50, candidates=50, trace=True)
        rer = [(h.chunk_id, h.relevance) for h in res.hits]
        pin = r.search(it.question, it.lang, k=50, candidates=50, expand=parse_expand("pin:3"))
        pinl = [(h.chunk_id, h.relevance) for h in pin.hits]
        f.write(json.dumps(dict(id=it.id, lang=it.lang, type=it.type, pair=it.pair, expected=it.expected_provisions,
            acceptable=it.acceptable_provisions, dense=d200, lexical=l200, fused=res.stages["fused"], rerank=rer, pin3=pinl)) + "\n")
        f.flush()
        print(n, it.id, round(time.time() - t, 1), flush=True)
