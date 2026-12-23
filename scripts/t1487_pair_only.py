"""exploratory: the planted one-offs tested on the planted pair only. Usage: t1487_pair_only.py OUT.json"""
import json
import sys

import t1487_lib as L

lines = L.flat(L.voynich("B"))
text, joined, _, _ = L.plant(lines)
pair = {}
for line in lines:
    for a, b in zip(line, line[1:]):
        if a + b in joined:
            pair.setdefault(a + b, set()).add((a, b))
one = L.split_oneoffs(text)
planted = {w: sorted(pair[w] & set(cuts)) for w, cuts in one.items() if w in joined}
out = L.measure(text, {"planted_pair": planted})["planted_pair"]
with open(sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
