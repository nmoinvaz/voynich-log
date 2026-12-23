"""planted values over 200 planting seeds. Usage: t1487_spread.py OUT.json"""
import json
import sys

import t1487_lib as L

lines = L.flat(L.voynich("B"))
runs = []
for seed in range(200):
    text, joined, spots, joins = L.plant(lines, seed)
    one = L.split_oneoffs(text)
    m = L.measure(text, {"all": one, "joins": {w: c for w, c in one.items() if w in joined}})
    runs.append({k: dict(n=v["n"], multi=v["multi"], obs=v["obs"], exp=v["exp"], oe=v["oe"]) for k, v in m.items()})
with open(sys.argv[1], "w") as f:
    json.dump(runs, f)
    f.write("\n")
