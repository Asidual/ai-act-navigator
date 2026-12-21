import json, sys, io, collections, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
D=[json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")]
A=[d for d in D if d["type"]!="unanswerable"]
def prod(d): return [c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])]
def slots(lst, k, maxrec):
    out=[]; later=[]; n=0
    for c in lst:
        if len(out)>=k: later.append(c); continue
        if isrec(c):
            if n<maxrec: out.append(c); n+=1
            else: later.append(c)
        else: out.append(c)
    return out+later
def sibpin(lst, top, per=1):
    out=[]; placed=set()
    def put(c):
        if c not in placed: out.append(c); placed.add(c)
    for i,c in enumerate(lst):
        put(c)
        if i<top and not isrec(c):
            for x in [x for x in lst if x not in placed and art(x)==art(c) and x!=c][:per]: put(x)
    return out
def tok(lst): return sum(len(chunks[c]["embed_text"])//4 for c in lst)
def row(name, f, sel=lambda d:True):
    its=[d for d in A if sel(d)]
    r=[rec(f(d),d["expected"],10**6) for d in its]; b=[rec(prod(d)[:8],d["expected"],10**6) for d in its]
    lo,hi=boot(b,r)
    print(f"{name:50s} n={len(its)} recall {sum(r)/len(its):.3f} d={sum(r)/len(its)-sum(b)/len(its):+.3f} ({lo:+.3f},{hi:+.3f}) l/g {sum(x<y for x,y in zip(r,b))}/{sum(x>y for x,y in zip(r,b))} all-shown {sum(x==1 for x in r)}")
for nm,sel in (("ALL",lambda d:True),("originals (74)",lambda d:not d["id"].startswith("tr-")),("multi-hop",lambda d:d["type"]=="multi_hop"),("multi-hop originals (30)",lambda d:d["type"]=="multi_hop" and not d["id"].startswith("tr-")),("same_article",lambda d:d["pair"]=="same_article")):
    print("--",nm)
    row("product top 8", lambda d: prod(d)[:8], sel)
    row("12, <=2 recitals", lambda d: slots(prod(d),12,2)[:12], sel)
    row("12, <=2 recitals, sibling of top 1", lambda d: slots(sibpin(slots(prod(d),50,0) if False else prod(d),1),12,2)[:12], sel)
    row("12, <=2 recitals, 1 sibling of each top 3 binding", lambda d: slots(sibpin(prod(d),3),12,2)[:12], sel)
    row("12, <=2 recitals, 2 siblings of each top 3 binding", lambda d: slots(sibpin(prod(d),3,2),12,2)[:12], sel)
    row("8, <=2 recitals, 1 sibling of each top 3 binding", lambda d: slots(sibpin(prod(d),3),8,2)[:8], sel)
