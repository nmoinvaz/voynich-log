"""Exploratory, decides nothing: replay the 40 texts of sprite/t563 at c84f101 against the stored table.
Usage: t1295_explore.py TEXTDIR OUTDIR"""
import csv, json, runpy, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = runpy.run_path(str(ROOT / "scripts/t1295_recount.py"))
table = json.loads((ROOT / R["TABLE"]).read_text())
texts, out = Path(sys.argv[1]), Path(sys.argv[2])
rows, worst = [], 0.0
for dose, _, label in R["DOSES"]:
    for s in "BA":
        for seed in R["SEEDS"]:
            x = R["measure"](R["generated"](texts / f"h{dose}_{s}_seed{seed}"), draws=False)
            kept = table["runs"][f"{s}|{label}|{seed}"]
            for key, theirs in (("edge", kept["gates"]["edge"]), ("R", kept["t448"]["R"]), ("split", kept["split"])):
                worst = max(worst, abs(x[key] - theirs))
                rows.append([s, label, seed, key, theirs, x[key], "pass" if abs(x[key] - theirs) <= 1e-9 else "FAIL"])
with (out / "exploratory_40.csv").open("w", newline="") as handle:
    w = csv.writer(handle, lineterminator="\n")
    w.writerow(["section", "p_h", "seed", "measure", "T563", "recount", "pass"])
    w.writerows(rows)
print(f"rows {len(rows)}, failures {sum(r[-1] != 'pass' for r in rows)}, largest difference {worst:.3g}")
