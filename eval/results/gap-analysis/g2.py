import json, collections, sys
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
items = {}
for l in open(root+"eval/golden/qa.jsonl", encoding="utf-8"):
    if l.strip():
        i = json.loads(l); items[i["id"]] = i
chunks = [json.loads(l) for l in open(root+"corpus/processed/chunks.jsonl", encoding="utf-8") if l.strip()]
bylang = collections.defaultdict(list)
for c in chunks: bylang[c["lang"]].append(c)
def partial_ids(chs):
    anc=set(); 
    for c in chs:
        p=c["provision_id"].split("/")
        anc.update((c["lang"],"/".join(p[:i])) for i in range(1,len(p)))
    split={(c["lang"],c["provision_id"]) for c in chs if "~" in c["id"]}
    return {c["id"] for c in chs if (c["lang"],c["provision_id"]) in split or (c["lang"],c["provision_id"]) in anc}
partial = partial_ids(chunks)
def covers(a,b,whole=True):
    if a==b or a.startswith(b+"/"): return True
    return whole and b.startswith(a+"/")
def kind(e):
    p=e.split("/")
    if p[1].startswith("rct"): return "recital"
    if p[1].startswith("anx"): return "annex"
    if p[1]=="art_3": return "art3_def"
    if len(p)==2: return "article"
    if len(p)==3: return "paragraph"
    return "point"
run = json.load(open(root+"eval/results/dev-e5-base-hybrid_rerank-c50-stages.json", encoding="utf-8"))
rows=[]
for it in run["items"]:
    g = items[it["id"]]
    assert g["split"]=="dev"
    for e in it["expected"]:
        cov=[c for c in bylang[it["lang"]] if covers(c["provision_id"], e, c["id"] not in partial)]
        exact=[c for c in cov if c["provision_id"]==e]
        below=[c for c in cov if c["provision_id"].startswith(e+"/")]
        above=[c for c in cov if e.startswith(c["provision_id"]+"/")]
        st=it["stages"]
        rows.append(dict(id=it["id"], lang=it["lang"], type=it["type"], pair=it.get("pair"), origin=g["origin"], e=e, kind=kind(e),
            ncov=len(cov), nexact=len(exact), nbelow=len(below), nabove=len(above), nparts=sum("~" in c["id"] for c in exact)+ (1 if any("~" in c["id"] for c in exact) else 0),
            d=st["dense"][e], l=st["lexical"][e], f=st["fused"][e], r=st["rerank"][e], nexp=len(it["expected"])))
json.dump(rows, open((str(__import__("pathlib").Path(__file__).resolve().parent) + "/rows.json"),"w"))
def outcome(r):
    if r["r"] is not None and r["r"]<=5: return "top5"
    if r["f"] is None:
        if r["d"] is None and r["l"] is None: return "no_cand_neither"
        return "lost_in_fusion"
    if r["r"]<=8: return "rerank_6_8"
    return "rerank_9plus"
print("expected provisions:", len(rows), "items", len(run["items"]))
def tab(key, sel=lambda r: True):
    t=collections.defaultdict(collections.Counter)
    for r in rows:
        if sel(r): t[key(r)][outcome(r)]+=1
    cols=["top5","rerank_6_8","rerank_9plus","lost_in_fusion","no_cand_neither"]
    print(f"{'':32s}"+"".join(f"{c:>16s}" for c in cols)+"   n")
    for k in sorted(t, key=str):
        n=sum(t[k].values())
        print(f"{str(k):32s}"+"".join(f"{t[k][c]:>16d}" for c in cols)+f"   {n}  top5={t[k]['top5']/n:.2f}")
print("--- all"); tab(lambda r:"all")
print("--- by lang"); tab(lambda r:r["lang"])
print("--- by type"); tab(lambda r:(r["type"]))
print("--- by type,pair"); tab(lambda r:(r["type"],r["pair"]))
print("--- by kind"); tab(lambda r:r["kind"])
print("--- by origin"); tab(lambda r:(r["lang"],r["origin"]))
print("--- by coverage shape"); tab(lambda r:("exact" if r["nexact"] else "", "below" if r["nbelow"] else "", "above" if r["nabove"] else ""))
print("--- ncov buckets"); tab(lambda r: "ncov=0" if r["ncov"]==0 else "ncov=1" if r["ncov"]==1 else "ncov=2-3" if r["ncov"]<=3 else "ncov=4+")
print("zero-cov:", [(r["id"],r["e"]) for r in rows if r["ncov"]==0])
# dense vs lexical presence
c=collections.Counter((r["d"] is not None, r["l"] is not None, r["f"] is not None) for r in rows)
print("dense,lex,fused presence:", c)
# in fusion lost: had dense or lexical rank but not fused
for r in rows:
    if outcome(r)=="lost_in_fusion": print("FUSION-LOST", r["id"], r["e"], "d",r["d"],"l",r["l"])
for r in rows:
    if outcome(r)=="no_cand_neither": print("NOCAND", r["id"], r["lang"], r["type"], r["pair"], r["e"], r["kind"], "ncov",r["ncov"])
