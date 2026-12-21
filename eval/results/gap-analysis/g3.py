import json, collections
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
rows=json.load(open(S+"rows.json"))
run = json.load(open(root+"eval/results/dev-e5-base-hybrid_rerank-c50-stages.json", encoding="utf-8"))
byid={i["id"]:i for i in run["items"]}
chunks = {json.loads(l)["id"]:json.loads(l) for l in open(root+"corpus/processed/chunks.jsonl", encoding="utf-8") if l.strip()}
def art(p): return "/".join(p.split("/")[:2])
# rerank-lost
lost=[r for r in rows if r["f"] is not None and r["r"]>5]
print("rerank-lost", len(lost))
print("rank buckets", collections.Counter("6-8" if r["r"]<=8 else "9-15" if r["r"]<=15 else "16-30" if r["r"]<=30 else "31-50" for r in lost))
print("fused rank of rerank-lost <=5:", sum(r["f"]<=5 for r in lost), " <=8:", sum(r["f"]<=8 for r in lost), "(reranker demoted from fused top5)")
# reverse: promoted
top=[r for r in rows if r["r"] is not None and r["r"]<=5]
print("top5 after rerank whose fused rank >5:", sum(r["f"]>5 for r in top), "of", len(top))
pat=collections.Counter()
ex=collections.defaultdict(list)
for r in lost:
    it=byid[r["id"]]
    hits=it["hits"][:5]
    hp=[h if isinstance(h,str) else h.get("provision_id") for h in hits]
    same_art=sum(art(h)==art(r["e"]) for h in hp)
    rec=sum("/rct_" in h for h in hp)
    other_exp=[e for e in it["expected"] if e!=r["e"]]
    other_found=any(any(h==e or h.startswith(e+"/") or e.startswith(h+"/") for h in hp) for e in other_exp)
    key=("sameart>=2" if same_art>=2 else "sameart=1" if same_art==1 else "sameart=0")
    pat[(r["type"], key)]+=1
    ex[(r["type"],key)].append((r["id"],r["e"],r["r"],hp))
    r["same_art"]=same_art; r["rec"]=rec; r["other_found"]=other_found
for k,v in sorted(pat.items()): print(k,v)
print("recitals in top5 of rerank-lost items:", collections.Counter(r["rec"] for r in lost))
print("hits type:", type(run["items"][0]["hits"][0]), run["items"][0]["hits"][:3], run["items"][0]["partial"])
for k in ex:
    print("==",k)
    for e in ex[k][:60]: print("  ",e[0],e[1],"r=",e[2]," top5:",[h.replace("aia/","") for h in e[3]])
# per-item multi-hop
mh=collections.Counter()
for it in run["items"]:
    if it["type"]!="multi_hop": continue
    n=len(it["expected"]); f=round(it["recall"]["recall@5"]*n)
    mh[(it["lang"],it.get("pair"),f"{f}/{n}")]+=1
for k,v in sorted(mh.items(),key=str): print(k,v)
fa=collections.Counter()
for it in run["items"]:
    if it["type"]=="factual":
        n=len(it["expected"]); f=round(it["recall"]["recall@5"]*n); f8=round(it["recall"]["recall@8"]*n)
        fa[(f"{f}/{n}")]+=1
print("factual", fa)
