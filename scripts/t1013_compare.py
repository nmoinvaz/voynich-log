"""Compare the replayed T606 outputs with results/t606 and with F687.
Usage: python3 -I -B scripts/t1013_compare.py REPO"""
import csv, json, statistics, sys
from pathlib import Path

repo = Path(sys.argv[1])
old, new = repo / "results/t606", repo / "results/t1013/replay"
for f in ("t606.json", "t606.md", "controls.md", "run.log", "t606.svg"):
    a, b = (old / f).read_bytes(), (new / f).read_bytes()
    print(f"{f}: {'byte-identical' if a == b else 'differs'}")


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{p}/{i}")
    else:
        yield p, x


J = [json.loads((d / "t606.json").read_text()) for d in (old, new)]
A, B = (dict(leaves(j)) for j in J)
diff = [k for k in A.keys() | B.keys() if repr(A.get(k)) != repr(B.get(k))]
print(f"t606.json leaves: {len(A)} logged, {len(B)} replayed, {len(diff)} differ")
for k in sorted(diff)[:40]:
    print(" ", k, A.get(k), B.get(k))

f687 = next(r for r in csv.reader(open(repo / "findings.csv")) if r and r[0] == "F687")
print("F687:", " | ".join(f687[4:]))
j = J[1]
R = {(r["section"], r["trait"]): r for r in j["rows"]}
scored = [r for r in j["rows"] if not r["descriptive"] and r["status"] in ("met", "missed")]
print("met", [(r["section"], r["trait"]) for r in scored if r["status"] == "met"], "of", len(scored))
print("Voynich values", len(j["voynich"]) and sum(1 for r in j["rows"]), "control failures", j["control_failed"])
print("seeds", j["seeds"])
for key in (("AB", "partner"), ("A", "split4000"), ("A", "sh"), ("B", "sh"), ("A", "yshare"), ("B", "yshare")):
    print(key, "model", R[key]["median"], "voynich", R[key]["voynich"])
for key in (("A", "open"), ("A", "sh"), ("AB", "sh"), ("B", "sh"), ("B", "mi_z"), ("A", "mi_z")):
    print("distance", key, round(R[key]["distance"], 2))
print("farthest", [(r["section"], r["trait"], round(r["distance"], 2))
                   for r in sorted(scored, key=lambda r: -r["distance"])[:6]])
for L in "AB":
    print(L, "y-words opening lines below general rate:",
          R[L, "yshare"]["median"], statistics.median(j["runs"][str(s)][L]["yall"] for s in j["seeds"]))
