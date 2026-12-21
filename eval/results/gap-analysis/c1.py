import json, sys, io, collections, statistics
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
root = (str(__import__("pathlib").Path(__file__).resolve().parents[3]) + "/")
ch=[json.loads(l) for l in open(root+"corpus/processed/chunks.jsonl", encoding="utf-8") if l.strip()]
en=[c for c in ch if c["lang"]=="en"]
print("chunks", len(ch), "en", len(en))
def top(c): return c["provision_id"].split("/")[0]+"/"+c["provision_id"].split("/")[1].split("_")[0]
print(collections.Counter(top(c) for c in en))
print("split parts (~n):", sum("~" in c["id"] for c in en), "provisions split:", len({c["provision_id"] for c in en if "~" in c["id"]}))
print(" split by kind:", collections.Counter(top(c) for c in en if "~" in c["id"]))
anc=set()
for c in en:
    p=c["provision_id"].split("/")
    anc.update("/".join(p[:i]) for i in range(1,len(p)))
intro=[c for c in en if c["provision_id"] in anc]
print("intro chunks:", len(intro), collections.Counter(top(c) for c in intro))
print(" intro text len median chars:", statistics.median(len(c["text"]) for c in intro))
for c in intro[:6]: print("   ", c["id"], "|", c["text"][:120].replace("\n"," / "))
# lengths
L=[len(c["embed_text"])//4 for c in en]
print("embed tokens: median", statistics.median(L), "max", max(L), ">512tok/4chars est:", sum(l>512 for l in L), " <25:", sum(l<25 for l in L))
short=[c for c in en if len(c["text"])<60]
print("very short text (<60 chars):", len(short)); 
for c in short[:12]: print("   ", c["id"], "|", c["heading"][-60:], "|", c["text"])
# heading truncation
print("headings >200 chars:", sum(len(c["heading"])>200 for c in en))
# Annex I sec A
for c in en:
    if c["provision_id"].startswith("aia/anx_I/sec_A") or c["provision_id"]=="aia/anx_I": print("ANX I:", c["id"], len(c["text"]), "|", c["text"][:90].replace("\n"," / "))
for c in en:
    if c["provision_id"].startswith("aia/art_3/pt_49"): print("ART3.49:", c["id"], "|", c["embed_text"][:300].replace("\n"," / "))
# art 3 chunks
a3=[c for c in en if c["provision_id"].startswith("aia/art_3/")]
print("art 3 chunks", len(a3), "sample:", a3[5]["embed_text"][:250].replace("\n"," / "))
# cross refs
print("chunks with cross_refs:", sum(bool(c["cross_refs"]) for c in en), "mean refs", sum(len(c["cross_refs"]) for c in en)/len(en))
# dup texts
t=collections.Counter(c["text"] for c in en)
print("duplicate texts:", sum(v>1 for v in t.values()))
# deleted/empty provisions
print("deleted-like:", [ (c["id"],c["text"][:60]) for c in en if len(c["text"])<25][:15])
