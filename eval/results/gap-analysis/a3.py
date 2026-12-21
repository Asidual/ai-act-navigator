import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
d=json.load(open(root+"eval/review/dev-gemma4-26b-c50.claude.json",encoding="utf-8"))
gold = {}
for l in open(root+"eval/golden/qa.jsonl", encoding="utf-8"):
    if l.strip():
        i=json.loads(l); gold[i["id"]]=i
c=collections.Counter()
for k,v in d.items():
    f=v["final"]; assert gold[k]["split"]=="dev"
    c[(f["answer"],f["supported"])]+=1
    if f["answer"]!="correct" or f["supported"]!="yes":
        print("##",k,gold[k]["lang"],gold[k]["type"],gold[k]["status"],f["answer"],"supported=",f["supported"],"golden=",f["golden"]); print("   ",f["note"][:700])
print(c)
