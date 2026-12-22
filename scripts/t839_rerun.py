"""T839 checks b3 and d: the rerun of t829 score against results/t829/score.json and T806's score.json.

Usage: t839_rerun.py OUTDIR   (OUTDIR holds rerun/score.json and checks.csv)
"""
import csv
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1])
new = json.loads((out / "rerun/score.json").read_text())
old = json.loads((root / "results/t829/score.json").read_text())
t806 = json.loads((root / "results/t806/score.json").read_text())


def gaps(x, y, path=""):
    if isinstance(x, dict):
        for k in x:
            yield from gaps(x[k], y[k], f"{path}/{k}")
    elif isinstance(x, bool) or isinstance(x, str):
        yield path, 0 if x == y else float("inf")
    elif isinstance(x, (int, float)):
        yield path, abs(x - y)


rows = []
all_gaps = list(gaps(old, new))
worst = max(all_gaps, key=lambda g: g[1])
rows.append({"check": "d rerun of score reproduces results/t829/score.json", "reading": "all",
             "result": "pass" if worst[1] < 1e-9 and old["verdict"] == new["verdict"] else "FAIL",
             "detail": f"{len(all_gaps)} numbers and labels compared, largest gap {worst[1]:.1e} at {worst[0]}, verdict {new['verdict']}"})
for language in "BA":
    for name in ("ZL", "IT"):
        f, e = new[language][name]["free"], t806[language][name]
        gap = max(abs(f[k] - e[k]) for k in ("E1", "E2", "E3", "D", "L", "pE1", "pE2", "pD", "pL"))
        rows.append({"check": "b3 free E1, E2, E3, D equal results/t806/score.json", "reading": f"{name} {language}",
                     "result": "pass" if gap < 1e-9 else "FAIL",
                     "detail": f"max diff {gap:.1e}; E1 {f['E1']:+.4f} E2 {f['E2']:+.4f} E3 {f['E3']:+.4f} D {f['D']:+.4f}"})
for r in rows:
    print(r["check"], r["reading"], r["result"], r["detail"])
with open(out / "checks.csv", "a", newline="") as fh:
    csv.DictWriter(fh, ["check", "reading", "result", "detail"]).writerows(rows)
