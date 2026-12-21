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
    """first k: binding in order, recitals allowed up to maxrec; the rest after."""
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
            sib=[x for x in lst if x not in placed and art(x)==art(c) and x!=c][:per]
            for x in sib: put(x)
    return out
V={
 "baseline rerank": rer,
 "product (pin3 en)": prod,
 "top8 with <=2 recitals (rerank)": lambda d: slots(rer(d),8,2),
 "top8 with <=2 recitals (product)": lambda d: slots(prod(d),8,2),
 "top8 with <=1 recital (product)": lambda d: slots(prod(d),8,1),
 "top5<=1 recital then top8<=2": lambda d: slots(slots(rer(d),8,2),5,1),
 "sibling pin top1 (rerank)": lambda d: sibpin(rer(d),1),
 "sibling pin top2 (rerank)": lambda d: sibpin(rer(d),2),
 "sibling pin top3 (rerank)": lambda d: sibpin(rer(d),3),
 "binding first + sibling pin top2": lambda d: sibpin(binding_first(rer(d)),2),
 "binding first + sibling pin top3": lambda d: sibpin(binding_first(rer(d)),3),
 "top8<=2 rec + sibling pin top2": lambda d: sibpin(slots(rer(d),8,2),2),
}
base={k:{d["id"]:rec(rer(d),d["expected"],k) for d in A} for k in (5,8)}
def report(sel,name):
    its=[d for d in A if sel(d)]
    print(f"\n=== {name} (n={len(its)})")
    print(f"{'variant':40s} R@5    R@8    dR@5 (95% CI) l/g            dR@8 (95% CI) l/g")
    for vn,v in V.items():
        o=f"{vn:40s}"
        r={k:[rec(v(d),d["expected"],k) for d in its] for k in (5,8)}
        o+=f" {sum(r[5])/len(its):.3f}  {sum(r[8])/len(its):.3f} "
        for k in (5,8):
            b=[base[k][d["id"]] for d in its]; lo,hi=boot(b,r[k])
            o+=f" {sum(r[k])/len(its)-sum(b)/len(its):+.3f} ({lo:+.3f},{hi:+.3f}) {sum(x<y for x,y in zip(r[k],b))}/{sum(x>y for x,y in zip(r[k],b))}   "
        print(o)
report(lambda d:True,"all answerable dev")
report(lambda d:d["type"]=="factual","factual")
report(lambda d:d["type"]=="multi_hop","multi-hop")
report(lambda d:d["pair"]=="same_article","same_article")
report(lambda d:d["lang"]=="en","en"); report(lambda d:d["lang"]=="it","it")
# originals only (74 independent questions: non-translated)
report(lambda d:not d["id"].startswith("tr-"),"originals only (74 independent questions)")
# acceptable recitals: how often an acceptable recital in top8 would be displaced
disp=0
for d in A:
    t=rer(d)[:8]; n=slots(rer(d),8,2)[:8]
    disp+=sum(1 for c in t if isrec(c) and c not in n and any(covers(pid(c),a) for a in d["acceptable"]))
print("acceptable recitals displaced from top8 by cap 2:", disp)
