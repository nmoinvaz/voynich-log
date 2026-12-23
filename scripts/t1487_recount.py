"""counts for the 22 texts and the planted control.
Usage: t1487_recount.py OUT.json [fresh|cumulative] [sample|shuffle]"""
import json
import sys

import t1487_lib as L
from t1487_recount_names import name


mode = sys.argv[2] if len(sys.argv) > 2 else "fresh"
how = sys.argv[3] if len(sys.argv) > 3 else "sample"
out = {"draws": mode, "order": how, "braces": {}}
for braces in ("keep", "delete"):
    counts = {}
    for key in L.TEXTS:
        if braces == "delete" and key[0] != "Voynich":
            continue
        pages = L.load(key, braces)
        lines = L.flat(pages)
        counts[name(key)] = dict(
            words=sum(map(len, lines)), whole=len(L.split_oneoffs(lines)),
            sum4000=sum(len(L.split_oneoffs(d)) for d in L.draws(pages, 592, mode)))
    lines = L.flat(L.voynich("B", braces))
    text, joined, spots, joins = L.plant(lines, how=how)
    one = L.split_oneoffs(text)
    made = {w: c for w, c in one.items() if w in joined}
    planted = L.measure(text, {"all": one, "joins": made}, how=how)
    planted.update(spots=spots, joined=joins)
    out["braces"][braces] = dict(counts=counts, planted=planted)
with open(sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
