import sys
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t418/scripts")
from pathlib import Path
from t418c_short_line_end import full_lines, classify
from t328_gap_junction import lines
L = full_lines(Path("voynich_20261028/data/ZL3b-n.txt")); O = lines(Path("voynich_20261028/data/ZL3b-n.txt"))
print(len(L), len(O))
for l in L[40:46]: print(l["page"], l["pfirst"], l["plast"], l["gap"], l["chars"], [(s, "".join(w) if w else None) for s, w in l["toks"]])
import collections
for lg in "AB":
    f, s, ff = classify(L, lg); print(lg, len(f), len(s), len(ff), collections.Counter(x[1] for x in s))
seps = collections.Counter(s for l in L for s, _ in l["toks"]); print(seps)
