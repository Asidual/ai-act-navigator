import json, sys, io, collections, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
run=json.load(open(root+"eval/results/answers/dev-gemma4-26b-c50-xpin3-bge-reranker-v2-m3-bf16.json",encoding="utf-8"))
ans=[i for i in run["items"] if not i["abstained"]]
disc=[i for i in ans if re.search(r"not binding|non sono vincolant|non è vincolant|non vincolant|non-binding", i["answer"], re.I)]
print("answers", len(ans), "with a 'recitals are not binding' sentence:", len(disc))
citeddisc=0
for i in disc:
    for s in re.split(r"(?<=[.!?\]])\s+", i["answer"]):
        if re.search(r"not binding|vincolant|non-binding", s, re.I) and re.search(r"\[\d", s): citeddisc+=1; break
print("  of which the disclaimer sentence itself carries a citation:", citeddisc)
nos=[len(re.findall(r"[.!?](?:\s|\[|$)", i["answer"])) for i in ans]
print("sentences per answer:", collections.Counter(min(n,8) for n in nos))
unc=0; tot=0
for i in ans:
    for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú])", re.sub(r"\s*(\[\d+(?:,\s*\d+)*\])+", lambda m: m.group(0), i["answer"])):
        s=s.strip()
        if len(s)<25: continue
        tot+=1; unc+= not re.search(r"\[\d", s)
print("sentences without any citation (rough split):", unc, "of", tot)
says_missing=[i["id"] for i in ans if re.search(r"do(es)? not (specify|state|say|mention|provide)|non specifica|non precisa|non indica|non stabilisc|non menzion", i["answer"], re.I)]
print("answers that say the passages do not specify something:", len(says_missing), says_missing)
print("unanswerable among them:", [x for x in says_missing if x in {i['id'] for i in run['items'] if i['type']=='unanswerable'}])
lists=[i["id"] for i in ans if re.search(r"\n\s*[-*•\d]", i["answer"])]
print("answers with a list layout:", len(lists))
