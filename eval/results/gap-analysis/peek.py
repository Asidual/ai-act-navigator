import json, sys
def shape(o, d=0, maxd=3):
    if isinstance(o, dict):
        for k, v in list(o.items())[:25]:
            t = type(v).__name__
            s = "" if isinstance(v,(dict,list)) else repr(v)[:100]
            print("  "*d + f"{k}: {t} {s}" + (f" len={len(v)}" if isinstance(v,(dict,list)) else ""))
            if d < maxd and isinstance(v, dict): shape(v, d+1, maxd)
            if d < maxd and isinstance(v, list) and v and isinstance(v[0], dict): shape(v[0], d+1, maxd)
for f in sys.argv[1:]:
    print("=====", f)
    shape(json.load(open(f, encoding="utf-8")))
