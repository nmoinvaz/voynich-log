"""Compare T299's printed values with the recount and write checks.csv and effects.csv.
Usage: t1486_checks.py REPO"""
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1486_reviewed as R  # noqa: E402

OUT = HERE.parent / "results/t1486"
N = R.DRAWS
new = json.loads((OUT / "reviewed_keep.json").read_text())
old = json.loads((OUT / "reviewed_drop.json").read_text())
blind = {}
for line in (OUT / "blind_keep.txt").read_text().splitlines():
    part = line.split("\t")
    if part[0] == "row":
        blind[part[1]] = part[2:]
report = (HERE.parent / "results/t299.md").read_text()
rows = []


def add(name, target, recount, tolerance, deciding, passed, extra=""):
    rows.append([name, target, recount, tolerance, "yes" if deciding else "no",
                 "yes" if passed else "no", extra])


def exact(name, target, recount, deciding=True):
    add(name, target, recount, "exact", deciding, str(target) == str(recount))


def p_check(name, target, hits, deciding=True, extra="", digits=4, scale=1):
    """A permutation p (or a multiple of it) against the printed one."""
    value = scale * (hits + 1) / (N + 1)
    t = float(target)
    edge = lambda p: p <= 1 / (N + 1) + 5e-5 or p >= 1 - 5e-5
    if edge(t / scale) or edge(value / scale):
        their_hits = round(t / scale * (N + 1)) - 1
        bar = (their_hits + hits + 1) / (2 * N + 2)
        se = math.sqrt(bar * (1 - bar) / N)
        tol = 4 * scale * math.sqrt(2) * se
    else:
        a, b = t / scale, value / scale
        tol = 4 * scale * math.sqrt(a * (1 - a) / N + b * (1 - b) / N)
    tol += 0.5 * 10 ** -digits
    add(name, target, f"{value:.{digits}f}", f"{tol:.5f}", deciding, abs(t - value) <= tol, extra)


def slope_check(name, target, value, tol, deciding=True, digits=3, extra=""):
    shown = f"{value:+.{digits}f}"
    passed = shown == target if tol is None else abs(float(target) - value) <= tol
    add(name, target, shown, "exact" if tol is None else f"{tol:.4f}", deciding, passed, extra)


head = re.search(r"\((\d+) strata, (\d+) leaf pairs, (\d+) page pairs", report)
exact("strata", head[1], len(new["strata"]))
exact("leaf pairs", head[2], new["leaf_pairs"])
exact("page pairs", head[3], new["page_pairs"])
printed = re.search(r"nesting distances present\): (.*)", report)[1].strip().split("; ")
for item in printed:
    key, distances = item.split(": ")
    exact(f"stratum {key}", distances, str(new["strata"].get(key)))
exact("stratum list", " ".join(i.split(":")[0] for i in printed), " ".join(new["strata"]))

spread = {kind: statistics.stdev([new["rows"][f"Scribe seed {s}|{kind}"][0] for s in R.SEEDS]) for kind in R.ORDERS}
table = re.findall(r"^\| ((?:Voynich|Scribe)[^|]*?) \| (unknown|nesting order|binding order|sheets as units, shuffled)"
                   r" \| ([+-][\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", report, re.M)
for text, order, slope, high, low in table:
    name = f"{text}|{order}"
    value, _, _, up, down = new["rows"][name]
    label = f"{text}, {order}"
    note = f"blind pass {blind[text][0]}" if text in blind else ""
    if order == "unknown":
        slope_check(label + " slope", slope, value, None, extra=note)
    else:
        se = spread[order] / (math.sqrt(3) if "pooled" in text else 1)
        slope_check(label + " slope", slope, value, 4 * math.sqrt(2) * se + 0.0005,
                    extra="equal to the printed digit" if f"{value:+.3f}" == slope else "not equal")
    p_check(label + " p", high, up)
    p_check(label + " reverse p", low, down)

nest = all(new["rows"][f"Scribe seed {s}|nesting order"][1] < .05 for s in R.SEEDS)
two = {k: 2 * min(new["rows"][f"Scribe, 3 seeds pooled|{k}"][1:3]) for k in R.ORDERS[1:]}
null = all(v >= .05 for v in two.values())
exact("control: nest-order p < .05 in each seed", re.search(r"in each seed: (\w+)", report)[1], nest)
exact("control: binding and shuffled two-sided p >= .05", re.search(r"p >= \.05: (\w+)\)", report)[1], null)
binding = two["binding order"]
se = 2 * math.sqrt(binding / 2 * (1 - binding / 2) / N)
exact("control outcome", re.search(r"False\): (\w+)", report)[1], "PASS" if nest and null else "FAIL")
exact("call", "no verdict", "no verdict" if not (nest and null) else "a verdict")

