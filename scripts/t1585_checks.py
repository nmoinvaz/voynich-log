"""T1585 comparison of the recount with T816's results, under the tolerances in results/t1585/plan.md.
Usage: t1585_checks.py OUT_DIR    reads OUT_DIR and results/t816, writes OUT_DIR/checks.csv."""
import csv, hashlib, json, math, random, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from t1585_recount import NBATCH, NBOOT, NDRAW, NLONG, pct

OUT = Path(sys.argv[1])
T816 = ROOT / "results/t816"
Q = {"batch05": .05, "batch50": .5, "batch95": .95}


def table(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))


def key(r): return r["variant"], r["reading"], r["cell"]


mine = {key(r): r for r in table(OUT / "cells.csv")}
theirs = {key(r): r for r in table(T816 / "cells.csv")}
my_bars, their_bars = ({k: [float(r["bar"]) for r in rows if key(r) == k] for k in mine}
                       for rows in (table(OUT / "batches.csv"), table(T816 / "batches.csv")))


def quantile_se(bars, p):
    rng = random.Random(1585)
    return statistics.pstdev([pct(rng.choices(bars, k=len(bars)), p) for _ in range(NBOOT)])


def long_se(k):
    r = theirs[k]
    return (float(r["boot95"]) - float(r["boot05"])) / 3.29, float(mine[k]["boot_sd"])


def share_se(a, b):
    """SE of each share of 25 batches, pooled when either sits at 0 or 1."""
    if {a, b} & {0, NBATCH}:
        p = (a + b + 1) / (2 * NBATCH + 2)
        return (math.sqrt(p * (1 - p) / NBATCH),) * 2
    return tuple(math.sqrt(h / NBATCH * (1 - h / NBATCH) / NBATCH) for h in (a, b))


rows = []


def add(kind, name, target, own, tol):
    exact = target == own
    ok = exact if tol == 0 else abs(float(target) - float(own)) <= tol
    rows.append({"name": name, "kind": kind, "T816": target, "recount": own, "tolerance": round(tol, 4),
                 "exact": int(exact), "pass": int(ok)})


def tolerance(k, field, half):
    if field in ("long95", "boot05", "boot95"):
        a, b = long_se(k)
    elif field in Q:
        a, b = quantile_se(their_bars[k], Q[field]), quantile_se(my_bars[k], Q[field])
    elif field in ("wins", "share"):
        a, b = share_se(int(theirs[k]["wins"]), int(mine[k]["wins"]))
        a, b = (a * NBATCH, b * NBATCH) if field == "wins" else (a, b)
    else:
        return 0
    return 4 * math.hypot(a, b) + half


def draw_value(kind, name, k, field, target, half):
    add(kind, name, target, float(mine[k][field]), tolerance(k, field, half))


def yes(flag): return "yes" if flag else "no"


B = [(v, rd) for rd in ("ZL3b", "IT2a") for v in ("V0", "V1", "V2", "V3", "V4")]
D = "deciding"
for rd, wins in (("ZL3b", 23), ("IT2a", 19)):
    draw_value(D, f"F909 {rd} V0 B wins of 25", ("V0", rd, "B"), "wins", float(wins), .5)
for v, bar in zip(("V0", "V1", "V2", "V3", "V4"), (116.05, 116.00, 115.00, 114.00, 117.00)):
    draw_value(D, f"F909 ZL3b {v} B long bar", (v, "ZL3b", "B"), "long95", bar, .005)
    draw_value(D, f"F909 IT2a {v} B long bar", (v, "IT2a", "B"), "long95", 110.00, .005)
for v, rd in B:
    r = mine[v, rd, "B"]
    add(D, f"F909 {rd} {v} B X above long bar", "yes", yes(int(r["X"]) > float(r["long95"])), 0)
    add(D, f"F909 {rd} {v} B X above bootstrap upper end", "yes", yes(int(r["X"]) > float(r["boot95"])), 0)
