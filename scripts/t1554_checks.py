"""T1554: compare every number in the T289 report and F291 with the recount.
Usage: t1554_checks.py RESULTS_DIR"""
import csv, json, math, re, statistics, sys
from pathlib import Path

D = Path(sys.argv[1])
REPORT = (D.parent / "t289.md").read_text().splitlines()
load = lambda name: json.loads((D / name).read_text())
REV = [load(f"reviewed_h{k}.json") for k in range(5)]
BLIND = [load(f"blind_h{k}.json") for k in range(5)]
JS = (0.0, 0.02, 0.04, 0.08); TEST = (21, 22, 23)


def runs(res):
    return {(r["J"], r["seed"]): r for r in res["runs"]}


def table(line):
    c = [x.strip() for x in line.strip("|").split("|")]
    return {"style": c[1], "share": c[2].rstrip("%"), "gm": c[3].split(" / "), "cv": c[4:13], "rise": c[13]}


COLS = [("page style", lambda d: d["style"], lambda t: t["style"], 2), ("share > 2 (%)", lambda d: 100 * d["share"], lambda t: t["share"], 0),
        *[(f"median {n}", lambda d, i=i: d["gm"][i], lambda t, i=i: t["gm"][i], 1) for i, n in enumerate(("glyph", "start", "end", "word"))],
        *[(f"D {s}", lambda d, s=s: d["cv"][str(s)], lambda t, i=i: t["cv"][i], 2) for i, s in enumerate((24, 48, 96, 192, 384, 768, 1536, 3072, 6144))],
        ("rise", lambda d: d["rise"], lambda t: t["rise"], 2)]

drift_lines = {}
split_lines = {}
for line in REPORT:
    if m := re.match(r"\| (test )?seed (\d+), J ([\d.]+) ", line):
        drift_lines[float(m[3]), int(m[2])] = table(line)
    if line.startswith("| Voynich B (ZL"):
        voy_t = table(line)
    if m := re.match(r"\| (0\.\d+) \| (\d+)(?: \(([^)]*)\))? \| ([^|]*) \| ([\d.]+)% \|", line):
        split_lines[float(m[1])] = (int(m[2]), set((m[3] or "").split(", ")) - {""}, set(m[4].strip().split(", ")) - {"-"}, float(m[5]))
voy_split = float(re.search(r"\| Voynich B \| - \| - \| ([\d.]+)% \|", "\n".join(REPORT))[1])
test_line = next(l for l in REPORT if l.startswith("- Test seeds"))
m = re.search(r"misses (\d+), (\d+), (\d+) \(mean ([\d.]+); ([^)]*)\); drift bars held: page style (\d)/3, rise (\d)/3, curve (\d)/3; hapax splits ([\d.]+)%, ([\d.]+)%, ([\d.]+)%", test_line)
test_misses = [int(m[i]) for i in (1, 2, 3)]; test_mean = float(m[4]); test_names = set(m[5].split(", "))
bars = {"page style": int(m[6]), "rise": int(m[7]), "curve": int(m[8])}; test_splits = [float(m[i]) for i in (9, 10, 11)]
assert len(drift_lines) == 7 and len(split_lines) == 4

sd = statistics.stdev
rows = []


def add(name, target, values, tol, deciding, ok=None, blind="", blind_ok="", blind_tol=None):
    """values: the recount over hash seeds 0 to 4."""
    shown = sorted(set(values), key=str)
    own = shown[0] if len(shown) == 1 else " / ".join(map(str, shown))
    ok = all(ok) if isinstance(ok, list) else ok
    rows.append([name, target, own, tol, "yes" if deciding else "no", "pass" if ok else "FAIL", blind, blind_ok, tol if blind_tol is None and blind_ok else blind_tol or ""])


