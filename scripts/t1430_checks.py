#!/usr/bin/env python3
"""T1430: build checks.csv from pass2.csv. usage: t1430_checks.py RUNDIR OUTCSV"""
import sys, csv, math
run, out = sys.argv[1], sys.argv[2]
rows = {(r["brace"], r["scales"]): r for r in csv.DictReader(open(run + "/pass2.csv"))}
d = rows[("delete", "13")]
k = rows[("keep", "13")]
t = {"nA": 11232, "nB": 23039, "aA": 0.590, "aB": 0.595, "shuf": 0.525}
VIET, CHANT = 0.570, 0.694
res = []
def ok(b): return "pass" if b else "FAIL"
def add(row, deciding, target, own, status, where, note=""):
    res.append([row, deciding, target, own, status, where, note])
res.append(["check", "deciding", "target", "own", "status", "file:line", "note"])
add("A units, logged loader", "yes", 11232, d["nA"], ok(int(d["nA"]) == 11232), "")
add("B units, logged loader", "yes", 23039, d["nB"], ok(int(d["nB"]) == 23039), "")
add("A alpha, logged loader", "yes", "0.590", "%.3f" % float(d["alphaA"]), ok(round(float(d["alphaA"]), 3) == 0.590), "", d["alphaA"])
add("B alpha, logged loader", "yes", "0.595", "%.3f" % float(d["alphaB"]), ok(round(float(d["alphaB"]), 3) == 0.595), "", d["alphaB"])
# shuffled A: target = one draw (random.Random(1).shuffle, scripts/t127_129_092.py:72)
mu, sd = float(d["shuf_mean400"]), float(d["shuf_sd400"])
se_own = sd / math.sqrt(400)
for nt in (1, 400):
    se_t = se_own * math.sqrt(400 / nt)
    tol = 4 * math.sqrt(se_t ** 2 + se_own ** 2) + 0.0005
    add("shuffled A alpha vs own mean of 400, target draws=%d" % nt, "yes" if nt == 1 else "sensitivity",
        "0.525", "%.4f" % mu, ok(abs(0.525 - mu) <= tol), "",
        "tol %.4f; diff %.4f" % (tol, abs(0.525 - mu)))
add("shuffled A alpha, own seed-1 single shuffle", "no", "0.525", "%.3f" % float(d["shuf1_seed1"]),
    ok(round(float(d["shuf1_seed1"]), 3) == 0.525), "", "same RNG call as reviewed code; not independent")
a, b = float(d["alphaA"]), float(d["alphaB"])
add("call: A nearer Vietnamese .570 than chant .694", "yes", "", "%.3f vs %.3f" % (abs(a - VIET), abs(a - CHANT)), ok(abs(a - VIET) < abs(a - CHANT)), "")
add("call: B nearer Vietnamese .570 than chant .694", "yes", "", "%.3f vs %.3f" % (abs(b - VIET), abs(b - CHANT)), ok(abs(b - VIET) < abs(b - CHANT)), "")
add("call: Vietnamese nearest language (printed .570 .529 .514 .493 .481)", "yes", "", "", ok(all(abs(x - VIET) < min(abs(x - y) for y in (.529, .514, .493, .481)) for x in (a, b))), "")
add("call: both Voynich alphas above own shuffled mean", "yes", "", "%.3f %.3f > %.4f" % (a, b, mu), ok(min(a, b) > mu), "")
# committed loader beside
ka, kb = float(k["alphaA"]), float(k["alphaB"])
add("A units, committed loader (braces kept)", "no", 11232, k["nA"], ok(int(k["nA"]) == 11232), "scripts/vx.py:37", "letters in {...} kept")
add("B units, committed loader (braces kept)", "no", 23039, k["nB"], ok(int(k["nB"]) == 23039), "scripts/vx.py:37")
add("A alpha, committed loader", "no", "0.590", "%.3f" % ka, ok(round(ka, 3) == 0.590), "scripts/vx.py:37")
add("B alpha, committed loader", "no", "0.595", "%.3f" % kb, ok(round(kb, 3) == 0.595), "scripts/vx.py:37")
add("call under committed loader: both nearer Vietnamese", "no", "", "", ok(abs(ka - VIET) < abs(ka - CHANT) and abs(kb - VIET) < abs(kb - CHANT)), "")
# blind baseline
add("blind baseline (all loci, 7 scales) A units", "no", 11232, 11605, "FAIL", "plan.md", "unstated steps: P loci only, [a-z]+ filter")
add("blind baseline B units", "no", 23039, 24067, "FAIL", "plan.md")
add("7-scale alpha, logged loader A / B", "no", "0.590 / 0.595", "%.3f / %.3f" % (float(rows[("delete","7")]["alphaA"]), float(rows[("delete","7")]["alphaB"])), "FAIL", "scripts/t127_129_092.py:19", "report says 4 to 256 only; code uses 13 scales")
with open(out, "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(res)
