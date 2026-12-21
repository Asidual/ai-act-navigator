import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
g=[json.loads(l) for l in open(root+"eval/golden/qa.jsonl", encoding="utf-8") if l.strip()]
dev=[i for i in g if i["split"]=="dev" and i["status"]=="approved"]
for i in dev:
    if i["type"]=="unanswerable": print(i["id"], i["lang"], "|", i["question"])
# expected provisions distribution: how concentrated
arts=collections.Counter("/".join(e.split("/")[:2]) for i in dev if not i["id"].startswith("tr-") for e in i["expected_provisions"])
print(len(arts), "distinct articles/annexes in dev expected;", arts.most_common(12))
# all approved counts by split/type (counts only, no test items read)
print(collections.Counter((i["split"], i["type"], i["lang"]) for i in g if i["status"]=="approved"))
# expected provisions that are recitals in dev
print("dev expected recitals:", sum("/rct_" in e for i in dev for e in i["expected_provisions"]), "acceptable recitals:", sum("/rct_" in e for i in dev for e in i["acceptable_provisions"]))
print("dev items w/ acceptable:", sum(bool(i["acceptable_provisions"]) for i in dev))
