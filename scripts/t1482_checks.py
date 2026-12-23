"""Compare each reported number with the independent reconstruction."""
import csv
import math
import re
import sys
from collections import defaultdict
from itertools import zip_longest
from pathlib import Path
from statistics import stdev

N = 10000
KINDS = ("nest", "binding", "shuffle")
SEEDS = range(21, 26)


def read(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def half(digits):
    return .5 * 10**-digits


def tail_margin(print_p, hits):
    expected = min(N, max(0, round(float(print_p)*(N+1))-1))
    a, b = (expected+1)/(N+1), (hits+1)/(N+1)
    if min(expected, hits) == 0 or max(expected, hits) == N:
        a = b = (expected+hits+1)/(2*N+2)
    return 4*math.sqrt((a*(1-a)+b*(1-b))/N)


def audit(out):
    plan = (out/"plan.md").read_text().splitlines()
    scores = {r["name"]: r for r in read(out/"keep_scores.csv")}
    paths = {r["name"]: r for r in read(out/"keep_paths.csv")}
    pairs = read(out/"keep_pairs.csv")
    checks = []

    def exact(name, target, result, decides=True):
        checks.append((name, target, result, 0, int(decides), int(str(target) == str(result))))

    groups = defaultdict(list)
    for r in pairs:
        groups[r["stratum"]].append(int(r["distance"]))
    exact("strata", 11, len(groups))
    exact("leaf_pairs", 45, len(pairs))
    exact("page_pairs", 174, sum(len(r["pages"].split()) for r in pairs))
    keys = sorted(groups)
    for i, (key, seq) in enumerate(re.findall(r"\| (\w\w\d) \| \[([0-9, ]+)\]", "\n".join(plan))):
        exact("key."+str(i+1), key, keys[i] if i < len(keys) else "")
        expected = list(map(int, seq.split(", ")))
        for j, (a,b) in enumerate(zip_longest(expected, sorted(groups[key])), 1):
            exact(key+".distance."+str(j), a, b)

    table = [line.strip("|").strip().split(" | ") for line in plan
             if line.startswith(("| Voynich", "| Scribe")) and line.count("|") == 6]
    if len(table) != 32:
        raise SystemExit("Incomplete fixed tables")
    names = ["all", "langA", "langB", "A", "B", "C", "M", "T"]
    names += [k+str(i) for i in [*SEEDS,5] for k in KINDS]
    target = {k: dict(zip(["slope","p","reverse"], row[2:]))
              for k,row in zip(names, table[:26])}

    def arm(k, source):
        return [float(source[k+str(i)]["slope"]) for i in SEEDS]

    def measure(label, key, field, printed=None):
        nominal = target[key][field]
        goal = printed or nominal
        places = len(goal.split(".")[1])
        tol = half(places)
        if field == "slope":
            value = float(scores[key][field])
            kind = key.rstrip("0123456789")
            if kind in KINDS:
                scale = math.sqrt(len(SEEDS)) if key == kind+"5" else 1
                tol += 4*math.hypot(stdev(arm(kind, scores)), stdev(arm(kind, target)))/scale
        else:
            hits = int(scores[key]["upper" if field == "p" else "lower"])
            value = (hits+1)/(N+1)
            tol += tail_margin(nominal, hits)
        checks.append((label, goal, format(value, ".11f"), format(tol, ".11f"), 1,
                       int(abs(value-float(goal)) <= tol)))

    for line, key in enumerate(names, 7):
        for f in ("slope","p","reverse"):
            measure(key+"."+f, key, f)
        if 15 <= line <= 29:
            exact(key+".seed", table[line-7][0].split()[-1], scores[key]["name"][-2:])
        elif line >= 30:
            exact(key+".label.line"+str(line), table[line-7][0].split()[1], len(SEEDS), False)

    nest = [float(scores["nest"+str(i)]["p"]) for i in SEEDS]
    negatives = [2*min(float(scores[k+"5"][f]) for f in ("p","reverse")) for k in KINDS[1:]]
    pos = sum(x < .05 for x in nest) >= 4
    neg = all(x >= .05 for x in negatives)
    exact("gate.nesting", True, pos)
    exact("gate.binding", True, negatives[0] >= .05)
    exact("gate.shuffle", True, negatives[1] >= .05)
    exact("gate.negatives", True, neg)
    exact("gate.controls", True, pos and neg)
    measure("line35.slope", "all", "slope")
    measure("line35.p", "all", "p")
    v = scores["all"]
    call = ("no verdict" if not (pos and neg) else "supported" if float(v["p"]) < .05
            else "reversed" if float(v["reverse"]) < .05 else "not supported")
    exact("line35.call", "not supported", call)
    prior_seen = "T299 Voynich slope was seen" in (out.parent/"t300.md").read_text()
    exact("F302.status", "exploratory", "exploratory" if prior_seen else "unknown")
    exact("F302.controls", "PASS", "PASS" if pos and neg else "FAIL")
    for k, f, goal in [("all","slope","1.69"), ("all","p","0.10"), ("langA","slope","2.92"),
                       ("langB","slope","1.39"), ("all","slope","1.689"), ("all","p","0.1023"),
                       ("binding5","slope","0.46"), ("shuffle5","slope","-1.02")]:
        measure("F302."+k+"."+f+"."+goal, k, f, goal)
    for i, goal in zip(SEEDS, ["12.0","6.7","9.5","12.3","6.5"]):
        measure("F302.nest"+str(i), "nest"+str(i), "slope", goal)
    for k, a, b in [("nest","6.5","12.3"), ("binding","-2.7","3.6"), ("shuffle","-6.0","3.3")]:
        values = arm(k, scores)
        for fun, printed in [(min,a),(max,b)]:
            key = k+str(21+values.index(fun(values)))
            measure("F302."+k+"."+fun.__name__, key, "slope", printed)
    exact("F302.nest.p_at_most_.0025", True, max(nest) <= .0025)
    exact("F302.nest.hits", 5, sum(p <= .0025 for p in nest))
    exact("F302.nest.seeds", 5, len(nest))
    exact("F302.below_nest", True, float(v["slope"]) < min(arm("nest",scores)))
    binding = arm("binding",scores)
    exact("F302.inside_binding", True, min(binding) <= float(v["slope"]) <= max(binding))

    exact("M.sheets", 5, paths["all"]["sheets"], False)
    exact("M.paths", 60, paths["all"]["paths"], False)
    for key, row in zip(["all"]+["nest"+str(i) for i in SEEDS], table[26:]):
        for field, goal in zip(("nest","table14","table15","best"), row[1:]):
            value = paths[key][field]
            if field == "best" and value[::-1] == goal:
                value = goal
            exact("M."+key+"."+field, goal, value, False)
    for f, goal in [("nest",23),("table14",32),("table15",4),("paths",60)]:
        exact("F302.M."+f, goal, paths["all"][f], False)
    ranks = [int(paths["nest"+str(i)]["nest"]) for i in SEEDS]
    exact("F302.M.min", 1, min(ranks), False)
    exact("F302.M.max", 5, max(ranks), False)
    if len(set(r[0] for r in checks)) != len(checks):
        raise SystemExit("Duplicate value")
    with (out/"checks.csv").open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["name","target","recount","tolerance","deciding","pass"])
        w.writerows(checks)
    exact_print = sum(round(float(scores[k][f]), len(goal.split(".")[1])) == float(goal)
                      for k in names for f, goal in target[k].items())
    print("printed score matches", exact_print, "of", len(names)*3)
    print("checks", len(checks), "deciding", sum(r[4] for r in checks))
    print("failures", [r[0] for r in checks if not r[-1]])
    if any(r[4] and not r[-1] for r in checks):
        raise SystemExit("Deciding mismatch")


def toy(mutate):
    if not math.isclose(tail_margin("0.5000", 5000), 4*math.sqrt(.5*(1-1/(N+1)**2)/N)):
        raise SystemExit("interior")
    pooled = 1/(2*N+2)
    margin = 4*math.sqrt(2*pooled*(1-pooled)/N)
    if not math.isclose(tail_margin("0.0001", 0), margin if not mutate else 0):
        raise SystemExit("boundary")
    if not math.isclose(half(4), .00005):
        raise SystemExit("rounding")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        toy(sys.argv[1] == "--mutate")
    else:
        audit(Path(sys.argv[1]))
