import json, sys, io, collections, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
D=[json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")]
A=[d for d in D if d["type"]!="unanswerable"]
def prod(d): return [c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])]
def rer(d): return [c for c,_ in d["rerank"]]
def slots(lst, k, maxrec):
    out=[]; later=[]; n=0
    for c in lst:
        if len(out)>=k: later.append(c); continue
        if isrec(c):
            if n<maxrec: out.append(c); n+=1
            else: later.append(c)
        else: out.append(c)
    return out+later
def tok(lst): return sum(len(chunks[c]["embed_text"])//4 for c in lst)
print("shown-set recall (share of expected provisions among the passages shown) and prompt size")
def row(name, f, sel=lambda d:True):
    its=[d for d in A if sel(d)]
    r=[rec(f(d),d["expected"],10**6) for d in its]; b=[rec(prod(d)[:8],d["expected"],10**6) for d in its]
    lo,hi=boot(b,r); t=sorted(tok(f(d)) for d in its)
    full=sum(x==1 for x in r)
    print(f"{name:44s} n={len(its)} recall {sum(r)/len(its):.3f} d={sum(r)/len(its)-sum(b)/len(its):+.3f} ({lo:+.3f},{hi:+.3f}) l/g {sum(x<y for x,y in zip(r,b))}/{sum(x>y for x,y in zip(r,b))} all-expected-shown {full}  tokens p50 {t[len(t)//2]} max {t[-1]}")
for nm,sel in (("ALL",lambda d:True),("originals (74)",lambda d:not d["id"].startswith("tr-")),("multi-hop",lambda d:d["type"]=="multi_hop"),("factual",lambda d:d["type"]=="factual")):
    print("--",nm)
    row("product top 8", lambda d: prod(d)[:8], sel)
    row("rerank top 8 (no pin)", lambda d: rer(d)[:8], sel)
    row("product top 10", lambda d: prod(d)[:10], sel)
    row("product top 12", lambda d: prod(d)[:12], sel)
    row("rerank top 8 + pinned extras", lambda d: list(dict.fromkeys(rer(d)[:8]+prod(d)[:8])), sel)
    row("product top 8, <=2 recitals", lambda d: slots(prod(d),8,2)[:8], sel)
    row("product top 10, <=2 recitals", lambda d: slots(prod(d),10,2)[:10], sel)
    row("product top 12, <=2 recitals", lambda d: slots(prod(d),12,2)[:12], sel)
    row("product top 12, <=3 recitals", lambda d: slots(prod(d),12,3)[:12], sel)
