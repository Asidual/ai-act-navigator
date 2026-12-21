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
def boot(xs, ys, n=2000, seed=7):
    r=random.Random(seed); m=len(xs); ds=[]
    for _ in range(n):
        idx=[r.randrange(m) for _ in range(m)]
        ds.append(sum(ys[i]-xs[i] for i in idx)/m)
    ds.sort(); return ds[int(.025*n)], ds[int(.975*n)]
