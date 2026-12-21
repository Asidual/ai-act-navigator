import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
D=[json.loads(l) for l in open(S+"dump.jsonl",encoding="utf-8")]
lang_chunks=collections.defaultdict(list)
for c in chunks.values(): lang_chunks[c["lang"]].append(c)
q=set(); n=0
for d in D:
    for e in d["expected"]:
        own=[c for c in lang_chunks[d["lang"]] if c["provision_id"]==e]
        below=[c for c in lang_chunks[d["lang"]] if c["provision_id"].startswith(e+"/")]
        if below or len(own)>1:
            n+=1; q.add(d["id"].replace("tr-",""))
print(n, len(q), sorted(q))
