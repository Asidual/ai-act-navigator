import json, sys, io, collections, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
chunks = {}
for l in open(root+"corpus/processed/chunks.jsonl", encoding="utf-8"):
    if l.strip():
        c=json.loads(l); chunks[c["id"]]=c
anc=set()
for c in chunks.values():
    p=c["provision_id"].split("/"); anc.update((c["lang"],"/".join(p[:i])) for i in range(1,len(p)))
split={(c["lang"],c["provision_id"]) for c in chunks.values() if "~" in c["id"]}
partial={c["id"] for c in chunks.values() if (c["lang"],c["provision_id"]) in split or (c["lang"],c["provision_id"]) in anc}
def pid(c): return c.split("#")[0]
def covers(a,b,whole=True):
    if a==b or a.startswith(b+"/"): return True
    return whole and b.startswith(a+"/")
def rec(lst, exp, k):
    top=lst[:k]
    return sum(any(covers(pid(c),e,c not in partial) for c in top) for e in exp)/len(exp)
def rr(lst, exp):
    for i,c in enumerate(lst,1):
        if any(covers(pid(c),e,c not in partial) for e in exp): return 1/i
    return 0.0
def isrec(c): return "/rct_" in c
def art(c): return "/".join(pid(c).split("/")[:2])
D=[json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")]
A=[d for d in D if d["type"]!="unanswerable"]
print("items", len(D), "answerable", len(A))
# check against committed
run=json.load(open(root+"eval/results/dev-e5-base-hybrid_rerank-c50-stages.json",encoding="utf-8"))
ci={i["id"]:i for i in run["items"]}
diff=[d["id"] for d in A if abs(rec([c for c,_ in d["rerank"]],d["expected"],5)-ci[d["id"]]["recall"]["recall@5"])>1e-9]
print("items whose recall@5 differs from the committed stage run:", diff)
def dedupe(lst):
    seen=set(); out=[]
    for c in lst:
        if pid(c) in seen: continue
        seen.add(pid(c)); out.append(c)
    return out
def cap_recitals(lst, cap, k):
    out=[]; later=[]; n=0
    for c in lst:
        if isrec(c):
            if n<cap and len(out)<k: out.append(c); n+=1
            else: later.append(c)
        else: out.append(c)
    # recitals over the cap go after the first k binding-or-capped
    return out[:k]+later+out[k:]
def binding_first(lst): return [c for c in lst if not isrec(c)]+[c for c in lst if isrec(c)]
def art_cap(lst, cap):
    cnt=collections.Counter(); out=[]; later=[]
    for c in lst:
        if cnt[art(c)]<cap: out.append(c); cnt[art(c)]+=1
        else: later.append(c)
    return out+later
V={
 "baseline": lambda d: [c for c,_ in d["rerank"]],
 "dedupe provision": lambda d: dedupe([c for c,_ in d["rerank"]]),
 "recital cap 2 (in 5)": lambda d: cap_recitals([c for c,_ in d["rerank"]],2,5),
 "recital cap 1 (in 5)": lambda d: cap_recitals([c for c,_ in d["rerank"]],1,5),
 "recital cap 1 + dedupe": lambda d: cap_recitals(dedupe([c for c,_ in d["rerank"]]),1,5),
 "binding first (no recital unless <5 binding)": lambda d: binding_first([c for c,_ in d["rerank"]]),
 "pin3 (all langs)": lambda d: [c for c,_ in d["pin3"]],
 "pin3 en only (product)": lambda d: [c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])],
 "pin3 en + recital cap 1": lambda d: cap_recitals([c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])],1,5),
 "fused (no rerank)": lambda d: d["fused"],
 "dense": lambda d: d["dense"],
 "lexical": lambda d: d["lexical"],
}
def boot(xs, ys, n=2000, seed=7):
    r=random.Random(seed); m=len(xs); ds=[]
    for _ in range(n):
        idx=[r.randrange(m) for _ in range(m)]
        ds.append(sum(ys[i]-xs[i] for i in idx)/m)
    ds.sort(); return ds[int(.025*n)], ds[int(.975*n)]
