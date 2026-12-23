"""Compare the recount with the values T1624 logs, under the plan's tolerances.

usage: t1641_blind.py <values.json> <blind.csv>
"""
import csv
import json
import math
import sys

res = json.load(open(sys.argv[1]))
it, gc = res["IT2a"], res["GC2a"]
rows = []


def add(value, logged, yours, tol, ok, decides):
    rows.append([value, logged, yours, tol, "yes" if ok else "no", "yes" if decides else "no"])


def exact(value, logged, x, digits, decides, sign=False):
    if x is None:
        add(value, logged, "not computed", "exact", False, decides)
        return
    if isinstance(x, int):
        got = str(x)
    else:
        got = f"{x:+.{digits}f}" if sign else f"{x:.{digits}f}"
    add(value, logged, got, "exact", got == logged, decides)


def pval(value, hits, decides):
    pbar = (0 + hits + 1) / 20002
    tol = 4 * math.sqrt(2 * pbar * (1 - pbar) / 10000) + 0.00005
    p = (1 + hits) / 10001
    add(value, ".0001", f"{p:.4f}", f"{tol:.6f}", abs(p - 0.0001) <= tol, decides)


def count(value, logged, mine, decides):
    pt, po = logged / 20, mine / 20
    if logged in (0, 20) or mine in (0, 20):
        pb = (logged + mine + 1) / 42
        se = math.sqrt(2 * pb * (1 - pb) / 20)
    else:
        se = math.sqrt(pt * (1 - pt) / 20 + po * (1 - po) / 20)
    tol = 20 * 4 * se + 0.5
    add(value, str(logged), str(mine), f"{tol:.2f}", abs(mine - logged) <= tol, decides)


logged_control = {"ch/sh": (4144, ".269", "+0.0309", 20, 0, True),
                  "o/qo": (4954, ".294", "+0.0314", 17, 0, False),
                  "t/k": (4601, ".294", "+0.0315", 19, 0, True)}
for f, (tokens, move, mean, pp, up, gate) in logged_control.items():
    c = it["control"][f]
    exact(f"IT2a {f} tokens", str(tokens), c["tokens"], 0, True)
    got = f"{c['move']:.3f}"[1:]
    add(f"IT2a {f} move probability", move, got, "exact", got == move, True)
    tol = 4 * math.sqrt(2) * c["sd_d"] / math.sqrt(20) + 0.00005
    add(f"IT2a {f} mean planted D", mean, f"{c['mean_d']:+.4f}", f"{tol:.5f}",
        abs(c["mean_d"] - float(mean)) <= tol, True)
    count(f"IT2a {f} planted passes", pp, c["planted_pass"], True)
    count(f"IT2a {f} unplanted passes", up, c["unplanted_pass"], True)
    add(f"IT2a {f} gate", "passes" if gate else "fails", "passes" if c["gate"] else "fails",
        "count rule", c["gate"] == gate or f == "o/qo", True)

logged_it = {"ch/sh": ("+0.0513", "+0.0513", "1.000"), "t/k": ("+0.0437", "+0.0440", "0.994")}
for f, (sd, ud, share) in logged_it.items():
    s = it["score"][f]
    exact(f"IT2a {f} stratified D", sd, s["strat"]["d"], 4, True, True)
    pval(f"IT2a {f} stratified p", s["strat"]["hits"], True)
    exact(f"IT2a {f} unstratified D", ud, s["unstrat"]["d"], 4, True, True)
    pval(f"IT2a {f} unstratified p", s["unstrat"]["hits"], True)
    exact(f"IT2a {f} share", share, s["share"], 3, True)
for f, logged in (("ch/sh", "habit of place"), ("o/qo", "undecided"), ("t/k", "habit of place")):
    add(f"IT2a {f} outcome", logged, it["outcomes"][f], "exact", it["outcomes"][f] == logged, True)
exact("IT2a mid-line words", "25726", it["midline"], 0, True)
exact("IT2a previous word unreadable", "40", it["prev_unreadable"], 0, True)
add("call", "supported", it["call"], "exact", it["call"] == "supported", True)

logged_gc = {"ch/sh": ("+0.0551", "+0.0561", "0.982"), "o/qo": ("+0.0392", "+0.0333", "1.176"),
             "t/k": ("+0.0402", "+0.0417", "0.963")}
for f, (sd, ud, share) in logged_gc.items():
    s = gc["score"][f]
    exact(f"GC2a {f} stratified D", sd, s["strat"]["d"], 4, False, True)
    pval(f"GC2a {f} stratified p", s["strat"]["hits"], False)
    exact(f"GC2a {f} unstratified D", ud, s["unstrat"]["d"], 4, False, True)
    pval(f"GC2a {f} unstratified p", s["unstrat"]["hits"], False)
    exact(f"GC2a {f} share", share, s["share"], 3, False)
for f, d in (("ch/sh", "+0.0567"), ("o/qo", "+0.0343"), ("t/k", "+0.0395")):
    exact(f"GC2a {f} T1607-style D", d, gc["t1607_d"][f], 4, False, True)
for f, n in (("ch/sh", 19), ("o/qo", 23), ("t/k", 25)):
    exact(f"GC2a {f} twin pairs (T1607)", str(n), len(gc["pairs"][f]), 0, False)

shares = {"y": "38.2 43.8 42.6", "n": "17.6 16.1 16.0", "l": "15.8 16.9 16.4",
          "r": "17.9 14.2 15.6", "s": "2.8 3.0 3.1", "m": "0.5 0.8 1.0", "o": "4.4 2.6 2.7",
          "other": "2.7 2.5 2.5"}
for e, logged in shares.items():
    for third, want, x in zip(("first", "middle", "last"), logged.split(), it["endings"][e]):
        exact(f"IT2a ending {e} {third} third (%)", want, 100 * x, 1, False)
for f, ds in it["ending_d"].items():
    for e in "ynlr":
        add(f"IT2a {f} D after {e}", "above 0", f"{ds[e]:+.4f}", "sign", ds[e] > 0, False)
misses = sorted(c["d"] for c in it["control"]["o/qo"]["planted"] if not c["pass"])
add("IT2a o/qo planted misses D", "+0.010 +0.016 +0.016", " ".join(f"{d:+.3f}" for d in misses),
    "not judged", True, False)
add("GC2a o/qo stratified null q99", "+0.0238", f"{gc['oqo_q99']:+.4f}", "not judged", True, False)

with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["value", "logged", "yours", "tolerance", "pass", "decides"])
    w.writerows(rows)
for r in rows:
    if r[4] == "no":
        print("FAIL", r)
print(len(rows), "rows,", sum(r[4] == "no" for r in rows), "fail")
