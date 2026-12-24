"""T1725 report: judge the recount against T966's logged values.
Usage: t1725_report.py RUN_DIR OUT_DIR T966_DIR
Reads the saved counts first (blind part), then T966's per-seed result files for standard errors."""
import csv, glob, math, statistics, sys
from collections import defaultdict
from pathlib import Path

RUN, OUT, T966 = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
BIBLES = ["Latin", "Italian", "German"]; CELLS = [(t, L) for t in BIBLES for L in "AB"]
CORE = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types"]
ALL13 = CORE + ["linestart", "firstline", "shorten", "fill"]
TWO = ["disk+swap", "disk+disk", "disk+sort", "sort+swap", "sort+disk", "turn+swap", "turn+disk"]
CLAIM = ["plain", "line sort", "page swap", "page disk", "line full", "sort+swap", "sort+disk"]

# values printed in results/t966/README.md (Latin A, Latin B, Italian A, Italian B, German A, German B): median %, seeds in band
TGT = {"plain": [(58.6, 0), (58.2, 0), (57.7, 0), (58.9, 0), (64.8, 0), (71.3, 0)],
       "line sort": [(78.1, 10), (74.8, 5), (75.5, 7), (68.4, 0), (81.9, 10), (79.1, 10)],
       "page swap": [(72.0, 0), (72.4, 0), (73.7, 3), (76.5, 9), (79.9, 10), (83.1, 10)],
       "page disk": [(56.9, 0), (55.1, 0), (57.4, 0), (58.0, 0), (64.9, 0), (72.6, 0)],
       "sort+swap": [(80.9, 10), (83.5, 10), (82.4, 10), (81.6, 10), (89.1, 10), (88.7, 10)],
       "sort+disk": [(76.3, 9), (76.5, 10), (75.5, 7), (72.0, 0), (85.0, 10), (81.0, 10)],
       "line full": [(89.8, 10), (92.7, 10), (91.6, 10), (89.6, 10), (91.4, 10), (90.8, 10)]}
BIBLES_MET = {"plain": 0, "line sort": 1, "page swap": 1, "page disk": 0, "line full": 3, "sort+swap": 3, "sort+disk": 2}
TGT_CORE_TWO = {"disk+swap": (6, 7), "disk+disk": (8, 8), "disk+sort": (8, 9), "sort+swap": (7, 6), "sort+disk": (8, 8),
                "turn+swap": (7, 7), "turn+disk": (9, 9)}


def load(paths):
    d = defaultdict(list)
    for p in sorted(paths):
        for r in csv.DictReader(open(p)):
            r["seed"] = int(r["seed"]); d[(r["arm"], r["text"], r["layout"])].append(r)
    for v in d.values(): v.sort(key=lambda r: r["seed"])
    return d


def num(r, k): return float(r[k])


own = load(glob.glob(str(RUN / "arms_rows_*.csv")))
gate = load(glob.glob(str(RUN / "gate_rows_*.csv")))
for k, v in gate.items():
    if k[0] == "plain": own[k] = v
checks, blind = [], []


def chk(name, result, ok, where=""): checks.append([name, result, int(ok), where]); print(name, "|", result, "|", int(ok))


# ---- controls from my own counts (no target file needed) ----
for t in BIBLES: pass
for name, f in [("gate_checks_0.csv", None)]:
    for r in csv.DictReader(open(RUN / name)): chk("own: " + r["check"], r["result"], r["pass"] == "1", f"results/t1725/run1/{name}")


def cell_ok(rows, k): return sum(int(r["m_" + k]) for r in rows) >= 8


def meets(arm, k, src=own):
    n = sum(cell_ok(src[(arm, t, "A")], k) and cell_ok(src[(arm, t, "B")], k) for t in BIBLES)
    return n >= 2, n


same = 0; tot = 0; diffs = []
for t, L in CELLS:
    for a, b in zip(gate[("plain", t, L)], gate[("fixed key", t, L)]):
        tot += 1; ok = all(a[k] == b[k] for k in ALL13) and a["driftp"] == b["driftp"]; same += ok
        if not ok: diffs.append((t, L, a["seed"]))
chk("fixed key identical to plain on all 13", f"{same} of {tot}", same == tot, f"fixed-key mismatches {diffs[:3]}")

