import json, collections, hashlib
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
raw = open(root+"eval/golden/qa.jsonl","rb").read()
print("sha", hashlib.sha256(raw).hexdigest())
items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
print(len(items), sorted(items[0].keys()))
keys = collections.Counter(k for i in items for k in i)
print(keys)
dev = [i for i in items if i.get("split")=="dev" and i.get("status")=="approved"]
print("dev approved", len(dev))
c = collections.Counter((i["lang"], i["type"], i.get("origin"), i.get("pair") or i.get("pair_kind")) for i in dev)
for k,v in sorted(c.items(), key=str): print(k, v)
ex = [i for i in dev if i["id"].startswith("mh-")][0]
print(json.dumps(ex, ensure_ascii=False)[:1500])
ne = collections.Counter(len(i["expected_provisions"]) for i in dev)
print("n expected", ne)
