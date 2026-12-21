import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
D=[json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")]
A=[d for d in D if d["type"]!="unanswerable"]
def rer(d): return [c for c,_ in d["rerank"]]
# 1. generosity of covers: expected paragraph/article credited by a descendant chunk (one point of a list)
gen=collections.Counter(); ex=[]
for d in A:
    top=rer(d)[:5]
    for e in d["expected"]:
        hit=[c for c in top if covers(pid(c),e,c not in partial)]
        if not hit: continue
        exact=[c for c in hit if pid(c)==e and c not in partial]
        above=[c for c in hit if e.startswith(pid(c)+"/")]
        if exact or above: gen["credited by whole chunk (exact or containing)"]+=1
        else:
            kinds=("part ~n of the provision" if any(pid(c)==e and "~" in c for c in hit) else "intro chunk of the provision" if any(pid(c)==e for c in hit) else "a descendant chunk only (one point of a split list)")
            gen["credited by "+kinds]+=1; ex.append((d["id"],e,[c for c in hit]))
print(gen); 
for x in ex[:20]: print("  ",x)
# strict recall: require, for split provisions, ... count items affected
# 2. how many expected provisions are split into descendants / parts (so 'whole' text needs several chunks)
lang_chunks=collections.defaultdict(list)
for c in chunks.values(): lang_chunks[c["lang"]].append(c)
n=collections.Counter()
for d in A:
    for e in d["expected"]:
        own=[c for c in lang_chunks[d["lang"]] if c["provision_id"]==e]
        below=[c for c in lang_chunks[d["lang"]] if c["provision_id"].startswith(e+"/")]
        k=("own whole" if len(own)==1 and not below else "own split ~n" if len(own)>1 and not below else "intro+descendants" if own and below else "descendants only" if below else "inside ancestor chunk")
        n[k]+=1
print("expected provisions by chunk shape:", dict(n))
# 3. MRR and multi-hop: rr counts first of any expected
# 4. pin3 effect on en items by expected rank moves
mv=collections.Counter(); exs=collections.defaultdict(list)
for d in A:
    if d["lang"]!="en": continue
    r=rer(d); p=[c for c,_ in d["pin3"]]
    for e in d["expected"]:
        def rk(l): return next((i for i,c in enumerate(l,1) if covers(pid(c),e,c not in partial)),None)
        a,b=rk(r),rk(p)
        ina5=a is not None and a<=5; inb5=b is not None and b<=5
        ina8=a is not None and a<=8; inb8=b is not None and b<=8
        if ina5!=inb5: mv[("top5 gained" if inb5 else "top5 lost", d["type"], d["pair"])]+=1; exs["g5" if inb5 else "l5"].append((d["id"],e,a,b))
        if ina8!=inb8: mv[("top8 gained" if inb8 else "top8 lost", d["type"], d["pair"])]+=1
        if a is None and b is not None: mv["brought in from outside the 50 candidates"]+=1
print("pin3 on English dev:"); 
for k,v in sorted(mv.items(),key=str): print("  ",k,v)
print(exs)
# what pin adds: kinds of pinned chunks in top8
add=collections.Counter()
for d in A:
    if d["lang"]!="en": continue
    r=set(rer(d)[:8]); p=[c for c,_ in d["pin3"]][:8]
    new=[c for c in p if c not in r]
    add["items with a pinned chunk in top8"]+= bool(new); add["pinned chunks"]+=len(new)
    add["pinned that are expected/acceptable"]+=sum(any(covers(pid(c),e,c not in partial) for e in d["expected"]+d["acceptable"]) for c in new)
    add["pinned annex"]+=sum("/anx_" in c for c in new); add["pinned intro/part"]+=sum(c in partial for c in new)
print(dict(add), "of", sum(d["lang"]=="en" for d in A), "English items")
