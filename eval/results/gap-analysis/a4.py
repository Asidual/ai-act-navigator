import json, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
S=(str(__import__("pathlib").Path(__file__).resolve().parent) + "/")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
exec(open(S+"simlib.py",encoding="utf-8").read())
top8=json.load(open(S+"top8_product.json"))
run=json.load(open(root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json",encoding="utf-8"))
mismatch=0; c=collections.Counter(); per=collections.Counter(); ex=collections.defaultdict(list)
recshown=collections.Counter()
for i in run["items"]:
    t=top8[i["id"]]["top8"]; tp=[pid(x) for x in t]
    if any(x not in tp for x in i["cited"]): mismatch+=1
    nrec=sum(isrec(x) for x in t)
    if i["type"]=="unanswerable":
        continue
    if i["abstained"]:
        shown=[e for e in i["expected"] if any(covers(pid(x),e,x not in partial) for x in t)]
        c[("abstained", f"{len(shown)}/{len(i['expected'])} shown")]+=1; continue
    citedrec=sum("/rct_" in x for x in i["cited"]); 
    recshown[("recitals shown",nrec)]+=1
    per["answers"]+=1; per["answers citing only recitals"]+= citedrec==len(i["cited"]); per["answers citing >=1 recital"]+= citedrec>0
    bind_shown=sum(not isrec(x) for x in t)
    for e in i["expected"]:
        shown=any(covers(pid(x),e,x not in partial) for x in t)
        cited=any(covers(x,e) for x in i["cited"])
        k=(i["type"], "shown" if shown else "not shown", "cited" if cited else "not cited")
        c[k]+=1; ex[k].append(i["id"])
print("items where a cited provision is not in my reproduced top 8 (retrieval differs from the run):", mismatch, "of", len(run["items"]))
for k,v in sorted(c.items(),key=str): print(k,v, ex.get(k,[])[:12] if "not cited" in k and "shown" in k else "")
print(dict(per)); print(sorted(recshown.items()))
# only-recital answers ids
for i in run["items"]:
    if i["type"]!="unanswerable" and not i["abstained"] and i["cited"] and all("/rct_" in x for x in i["cited"]):
        t=top8[i["id"]]["top8"]; print("  recital-only answer:", i["id"], i["type"], "recitals shown:", sum(isrec(x) for x in t), "expected shown:", [e for e in i["expected"] if any(covers(pid(x),e,x not in partial) for x in t)])
# length of answers: sentences, and number of cited per answer
import statistics
ans=[i for i in run["items"] if not i["abstained"]]
print("cited per answer median", statistics.median(len(i["cited"]) for i in ans), "answer chars median", statistics.median(len(i["answer"]) for i in ans))
