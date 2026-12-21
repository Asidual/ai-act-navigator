import json, sys, io, collections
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
g8=[d["id"] for d in A if rec(slots(prod(d),8,2),d["expected"],8)>rec(prod(d),d["expected"],8)]
g12=[d["id"] for d in A if rec(slots(prod(d),12,2),d["expected"],12)>rec(prod(d),d["expected"],8)]
print("gained by <=2 recitals in 8:", g8); print("gained by 12 passages <=2 recitals:", g12)
print("items with 8 recitals of 8 shown:", [d["id"] for d in A if sum(isrec(c) for c in prod(d)[:8])==8])
print("items with >=6 recitals of 8:", len([1 for d in A if sum(isrec(c) for c in prod(d)[:8])>=6]), " >=3:", len([1 for d in A if sum(isrec(c) for c in prod(d)[:8])>=3]))
# unanswerables: recitals shown
U=[d for d in D if d["type"]=="unanswerable"]
print("unanswerable: recitals in 8:", [(d["id"],sum(isrec(c) for c in prod(d)[:8])) for d in U])
# multi-hop product top8: found counts
c=collections.Counter()
for d in A:
    if d["type"]=="multi_hop":
        n=len(d["expected"]); f=round(rec(prod(d),d["expected"],8)*n); c[(d["lang"],f"{f}/{n}")]+=1
print("multi-hop shown in product top 8:", sorted(c.items()))
# sibling evidence at top8
s=collections.Counter()
for d in A:
    t=prod(d)[:8]
    for e in d["expected"]:
        if any(covers(pid(c),e,c not in partial) for c in t): continue
        ea="/".join(e.split("/")[:2]); s[(d["type"], "same article shown" if any(art(c)==ea for c in t if not isrec(c)) else "article absent")]+=1
print("expected provisions not among the 8 shown:", sorted(s.items()))
