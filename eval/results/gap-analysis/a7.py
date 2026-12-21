import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
D={json.loads(l)["id"]:json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")}
def prod(d): return [c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])]
def cap(lst,k=12,m=2):
    out=[];n=0
    for c in lst:
        if len(out)>=k: break
        if isrec(c):
            if n>=m: continue
            n+=1
        out.append(c)
    return out
run=json.load(open(S+"dev-answers-k12-recital-cap2.json",encoding="utf-8"))
base={i["id"]:i for i in json.load(open(root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json",encoding="utf-8"))["items"]}
c=collections.Counter(); mism=0
for i in run["items"]:
    if i["type"]=="unanswerable": continue
    t=cap(prod(D[i["id"]])); tp=[pid(x) for x in t]
    if any(x not in tp for x in i["cited"]): mism+=1
    if i["abstained"]: continue
    for e in i["expected"]:
        shown=any(covers(pid(x),e,x not in partial) for x in t); cited=any(covers(x,e) for x in i["cited"])
        c[("shown" if shown else "not shown","cited" if cited else "not cited")]+=1
        if shown and not cited: print("  shown, not cited:", i["id"], e, "rank shown", next(n for n,x in enumerate(t,1) if covers(pid(x),e,x not in partial)), "cited", i["cited"])
print("mismatch", mism, dict(c))
for k in ("mh-0019","qa-0188"):
    i=next(x for x in run["items"] if x["id"]==k); b=base[k]
    print("\n##",k,"Q:",i["question"]); print("expected",i["expected"]); print("base shown", [pid(x) for x in prod(D[k])[:8]]); print("base cited",b["cited"]); print("cap shown",[pid(x) for x in cap(prod(D[k]))]); print("cap cited",i["cited"]); print("cap answer:", i["answer"][:700])
import statistics
print("gen p50 s base", statistics.median(x["timings_ms"].get("generate",0) for x in base.values())/1000, "cap", statistics.median(x["timings_ms"].get("generate",0) for x in run["items"])/1000)