# F301 and the issue's rounded numbers
p_check("F301 binding pooled two-sided p", "0.04", new["rows"]["Scribe, 3 seeds pooled|binding order"][3],
        digits=2, scale=2, extra=f"{(.05 - binding) / se:.1f} SE under the .05 gate")
kind = "binding order"
slope_check("F301 binding pooled slope", "+0.40", new["rows"][f"Scribe, 3 seeds pooled|{kind}"][0],
            4 * math.sqrt(2) * spread[kind] / math.sqrt(3) + 0.005, digits=2)
for name, target, key in (("Voynich", "+0.50", "Voynich|unknown"), ("Voynich B", "+0.59", "Voynich B only|unknown"),
                          ("Voynich A", "+0.13", "Voynich A only|unknown"), ("Voynich T299 row", "+0.500", "Voynich|unknown")):
    slope_check(f"F301 {name} slope", target, new["rows"][key][0], None, digits=len(target.split(".")[1]))
p_check("F301 Voynich p", "0.01", new["rows"]["Voynich|unknown"][3], digits=2)
p_check("F301 Voynich p (four digits)", "0.0103", new["rows"]["Voynich|unknown"][3])
for seed, target in zip(R.SEEDS, ("+2.47", "+1.04", "+1.13")):
    slope_check(f"F301 nest seed {seed} slope", target, new["rows"][f"Scribe seed {seed}|nesting order"][0],
                4 * math.sqrt(2) * spread["nesting order"] + 0.005, digits=2)
for kind, targets in (("binding order", ("+0.82", "+0.32", "+0.05")),
                      ("sheets as units, shuffled", ("-0.09", "+0.33", "-0.13"))):
    for seed, target in zip(R.SEEDS, targets):
        slope_check(f"F301 {kind} seed {seed} slope", target, new["rows"][f"Scribe seed {seed}|{kind}"][0],
                    4 * math.sqrt(2) * spread[kind] + 0.005, digits=2)
mine = new["rows"]["Voynich|unknown"][0]
nests = [new["rows"][f"Scribe seed {s}|nesting order"][0] for s in R.SEEDS]
binds = [new["rows"][f"Scribe seed {s}|binding order"][0] for s in R.SEEDS]
exact("F301 Voynich below every nest-order seed", True, mine < min(nests), False)
exact("F301 Voynich inside binding-order range", True, min(binds) <= mine <= max(binds), False)

# seriation, not deciding
for line in re.findall(r"^\| (Voynich|Scribe seed \d+)[^|]*\| (\d+) \| (\d+) \| (\d+) \| ([\d-]+) \|$", report, re.M):
    got = new["seriation"][line[0]]
    for column, target in zip(("nesting order", "Table 14", "Table 15", "smoothest"), line[1:]):
        exact(f"seriation {line[0]}, {column}", target, got[column], False)

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T299", "recount", "tolerance", "deciding", "pass", "note"])
    w.writerows(rows)


def voynich(repo, **options):
    words, info, order, _ = R.load(repo, "keep", **options)
    lay = R.layout(words, info, order)
    strata = R.build_strata(lay)
    groups, _ = R.distances(words, lay, strata)
    result = R.test(list(groups.values()))
    return (f"slope {result[0]:+.3f} p {result[1]:.4f}; strata {len(strata)}, leaf pairs "
            f"{sum(map(len, strata.values()))}, page pairs {sum(len(p) for v in strata.values() for _, p in v)}")


repo = Path(sys.argv[1]).expanduser().resolve()
base = voynich(repo)
effects = [
    ["reviewed convention", base],
    ["every locus, not paragraph text only", voynich(repo, all_loci=True)],
    ["foldout panels as separate pages", voynich(repo, panels=True)],
    ["letters in braces deleted", f"slope {old['rows']['Voynich|unknown'][0]:+.3f} p {old['rows']['Voynich|unknown'][1]:.4f}"],
    ["blind pass (letter chi-square D, every locus)", f"slope {blind['Voynich'][0]} p {blind['Voynich'][1]}"],
    ["permutation seed 1 instead of 5", f"p {new['seed1']['Voynich|unknown'][1]:.4f}; binding pooled two-sided p "
     f"{2 * new['seed1']['Scribe, 3 seeds pooled|binding order'][1]:.4f}"],
    ["pooled row from D averaged over seeds, not stacked",
     "; ".join(f"{k}: slope {v[0]:+.3f} p {v[1]:.4f}" for k, v in new["pooled_by_mean_D"].items())],
]
with open(OUT / "effects.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["variant", "effect"])
    w.writerows(effects)

failed = [r for r in rows if r[5] == "no"]
print(len(rows), "rows;", sum(r[4] == "yes" for r in rows), "deciding;", len(failed), "failing")
for r in failed:
    print("FAIL", r)
