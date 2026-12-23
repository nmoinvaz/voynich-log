"""T1250: compare the replay with results/t916 and print the README and F1006 numbers. Run from the worktree root."""
import csv, hashlib, statistics as S
from pathlib import Path

OLD, NEW = Path("results/t916"), Path("results/t1250/replay")

print("# files")
for p in sorted(OLD.iterdir()):
    if p.name in ("README.md", "plan.md", "plan.sha256"): continue
    q = NEW / p.name
    print(p.name, "missing" if not q.exists() else "identical" if p.read_bytes() == q.read_bytes() else "DIFFERS")


def rd(n): return list(csv.DictReader(open(NEW / n)))


sc, st, be, ga = rd("scores.csv"), rd("controls_stretches.csv"), rd("beside.csv"), rd("gates.csv")
CL = ["G", "Q", "C", "Y", "N", "L"]
print("# controls")
for r in rd("controls.csv"): print(r["control"], r["calls"], "of", r["units"], "bar", r["bar"], r["result"])
print("# gates")
for L in "AB":
    g = [r for r in ga if r["cell"].endswith(L) and r["result"] != "info"]
    print(L, "rows", len(g), {x: sum(r["result"] == x for r in g) for x in ("pass", "FAIL", "info-FAIL")})
for cell in ("IT2a-B", "ZL3b-B"):
    for gate in dict.fromkeys(r["gate"] for r in ga if r["result"] != "info"):
        v = [int(r["count"]) for r in ga if r["cell"] == cell and r["gate"] == gate]
        print(cell, gate, min(v), "to", max(v))
print("# reader")
for r in rd("reader.csv"): print(dict(r))
print("# scores")
for r in sc: print(r["cell"], r["class"], "R", r["R"], "CI", r["R_lo"], r["R_hi"], "p", r["p_low"], r["p_high"], r["call"])
print("# bible B R over all classes")
b = [float(r["R"]) for r in st if r["size"] == "B"]
print("stretches", len(b) // 6, "min", min(b), "max", max(b), "median", S.median(b))
print("# generated")
gen = [r for r in be if r["part"] == "generated"]
print("texts", len({r["text"] for r in gen}), "quota calls", sum(r["call"] == "quota" for r in gen))
for cn in CL:
    v = [float(r["R"]) for r in gen if r["class"] == cn]
    print(cn, "quota", sum(r["call"] == "quota" for r in gen if r["class"] == cn), "median", round(S.median(v), 4), "min", min(v), "max", max(v))
v = [float(r["R"]) for r in gen if r["class"] == "pooled"]; print("pooled", min(v), "to", max(v))
print("# verse and paragraph-first removed")
for r in be:
    if r["part"] != "generated": print(r["text"], r["class"], "R", r["R"], r["call"])