add(D, "F909 ZL3b V0 B X", 120, int(mine["V0", "ZL3b", "B"]["X"]), 0)
add(D, "F909 IT2a V0 B X", 112, int(mine["V0", "IT2a", "B"]["X"]), 0)
v1 = mine["V1", "ZL3b", "B"]
add(D, "F909 ZL3b V1 B X", 122, int(v1["X"]), 0)
add(D, "F909 ZL3b V1 B original bar", 129.35, float(v1["original_bar"]), 0)
draw_value(D, "F909 ZL3b V1 B wins of 25", ("V1", "ZL3b", "B"), "wins", 25.0, .5)
draw_value(D, "F909 ZL3b V1 B long bar (restated)", ("V1", "ZL3b", "B"), "long95", 116.00, .005)
missed = [f"{rd} {v}" for v, rd in B if int(mine[v, rd, "B"]["X"]) <= float(mine[v, rd, "B"]["original_bar"])]
add(D, "F909 T813's only B miss", "ZL3b V1", ";".join(missed), 0)
draw_value(D, "F909 ZL3b V0 B batch p5 (about 107)", ("V0", "ZL3b", "B"), "batch05", 107.0, .5)
draw_value(D, "F909 ZL3b V0 B batch p95 (about 121)", ("V0", "ZL3b", "B"), "batch95", 121.0, .5)

draws = {p.stem: json.loads(p.read_text()) for p in (OUT / "draws").glob("*.json")}
first = next(iter(draws.values()))
add(D, "F909 batches per cell", 25, len(first["batches"]), 0)
add(D, "F909 draws per batch", 20, len(first["batches"][0]), 0)
add(D, "F909 long-run draws", 1000, len(first["long"]), 0)
add(D, "F909 bootstrap resamples", 2000, NBOOT, 0)
v0 = table(OUT / "v0.csv")
add(D, "F909 V0 outputs reproduced", 21, sum(int(r["equal_t813_v0"]) for r in v0), 0)
add(D, "F909 original null arrays reproduced", 6, sum(int(r["equal_t790"]) for r in v0 if r["file"].startswith("gate_")), 0)
decision = dict(l.rsplit(" ", 1) for l in (OUT / "decision.txt").read_text().splitlines())
add(D, "F909 distinct A and B draw files", 14, int(decision["distinct A or B inputs"]), 0)
add(D, "T816 call", (T816 / "decision.txt").read_text().strip(), decision["call"], 0)

frozen = json.loads((T816 / "frozen.json").read_text())
add("beside", "seeds", 27, sum(a == b for a, b in zip(frozen["seeds"], json.loads((OUT / "seeds.json").read_text()))), 0)
add("beside", "distinct inputs", 21, len(draws), 0)
for k in mine:
    name = " ".join(k)
    for field in ("X", "original_bar", "long95", "boot05", "boot95", "batch05", "batch50", "batch95", "wins", "share"):
        target, own = float(theirs[k][field]), float(mine[k][field])
        add("beside", f"{name} {field}", target, own, tolerance(k, field, .005 if field not in ("wins", "share") else 0))
    add("beside", f"{name} label", theirs[k]["label"], mine[k]["label"], 0)
their_batches, my_batches = table(T816 / "batches.csv"), table(OUT / "batches.csv")
add("beside", "batches.csv rows equal (seed, bar, above)", len(their_batches),
    sum(a == b for a, b in zip(their_batches, my_batches)), 0)
text, cell_name, equal = (T816 / "tables.md").read_text(), None, 0
for line in text.splitlines():
    if line.startswith("## "): cell_name = line[3:]
    if not line.startswith("| V"): continue
    v, rd, x, orig, long95, ci, p5, p50, p95, wins, share, label = [c.strip() for c in line.strip("|").split("|")]
    r = mine[v, rd, cell_name]
    printed = [x, orig, long95, *ci.split("\u2013"), p5, p50, p95, wins, share.rstrip("%")]
    own = [float(r[f]) for f in ("X", "original_bar", "long95", "boot05", "boot95", "batch05", "batch50", "batch95", "wins")]
    equal += ([float(c) for c in printed] == own + [round(100 * float(r["share"]))]
              and label.replace("\u2014", "") == r["label"])
add("beside", "tables.md rows equal", 30, equal, 0)
for p in sorted((T816 / "draws").glob("*.json")):
    t, m = json.loads(p.read_text()), draws.get(p.stem, {})
    add("beside", f"draw file {p.stem} counts", "equal",
        "equal" if (t["batches"], t["long"]) == (m.get("batches"), m.get("long")) else "differs", 0)

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for kind in (D, "beside"):
    part = [r for r in rows if r["kind"] == kind]
    print(kind, len(part), "checks,", sum(r["pass"] for r in part), "pass,", sum(r["exact"] for r in part), "exact")
for r in rows:
    if not r["pass"] or r["kind"] == D: print(r["name"], r["T816"], r["recount"], r["tolerance"], "pass" if r["pass"] else "FAIL")