def drawn(name, target, get, digits, sd_t, sd_o, deciding, n=1):
    """get(runs) -> value; sd_t and sd_o are functions of runs."""
    half = .5 * 10 ** -digits
    def one(res):
        R = runs(res); x = get(R); tol = 4 * math.hypot(sd_t(R) / math.sqrt(n), sd_o(R) / math.sqrt(n)) + half
        return x, tol, abs(float(target) - x) <= tol + 1e-9
    a = [one(r) for r in REV]; b = [one(r) for r in BLIND]
    fmt = lambda x: round(x, digits + 2)
    add(name, target, [fmt(x) for x, _, _ in a], round(a[0][1], 4), deciding, [o for _, _, o in a],
        " / ".join(map(str, sorted({fmt(x) for x, _, _ in b}))), "pass" if all(o for _, _, o in b) else "FAIL", round(b[0][1], 4))


def spread(J, get, target_test=None):
    """(SD_t, SD_o): at J = 0 the report's three test seeds give SD_t."""
    own = lambda R: sd([get(R[J, s]) for s in TEST])
    return ((lambda R: sd(target_test)) if J == 0 else own), own


# control: the Voynich B row, exact at the printed precision
for name, get, tget, digits in COLS:
    t = tget(voy_t)
    a = [f"{get(r['voynich']['drift']):.{digits}f}" for r in REV]; b = f"{get(BLIND[0]['voynich']['drift']):.{digits}f}"
    add(f"Voynich B, {name}", t, a, "exact", True, [float(x) == float(t) for x in a], b, "pass" if float(b) == float(t) else "FAIL")
a = [f"{100 * r['voynich']['split']:.1f}" for r in REV]; b = f"{100 * BLIND[0]['voynich']['split']:.1f}"
add("Voynich B, hapax split (%)", voy_split, a, "exact", True, [float(x) == voy_split for x in a], b, "pass" if float(b) == voy_split else "FAIL")

# generated drift table
for (J, seed), t in drift_lines.items():
    for name, get, tget, digits in COLS:
        g = lambda r, get=get: get(r["drift"])
        st, so = spread(J, g, [float(tget(drift_lines[0.0, s])) for s in TEST])
        drawn(f"seed {seed}, J {J}, {name}", tget(t), lambda R, g=g, k=(J, seed): g(R[k]), digits, st, so, False)

miss = lambda r: len(r["misses"])
split = lambda r: 100 * r["split"]
for J in JS:
    n, names, dm, sp = split_lines[J]
    drawn(f"seed 1, J {J}, S79 misses", n, lambda R, J=J: miss(R[J, 1]), 0, *spread(J, miss, test_misses), True)
    drawn(f"seed 1, J {J}, hapax split (%)", sp, lambda R, J=J: split(R[J, 1]), 1, *spread(J, split, test_splits), True)
    for label, target, key in (("miss names", names, "misses"), ("drift misses", dm, "drift_misses")):
        a = [" ".join(sorted(runs(r)[J, 1][key])) or "-" for r in REV]; b = " ".join(sorted(runs(BLIND[0])[J, 1][key])) or "-"
        t = " ".join(sorted(target)) or "-"
        add(f"seed 1, J {J}, {label}", t, a, "same set", False, [x == t for x in a], b, "pass" if b == t else "FAIL")
for i, s in enumerate(TEST):
    drawn(f"test seed {s}, S79 misses", test_misses[i], lambda R, s=s: miss(R[0.0, s]), 0, *spread(0.0, miss, test_misses), True)
    drawn(f"test seed {s}, hapax split (%)", test_splits[i], lambda R, s=s: split(R[0.0, s]), 1, *spread(0.0, split, test_splits), True)
drawn("test mean S79 misses", test_mean, lambda R: statistics.mean(miss(R[0.0, s]) for s in TEST), 1, *spread(0.0, miss, test_misses), True, n=3)
union = lambda res: " ".join(sorted({k for s in TEST for k in runs(res)[0.0, s]["misses"]}))
t = " ".join(sorted(test_names))
add("test miss names (union)", t, [union(r) for r in REV], "same set", False, [union(r) == t for r in REV], union(BLIND[0]), "pass" if union(BLIND[0]) == t else "FAIL")


