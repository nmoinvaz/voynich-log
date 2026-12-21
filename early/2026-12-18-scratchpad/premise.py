import sys, collections, re
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t412/scripts")
from t328_gap_junction import lines
for f in ("ZL3b-n", "IT2a-n"):
    L = lines(f"voynich_20261028/data/{f}.txt")
    for lg in "AB":
        ws = ["".join(w) for l in L if l[0] == lg for w in l[2]]
        s = " ".join(ws)
        c = {k: len(re.findall(k, s)) for k in ["cth", "ckh", "cph", "cfh", "tch", "kch", "pch", "fch", "tsh", "ksh", "cht", "chk", "ee", "eee", "ch", "sh"]}
        print(f, lg, len(ws), c)
        runs = collections.Counter(); iruns = collections.Counter()
        for w in ws:
            for m in re.finditer(r"e+", w): runs[len(m[0])] += 1
            for m in re.finditer(r"i+", w): iruns[len(m[0])] += 1
        print("  e-runs", sorted(runs.items()), " i-runs", sorted(iruns.items()))
