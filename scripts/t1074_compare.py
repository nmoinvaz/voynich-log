"""T1074: every value of results/t526/t526.json against the replay, and F596's numbers against it.
Usage: t1074_compare.py, writes results/t1074/compare.csv"""
import csv, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
a, b = (json.loads((ROOT / p / "t526.json").read_text()) for p in ("results/t526", "results/t1074/replay"))


def leaves(x, k=""):
    if isinstance(x, dict):
        for n, v in x.items(): yield from leaves(v, f"{k}/{n}" if k else n)
    else: yield k, x


A, B = dict(leaves(a)), dict(leaves(b))
assert A.keys() == B.keys()
with open(ROOT / "results/t1074/compare.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["value", "logged", "replayed", "match"])
    for k in A: w.writerow([k, A[k], B[k], "yes" if A[k] == B[k] else "NO"])
print("json values", len(A), "matching", sum(A[k] == B[k] for k in A))

M, S = b["median"], b["seeds"]
typ = lambda k: M[k]["typ_R"]
for L in "AB":
    v = b["voynich"][L]
    at = lambda f: typ(f"{L}|2|{f}")
    print(L, "f0 %.1f f.06 %.1f f.15 %.1f s0 %.1f voy %.1f fall %.1f deck %.2f" % (at(0), at(.06), at(.15), typ(f"{L}|0|0"), v["typ_R"], b["fall"][L], b["deck"][L]))
    print(L, "type match f %.3f" % (.06 + .09 * (at(.06) - v["typ_R"]) / (at(.06) - at(.15))))
    print(L, "token gap by f", {f: round(M[f"{L}|2|{f}"]["tok_R"] - v["tok_R"], 1) for f in (0, .06, .15)})
    for name, x, y in (("fall", f"{L}|2|0", f"{L}|2|0.15"), ("deck", f"{L}|2|0", f"{L}|0|0")):
        d = [S[f"{x}|{i}"]["typ_R"] - S[f"{y}|{i}"]["typ_R"] for i in range(570, 575)]
        print(L, name, "per seed %.1f to %.1f" % (min(d), max(d)))
