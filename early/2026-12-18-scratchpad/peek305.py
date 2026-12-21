import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Source/voynich-log/scripts"))
import mx
from t282_sheets import load, MINW
from t300_nest2 import layout
mx.setup(sys.argv[1], sys.argv[4]); words, info, order, pos = load(Path(sys.argv[1])); lay = layout(words, info, order)
print(list(info[order[0]].keys()))
keep = [k for k in order if len(words[k]) >= MINW and info[k].get("L") in ("A", "B")]
print("kept pages", len(keep), "in lay", sum(k in lay for k in keep))
units = defaultdict(list)
for k in keep:
    h = info[k]; u = (h["Q"], int(h["B"])) if k in lay else (h["Q"], "leaf", k[0])
    units[(h["L"], u)].append(k)
for L in "AB":
    us = {u: ks for (LL, u), ks in units.items() if LL == L}
    print(L, "units", len(us), "sheets", sum(u[1] != "leaf" for u in us), "words per unit", sorted(sum(len(words[k]) for k in ks) for ks in us.values()))
print(Counter((info[k]["L"], info[k].get("I"), info[k].get("H")) for k in keep))
mixed = [(L, u, sorted({str(info[k].get("I")) for k in ks}), sorted({str(info[k].get("H")) for k in ks})) for (L, u), ks in units.items() if len({info[k].get('I') for k in ks}) > 1 or len({info[k].get('H') for k in ks}) > 1]
print("mixed units", mixed)
for (L, u), ks in sorted(units.items(), key=lambda x: (x[0][0], min(order.index(k) for k in x[1]))):
    print(L, u, [f"{k[0]}{k[1]}:{info[k].get('I')}{info[k].get('H')}:{len(words[k])}" for k in ks])
