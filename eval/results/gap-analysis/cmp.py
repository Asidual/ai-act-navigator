import json, sys, io, collections, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
def cov(c,e): return c==e or c.startswith(e+"/") or e.startswith(c+"/")
def boot(xs, ys, n=2000, seed=7):
    r=random.Random(seed); m=len(xs); ds=[]
    for _ in range(n):
        idx=[r.randrange(m) for _ in range(m)]; ds.append(sum(ys[i]-xs[i] for i in idx)/m)
    ds.sort(); return ds[int(.025*n)], ds[int(.975*n)]
runs={"bf16 (committed)":root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json",
      "fp32 run1 (committed)":root+"eval/results/answers/dev-gemma4-26b-c50-xpin3.json",
      "fp32 run2 (committed)":root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-run2.json",
      "recital cap 2 (scratch)":sys.argv[1]}
if len(sys.argv)>2: runs["8 passages cap 2 (scratch)"]=S+"dev-answers-recital-cap2.json"
per={}
for name,f in runs.items():
    run=json.load(open(f,encoding="utf-8")); its=run["items"]
    un=[i for i in its if i["type"]=="unanswerable"]; an=[i for i in its if i["type"]!="unanswerable"]
    full={}  # citation recall over all answerable, abstained = 0
    for i in an:
        full[i["id"]]=0.0 if i["abstained"] else sum(any(cov(c,e) for c in i["cited"]) for e in i["expected"])/len(i["expected"])
    per[name]=full
    answered=[i for i in an if not i["abstained"]]
    m=run["metrics"]
    cn=sum(1 for i in answered if full[i["id"]]==0); ro=sum(1 for i in answered if i["cited"] and all("/rct_" in c for c in i["cited"]))
    ncit=sum(len(i["cited"]) for i in answered); nrec=sum("/rct_" in c for i in answered for c in i["cited"])
    print(f"{name:26s} n={len(its)} refused {sum(i['abstained'] for i in un)}/{len(un)} answered {len(answered)}/{len(an)} cit.recall(answered) {m['citation_recall']:.3f} cit.precision {m['citation_precision']:.3f} | recall over all answerable {sum(full.values())/len(full):.3f} | cite-none {cn} recital-only {ro} | citations {ncit} of which recitals {nrec} | mh recall-all {sum(v for k,v in full.items() if k.startswith('mh-'))/sum(1 for k in full if k.startswith('mh-')):.3f} | p50 {m['latency_p50_ms']/1000:.1f}s golden {run['meta']['golden_sha256'][:8]}")
    print("     unanswerable answered:", [i["id"] for i in un if not i["abstained"]], " answerable abstained:", [(i["id"],i["reason"]) for i in an if i["abstained"]])
new=per["recital cap 2 (scratch)"]
for b in list(runs)[:3]:
    ids=sorted(per[b]); x=[per[b][i] for i in ids]; y=[new[i] for i in ids]; lo,hi=boot(x,y)
    print(f"cap2 vs {b}: change in recall over all answerable {sum(y)/len(y)-sum(x)/len(x):+.3f} ({lo:+.3f},{hi:+.3f}) lost {sum(b_<a for a,b_ in zip(x,y))} gained {sum(b_>a for a,b_ in zip(x,y))}", [i for i in ids if new[i]>per[b][i]], "LOST", [i for i in ids if new[i]<per[b][i]])
a=list(runs)[0]; c=list(runs)[1]; d=list(runs)[2]
for p,q in ((a,c),(a,d),(c,d)):
    ids=sorted(per[p]); print(f"noise {p} vs {q}: items differing {sum(per[p][i]!=per[q][i] for i in ids)} mean diff {sum(per[q][i]-per[p][i] for i in ids)/len(ids):+.3f}")