lay = 0; laytot = 0
for (arm, t, L), rows in sorted(own.items()):
    if arm == "plain" or t == "Timm": continue
    for r in rows:
        p = own[("plain", t, L)][0]; laytot += 1
        lay += all(r[k] == p[k] for k in ("firstline", "shorten", "fill"))
chk("layout traits (first-line gain, line-final shortening, last-line fill) equal plain", f"{lay} of {laytot}", lay == laytot)

timm_new = [k for k in ALL13 if cell_ok(gate[("Timm", "Timm", "A")], k) and cell_ok(gate[("Timm", "Timm", "B")], k) and not meets("plain", k, gate)[0]]
chk("Timm calls a new trait against plain (positive control)", ",".join(timm_new) or "none", "oneedit" in timm_new)
fx_new = [k for k in ALL13 if meets("fixed key", k, gate)[0] and not meets("plain", k, gate)[0]]
chk("fixed key calls no new trait (negative control)", ",".join(fx_new) or "none", not fx_new)
tm = {L: statistics.median(float(r["oneedit"]) for r in gate[("Timm", "Timm", L)]) for L in "AB"}
chk("Timm one-edit, both layouts (target 97.3)", f"{tm['A'] * 100:.2f} / {tm['B'] * 100:.2f}", all(abs(v * 100 - 97.3) <= .05 for v in tm.values()))
pl_ok = all(r["oneedit"] == own[("plain", t, L)][0]["oneedit"] for t, L in CELLS for r in own[("plain", t, L)])
chk("plain one-edit is the same on all 10 seeds", str(pl_ok), pl_ok)
ctrl_fail = [c for c in checks if not c[2]]
(OUT / "controls.csv").write_text("check,result,pass,where\n" + "".join(",".join(f'"{x}"' if "," in str(x) else str(x) for x in c) + "\n" for c in checks))

