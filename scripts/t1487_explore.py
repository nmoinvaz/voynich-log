"""exploratory: adjacency in the 22 texts, after the control failed. Usage: t1487_explore.py OUT.json"""
import json
import sys

import t1487_lib as L
from t1487_recount_names import name

out = {}
for key in L.TEXTS:
    pages = L.load(key)
    lines = L.flat(pages)
    whole = L.measure(lines, {"all": L.split_oneoffs(lines)})["all"]
    pooled = dict(n=0, obs=[0, 0], exp=[0.0, 0.0])
    for d in L.draws(pages, 594):
        m = L.measure(d, {"all": L.split_oneoffs(d)})["all"]
        pooled["n"] += m["n"]
        for j in (0, 1):
            pooled["obs"][j] += m["obs"][j]
            pooled["exp"][j] += m["exp"][j]
    out[name(key)] = dict(whole=whole, at4000=pooled)
with open(sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