def held(res, bar):
    return sum(bar not in runs(res)[0.0, s]["drift_misses"] for s in TEST)


def share_ok(ht, ho, n=3):
    pt, po = ht / n, ho / n
    if pt in (0, 1) or po in (0, 1):
        p = (ht + ho + 1) / (2 * n + 2); se = math.sqrt(p * (1 - p) / n); a = b = se
    else:
        a, b = math.sqrt(pt * (1 - pt) / n), math.sqrt(po * (1 - po) / n)
    tol = 4 * math.hypot(a, b) + .5 / n
    return tol, abs(pt - po) <= tol


for bar, h in bars.items():
    a = [held(r, bar) for r in REV]; b = held(BLIND[0], bar)
    add(f"test seeds holding the {bar} bar (of 3)", h, a, f"share +-{share_ok(h, a[0])[0]:.2f}", False, [share_ok(h, x)[1] for x in a], b, "pass" if share_ok(h, b)[1] else "FAIL")


def best(res):
    R = runs(res); v = res["voynich"]["drift"]

    def score(J):
        r = R[J, 1]; d = r["drift"]
        tie = r["dist"]
        if "tie" in r:  # reviewed convention adds the drift distance
            tie = r["tie"]
        return len(r["misses"]) + len(r["drift_misses"]), tie
    return min(JS, key=score)


def call(res):
    R = runs(res); J = best(res); sm = statistics.mean(miss(R[J, s]) for s in TEST)
    drift = all(sum(k not in R[J, s]["drift_misses"] for s in TEST) >= 2 for k in bars)
    return "supported" if drift and sm <= 2 else "partial" if drift and sm < 5 else "not supported"


add("chosen J", 0.0, [best(r) for r in REV], "exact", True, [best(r) == 0 for r in REV], best(BLIND[0]), "pass" if all(best(r) == 0 for r in BLIND) else "FAIL")
add("call", "not supported", [call(r) for r in REV], "exact", True, [call(r) == "not supported" for r in REV], call(BLIND[0]), "pass" if all(call(r) == "not supported" for r in BLIND) else "FAIL")

# numbers only F291 states
r0 = runs(REV[0])
for name, target, x, digits in (("F291, hapax share at J 0, seed 1 (%)", 35, split(r0[0.0, 1]), 0), ("F291, Voynich B hapax share (%)", 41, 100 * REV[0]["voynich"]["split"], 0)):
    add(name, target, [round(x, digits)], "rounds to", False, round(x, digits) == target)
log = (D / "t252_rerun.log").read_text()
got = {k: float(v) for k, v in re.findall(r"\| (German window hybrid \([AB]\)|Latin \([AB] size\)|Voynich [AB]) \| [\d,]+ \| ([\d.]+)% \|", log)}
for name, target, keys in (("F291, T250 cipher model share (%)", "5-9", ("German window hybrid (A)", "German window hybrid (B)")), ("F291, Latin share (%)", "1-2", ("Latin (A size)", "Latin (B size)"))):
    lo, hi = map(int, target.split("-")); x = [got[k] for k in keys]
    add(name, target, [" - ".join(map(str, x))], "rounds to the range ends", False, [round(min(x)), round(max(x))] == [lo, hi])

with open(D / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T289", "recount", "tolerance", "deciding", "pass", "blind_recount", "blind_pass", "blind_tolerance"]); w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
print(f"rows {len(rows)}, deciding {len(dec)}")
for label, i in (("reviewed convention", 5), ("blind pass", 7)):
    have = [r for r in rows if r[i]]
    print(f"{label}: {sum(r[i] == 'FAIL' for r in have)} of {len(have)} fail, {sum(r[i] == 'FAIL' and r[4] == 'yes' for r in have)} deciding")
    for r in have:
        if r[i] == "FAIL":
            print("  ", "deciding" if r[4] == "yes" else "other   ", r[0], "| T289", r[1], "| recount", r[2] if i == 5 else r[6])
