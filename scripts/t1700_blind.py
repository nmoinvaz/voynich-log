"""T1700: blind.csv from counts.json. usage: t1700_blind.py <outdir>"""
import csv, json, math, sys
from pathlib import Path

out = Path(sys.argv[1])
d = json.loads((out / "counts.json").read_text())["IT2a"]["named"]


def tol_draw(ht, nt, ho, no, edge_extra=(), scale=1.0):
    """4 SE of the difference. Shares are hits/n; pooled when either sits at 0, 1 or the floor."""
    a, b = ht / nt, ho / no
    edge = any(x in (0, 1) for x in (a, b)) or any(x in (0, 1) for x in edge_extra)
    if edge:
        a = b = (ht + ho + 1) / (nt + no + 2)
    return 4 * math.sqrt(a * (1 - a) / nt + b * (1 - b) / no) * scale


rows = []
for name, k, t in (("pages ch/sh and o/qo", 0, 21), ("pages ch/sh and t/k", 1, 73), ("pages o/qo and t/k", 2, 21)):
    rows.append((name, t, d["pages"][k], "exact", d["pages"][k] == t))
for name, v, t in (("r ch/sh and o/qo", d["r"][0], "-0.154"), ("r ch/sh and t/k", d["r"][1], "0.019"),
                   ("r o/qo and t/k", d["r"][2], "0.184"), ("mean r", d["mean"], "0.016")):
    rows.append((name, t, f"{v:.3f}", "exact", f"{v:.3f}" == t))
tol = tol_draw(round(.400 * 10001) - 1, 10000, d["hits"], 10000) + .0005
rows.append(("p of mean r", ".400", f"{d['p']:.4f}", f"{tol:.4f}", abs(d["p"] - .400) <= tol))
for name, key, t, n in (("forecast of 1000", "forecast", 997, 1000), ("positive control of 20", "control", 20, 20),
                        ("null arm of 20", "null_arm", 1, 20)):
    tol = tol_draw(t, n, d[key], n, scale=n) + .5
    rows.append((name, t, d[key], f"{tol:.1f}", abs(d[key] - t) <= tol))
call = "supported" if d["p"] < .01 else "refuted" if d["p"] > .05 else "mixed"
gates = d["forecast"] >= 970 and d["control"] >= 18 and min(d["pages"]) >= 3
rows.append(("gates", "pass", "pass" if gates else "miss", "exact", gates))
rows.append(("call", "refuted", call if gates else "control-failed", "exact", gates and call == "refuted"))
with open(out / "blind.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("value", "target", "yours", "tolerance", "result"))
    w.writerows((*r[:4], "pass" if r[4] else "fail") for r in rows)
print((out / "blind.csv").read_text())
