import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
gold = {}
for l in open(root+"eval/golden/qa.jsonl", encoding="utf-8"):
    if l.strip():
        i=json.loads(l); gold[i["id"]]=i
run=json.load(open(root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json",encoding="utf-8"))
want=sys.argv[1:]
for i in run["items"]:
    if i["id"] in want:
        g=gold[i["id"]]; assert g["split"]=="dev"
        print("#####", i["id"], i["type"], g["pair"], "abstained", i["abstained"], i["reason"])
        print("Q:", i["question"]); print("EXP:", i["expected"], "ACC:", i.get("acceptable")); print("REF:", g["reference_answer"][:600]); print("CITED:", i["cited"]); print("A:", i["answer"][:1500]); print()