base5={d["id"]:rec(V["baseline"](d),d["expected"],5) for d in A}
def report(sel, name):
    its=[d for d in A if sel(d)]
    print(f"\n=== {name} (n={len(its)})")
    print(f"{'variant':46s} R@5    R@8    MRR    dR@5 (95% CI)        lost/gained")
    for vn,v in V.items():
        r5=[rec(v(d),d["expected"],5) for d in its]; r8=[rec(v(d),d["expected"],8) for d in its]; m=[rr(v(d),d["expected"]) for d in its]
        b=[base5[d["id"]] for d in its]; lo,hi=boot(b,r5)
        print(f"{vn:46s} {sum(r5)/len(its):.3f}  {sum(r8)/len(its):.3f}  {sum(m)/len(its):.3f}  {sum(r5)/len(its)-sum(b)/len(its):+.3f} ({lo:+.3f},{hi:+.3f})   {sum(x<y for x,y in zip(r5,b))}/{sum(x>y for x,y in zip(r5,b))}")
report(lambda d:True,"all answerable dev")
report(lambda d:d["type"]=="factual","factual")
report(lambda d:d["type"]=="multi_hop","multi-hop")
report(lambda d:d["lang"]=="en","English")
report(lambda d:d["lang"]=="it","Italian")
report(lambda d:d["pair"]=="same_article","same_article")
report(lambda d:d["pair"]=="xref","xref")
# composition of top5 / top8
slots=collections.Counter(); dup=0; items_rec3=0
for d in A:
    top=[c for c,_ in d["rerank"]][:5]
    slots["recital"]+=sum(isrec(c) for c in top); slots["all"]+=len(top)
    slots["omnibus recital"]+=sum(c.startswith("aiomni") for c in top)
    slots["intro/part"]+=sum(c in partial for c in top)
    dup+= len(top)-len({pid(c) for c in top})
    items_rec3+= sum(isrec(c) for c in top)>=3
print("\ntop-5 slots:", dict(slots), "duplicate-provision slots:", dup, "items with >=3 recitals in top5:", items_rec3, "of", len(A))
slots=collections.Counter()
for d in A:
    top=[c for c,_ in d["rerank"]][:8]
    slots["recital"]+=sum(isrec(c) for c in top); slots["all"]+=len(top)
print("top-8 slots:", dict(slots))
c50=collections.Counter()
for d in A:
    c50["recital"]+=sum(isrec(c) for c in d["fused"]); c50["all"]+=len(d["fused"])
print("fused-50 slots:", dict(c50), "corpus share of recital chunks: en 328/1276")
# how deep are never-candidates
deep=collections.Counter(); lostsame=collections.Counter()
for d in A:
    fused=d["fused"]; rer=[c for c,_ in d["rerank"]]
    for e in d["expected"]:
        def rank(lst):
            return next((i for i,c in enumerate(lst,1) if covers(pid(c),e,c not in partial)),None)
        if rank(rer[:5]): continue
        infused=rank(fused)
        ea="/".join(e.split("/")[:2])
        same_top5=any(art(c)==ea for c in rer[:5]); same_top3=any(art(c)==ea for c in rer[:3])
        lostsame[("in50" if infused else "not50", d["type"], "sibling in top5" if same_top5 else "no sibling in top5")]+=1
        if not infused:
            dr=rank(d["dense"]); lr=rank(d["lexical"])
            b=lambda r: "none<=300" if r is None else "<=50" if r<=50 else "51-100" if r<=100 else "101-300"
            deep[("dense "+b(dr),"lex "+b(lr))]+=1
print("\nnever-candidate depth (dense, lexical):"); 
for k,v in sorted(deep.items()): print("  ",k,v)
print("lost expected provisions vs same-article hit in top5:")
for k,v in sorted(lostsame.items()): print("  ",k,v)
# unanswerable relevance
U=[d for d in D if d["type"]=="unanswerable"]
import statistics
print("\ntop reranker score: unanswerable", sorted(round(d["rerank"][0][1],2) for d in U))
ta=sorted(d["rerank"][0][1] for d in A)
print("answerable: min %.2f p10 %.2f median %.2f"%(ta[0], ta[len(ta)//10], statistics.median(ta)), " answerable below 0.5:", sum(x<0.5 for x in ta))
json.dump({d["id"]:{"top8":[c for c,_ in (d["pin3"] if d["lang"]=="en" else d["rerank"])][:8]} for d in D}, open(S+"top8_product.json","w"))
