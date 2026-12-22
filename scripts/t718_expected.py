"""T718 expected detection of the half plant at each cell's scale, from the passing calibration check. Plan: results/t718/plan.md.
Usage: t718_expected.py OUTDIR   (reads calib_*.json and results/t689/sizes_*.json; writes expected.json and expected.md)
Item 3: planted mean z scaled by sqrt(cell pairs / pooled pairs), bar = base mean + 1.645 sd of the pooled check bases, share = normal
tail with the planted sd. Item 1: the pooled share (planted above the 95th percentile of the check bases), no size scale.
Gate pass chance = binomial P(16 or more of 20)."""
import json, statistics, sys
from math import comb, erf, sqrt
from pathlib import Path
R = Path(sys.argv[1]); T689 = Path(__file__).resolve().parent.parent / "results" / "t689"
CELL = {"1": "A", "2": "B", "3": "B"}


def pct95(v):
    s = sorted(v); x = .95 * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def phi(z): return .5 * (1 + erf(z / sqrt(2)))
def bpass(p, n=20, k=16): return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


out, rows = {}, []
for reading in ("ZL3b", "IT2a"):
    sz = json.loads((T689 / f"sizes_{reading}.json").read_text())
    for item in "13":
        for cell, lang in CELL.items():
            f = R / f"calib_{reading}_{item}_{lang}.json"
            if not f.exists(): continue
            c = json.loads(f.read_text()); key = f"{reading}_{item}_{cell}"
            if c["ok"] is None: continue
            if not c["ok"]:
                out[key] = dict(calibrated=False); rows.append((reading, item, f"{cell}/{lang}", "no calibrated plant", "", "", "", "")); continue
            ch = c["checks"][-1]; b, p = ch["base"], ch["plant"]; share_pool = sum(x > pct95(b) for x in p) / len(p)
            if item == "3":
                npool = sz["pooled"][lang]["adjacent"]; ncell = sz["cells"][f"{cell}/{lang}"]["adjacent"]
                bar = statistics.mean(b) + 1.645 * statistics.stdev(b); mu = statistics.mean(p) * sqrt(ncell / npool)
                share = 1 - phi((bar - mu) / statistics.stdev(p))
            else:
                share = share_pool
            out[key] = dict(calibrated=True, q=c["q"], pooled_share=share_pool, cell_share=share, pass_chance=bpass(share), design_can_pass=bpass(share) >= .5)
            rows.append((reading, item, f"{cell}/{lang}", f"{c['q']:.3f}", f"{share_pool:.2f}", f"{share:.2f}", f"{bpass(share):.2f}", "yes" if bpass(share) >= .5 else "no"))
(R / "expected.json").write_text(json.dumps(out, indent=1))
head = ["Reading", "Item", "Cell", "q", "Pooled share above bar", "Cell share (expected)", "Chance of 16 of 20", "Design can pass (>= .5)"]
md = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]
(R / "expected.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
