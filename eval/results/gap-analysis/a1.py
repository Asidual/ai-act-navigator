import json, collections, glob, os
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
gold = {}
for l in open(root+"eval/golden/qa.jsonl", encoding="utf-8"):
    if l.strip():
        i=json.loads(l); gold[i["id"]]=i
SHA="c50e435ff6b37820efdc01d1eb18c46a350f28eaf9fbe4f11eda1728a18e1686"
def cov(c,e): return c==e or c.startswith(e+"/") or e.startswith(c+"/")
for f in sorted(glob.glob(root+"eval/results/answers/dev-*.json")):
    run=json.load(open(f,encoding="utf-8")); m=run["meta"]
    print("=====", os.path.basename(f), "golden ok" if m["golden_sha256"]==SHA else "GOLDEN MISMATCH", "rescored_from", (m.get("rescored_from_golden") or "")[:8], "grade", m.get("grade"), "expand", m.get("search_expand"), m.get("reranker"))
    its=run["items"]
    assert all(gold[i["id"]]["split"]=="dev" for i in its)
    c=collections.Counter()
    for i in its:
        un = i["type"]=="unanswerable"
        cited=i.get("cited") or []
        if un:
            c["unans_refused" if i["abstained"] else "unans_answered"]+=1
            if not i["abstained"]: print("   UNANS ANSWERED", i["id"], i["lang"], "top_rel %.2f"%(i["top_relevance"] or 0), "cov", i.get("coverage"), "|", i["question"][:110])
        else:
            if i["abstained"]:
                c["ans_abstained"]+=1; print("   ABSTAINED", i["id"], i["lang"], i["type"], gold[i["id"]]["pair"], i["reason"], "top_rel %.2f"%(i["top_relevance"] or 0),"cov", i.get("coverage"), "|", i["question"][:100])
            else:
                exp=i["expected"]; acc=i.get("acceptable") or []
                hit=[e for e in exp if any(cov(x,e) for x in cited)]
                k="cite_all" if len(hit)==len(exp) else "cite_some" if hit else "cite_none"
                c[(i["type"],k)]+=1
                if k=="cite_none": print("   CITE-NONE", i["id"], i["lang"], i["type"], gold[i["id"]]["pair"], "exp", exp, "cited", cited)
                beside=[x for x in cited if not any(cov(x,e) for e in exp+acc)]
                c["cited_total"]+=len(cited); c["cited_beside"]+=len(beside); c["cited_recital"]+=sum("/rct_" in x for x in cited)
        c["retried"]+=bool(i.get("retried"))
    for k,v in sorted(c.items(), key=str): print("  ",k,v)
    print("   metrics", {k:run["metrics"][k] for k in ("n","abstain_on_unanswerable","answer_on_answerable","citation_precision","citation_recall")})