# ---- own deciding values, saved before the target's per-seed files are read ----
def med_pct(arm, t, L): return statistics.median(float(r["oneedit"]) for r in own[(arm, t, L)]) * 100
def inband(arm, t, L): return sum(int(r["m_oneedit"]) for r in own[(arm, t, L)])
def core_vals(arm, L): return [int(r["m_core_missed"]) for t in BIBLES for r in own[(arm, t, L)]]
def core_med(arm, L): return statistics.median(core_vals(arm, L))
def core_med2(arm, L): return statistics.median(statistics.median(int(r["m_core_missed"]) for r in own[(arm, t, L)]) for t in BIBLES)
with open(OUT / "own_counts.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["arm", "text", "layout", "median_oneedit_pct", "seeds_in_band", "core_missed_median"])
    for arm in CLAIM + [a for a in TWO if a not in CLAIM]:
        for t, L in CELLS:
            w.writerow([arm, t, L, f"{med_pct(arm, t, L):.4f}", inband(arm, t, L), statistics.median(int(r["m_core_missed"]) for r in own[(arm, t, L)])])

# ---- target per-seed spread (result files of T966, not scripts) ----
def target_rows():
    d = defaultdict(list)
    for name in ("arms.csv", "gate.csv"):
        for r in csv.DictReader(open(T966 / name)): d[(r["arm"], r["text"], r["layout"])].append(r)
    return d


TR = target_rows()
SE = lambda sd, n=10: 1.2533 * sd / math.sqrt(n)
MCOL = ["m_" + k for k in CORE]


def tmiss(r): return 9 - sum(int(r[c]) for c in MCOL)


def sd_of(xs): return statistics.stdev(xs) if len(xs) > 1 else 0.0


def judge(id_, label, own_v, tgt_v, tol, hit=None):
    ok = abs(own_v - tgt_v) <= tol if hit is None else hit
    blind.append([id_, label, f"{own_v:.4f}", f"{tgt_v}", f"{tol:.4f}", "pass" if ok else "fail"]); return ok


# D1 one-edit medians
for arm in CLAIM:
    for (t, L), (tv, kt) in zip(CELLS, TGT[arm]):
        trows = TR.get((arm, t, L), [])
        sdt = sd_of([float(r["oneedit"]) * 100 for r in trows]) if trows else float("nan")
        sdo = sd_of([float(r["oneedit"]) * 100 for r in own[(arm, t, L)]])
        tol = 4 * math.sqrt(SE(sdt) ** 2 + SE(sdo) ** 2) + .05
        judge("D1", f"{arm} {t} {L} median one-edit %", med_pct(arm, t, L), tv, tol)
        # seeds in band, non-deciding
        ko = inband(arm, t, L); pb = (kt + ko + 1) / 22; se = math.sqrt(pb * (1 - pb) / 10)
        tolc = 4 * math.sqrt(2) * se * 10 + .5
        blind.append(["info", f"{arm} {t} {L} seeds in band of 10", str(ko), str(kt), f"{tolc:.2f}", "pass" if abs(ko - kt) <= tolc else "fail"])
for L, tv in zip("AB", (97.3, 97.3)):
    judge("D1", f"Timm {L} one-edit %", tm[L] * 100, tv, .05)

# D2 calls
def count_tol(ko, kt):
    pb = (kt + ko + 1) / 22; return 4 * math.sqrt(2) * math.sqrt(pb * (1 - pb) / 10) * 10 + .5


def noise_check(arm):
    """Bibles whose call differs from the target's: do the flipping cell counts match under the count rule?"""
    bad, flips = [], []
    for i, ((t, L), (tv, kt)) in enumerate(zip(CELLS, TGT[arm])):
        ko = inband(arm, t, L)
        if (ko >= 8) != (kt >= 8):
            flips.append(f"{t} {L}: own {ko} target {kt} of 10 (tol {count_tol(ko, kt):.1f})")
            if abs(ko - kt) > count_tol(ko, kt): bad.append(f"{t} {L}")
    return flips, bad


noise = {}
for arm in CLAIM:
    n = meets(arm, "oneedit")[1]; hit = None; lab = f"{arm} oneedit Bibles met"
    if n != BIBLES_MET[arm]:
        flips, bad = noise_check(arm); noise[arm] = flips; hit = not bad
        lab += " (differs; flipping cells: " + "; ".join(flips) + (" -> within draw noise)" if hit else " -> NOT within draw noise)")
    judge("D2", lab, n, BIBLES_MET[arm], 0, hit)
newt = {}
for arm in ("sort+swap", "sort+disk"):
    l, p = arm.split("+"); lk, pk = "line " + l, "page " + p
    newt[arm] = [k for k in ALL13 if meets(arm, k)[0] and not meets(lk, k)[0] and not meets(pk, k)[0] and not meets("plain", k, gate)[0]]
    hit = None; lab = f"{arm} new trait is oneedit (own: {','.join(newt[arm]) or 'none'})"
    if "oneedit" not in newt[arm]:
        hit = arm in noise and not noise_check(arm)[1]
        if hit: lab += " (follows from the Bibles-met call, within draw noise)"
    judge("D2", lab, float("oneedit" in newt[arm]), 1.0, 0, hit)
# new traits of every two-pass arm (information, T966 filed oneedit twice)
allnew = {}
for arm in TWO:
    l, p = arm.split("+"); lk, pk = "line " + l, "page " + p
    if (lk, "Latin", "A") in own and (pk, "Latin", "A") in own:
        allnew[arm] = [k for k in ALL13 if meets(arm, k)[0] and not meets(lk, k)[0] and not meets(pk, k)[0] and not meets("plain", k, gate)[0]]
    else:
        allnew[arm] = [k for k in ALL13 if meets(arm, k)[0] and not meets("plain", k, gate)[0]]

# D3 core misses of plain, and convention check against target rows
def tcell(arm): return {(t, L): [tmiss(r) for r in TR[(arm, t, L)]] for t, L in CELLS}
def pooled(vals, L): return statistics.median([x for t in BIBLES for x in vals[(t, L)]])
def median_of(vals, L): return statistics.median(statistics.median(vals[(t, L)]) for t in BIBLES)
conv = {"pooled": 0, "per-bible": 0}
for arm, (a, b) in TGT_CORE_TWO.items():
    tc = tcell(arm); conv["pooled"] += (pooled(tc, "A"), pooled(tc, "B")) == (a, b); conv["per-bible"] += (median_of(tc, "A"), median_of(tc, "B")) == (a, b)
use = "pooled" if conv["pooled"] >= conv["per-bible"] else "per-bible"
blind.append(["info", "convention for core-missed median (target rows reproduce README 7 arms)", use, f"pooled {conv['pooled']}/7 per-bible {conv['per-bible']}/7", "", "info"])
cm = core_med if use == "pooled" else core_med2
tp = tcell("plain") if ("plain", "Latin", "A") in TR else None
for L, tv in zip("AB", (6, 7)):
    vals_o = {(t, L): [int(r["m_core_missed"]) for r in own[("plain", t, L)]] for t in BIBLES}
    var_o = statistics.mean(sd_of(v) ** 2 for v in vals_o.values())
    var_t = statistics.mean(sd_of(v) ** 2 for v in tp.values() if v) if tp else var_o
    tol = 4 * math.sqrt(SE(math.sqrt(var_o), 30) ** 2 + SE(math.sqrt(var_t), 30) ** 2) + .25
    judge("D3", f"plain {L} median core missed of 9", cm("plain", L), tv, tol)

# D4 calls and medians of two-pass arms
for arm, (ta, tb) in TGT_CORE_TWO.items():
    own_fewer = cm(arm, "A") < cm("plain", "A") and cm(arm, "B") < cm("plain", "B")
    judge("D4", f"{arm}: fewer core misses than plain in both layouts (own A {cm(arm, 'A')} B {cm(arm, 'B')}, plain {cm('plain', 'A')}/{cm('plain', 'B')})", float(own_fewer), 0.0, 0)
for arm, (ta, tb) in TGT_CORE_TWO.items():
    for L, tv in zip("AB", (ta, tb)):
        vals_o = {(t, L): [int(r["m_core_missed"]) for r in own[(arm, t, L)]] for t in BIBLES}; tc = tcell(arm)
        var_o = statistics.mean(sd_of(v) ** 2 for v in vals_o.values()); var_t = statistics.mean(sd_of(tc[(t, L)]) ** 2 for t in BIBLES)
        tol = 4 * math.sqrt(SE(math.sqrt(var_o), 30) ** 2 + SE(math.sqrt(var_t), 30) ** 2) + .25
        ok = abs(cm(arm, L) - tv) <= tol
        blind.append(["info", f"{arm} {L} median core missed", f"{cm(arm, L)}", f"{tv}", f"{tol:.2f}", "pass" if ok else "fail"])

# D5 line full all six cells in band, 89.6..92.7
ok5 = all(cell_ok(own[("line full", t, L)], "oneedit") for t, L in CELLS)
meds = [med_pct("line full", t, L) for t, L in CELLS]
judge("D5", f"line full oneedit in band in all 6 cells (own medians {min(meds):.1f} to {max(meds):.1f}; target 89.6 to 92.7)", float(ok5), 1.0, 0)
# D6 gate outcomes
for c in checks:
    if c[0].startswith(("Timm calls", "fixed key", "own: full", "own: line turn", "layout traits")):
        blind.append(["D6", c[0], c[1], "pass", "", "pass" if c[2] else "fail"])

with open(OUT / "blind.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["id", "row", "own", "target", "tolerance", "result"]); w.writerows(blind)
dec = [b for b in blind if b[0].startswith("D")]
fails = [(i + 2, b) for i, b in enumerate(blind) if b[0].startswith("D") and b[5] == "fail"]
rows = [["control", c[0], c[1], "pass" if c[2] else "fail", c[3]] for c in checks]
for i, b in enumerate(blind):
    if b[0].startswith("D"): rows.append([b[0], b[1], f"own {b[2]} target {b[3]} tol {b[4]}", b[5], f"results/t1725/blind.csv:{i + 2}" if b[5] == "fail" else ""])
with open(OUT / "checks.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["kind", "check", "value", "result", "failing_case"]); w.writerows(rows)
verdict = "control-failed" if ctrl_fail else ("supported" if not fails else "refuted")
summary = [f"verdict: {verdict}", f"deciding rows: {len(dec)}, failed: {len(fails)}", f"control failures: {len(ctrl_fail)}",
           f"new traits own (sort+swap, sort+disk): {newt}", f"new traits all two-pass arms: {allnew}", f"core-missed convention: {use}"]
for i, b in fails: summary.append(f"FAIL blind.csv:{i} {b}")
(OUT / "verdict.txt").write_text("\n".join(summary) + "\n"); print("\n".join(summary))
