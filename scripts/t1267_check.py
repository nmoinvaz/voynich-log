"""Compare T658's and F740's figures with the recount.

Usage: t1267_check.py REPO DL_DIR COUNTS_DIR CHECKS_CSV
"""
import collections
import csv
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1267_lib as lib


def read_csv(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, name, theirs, ours, deciding, source, tolerance="exact", passed=None):
        if passed is None:
            passed = str(theirs) == str(ours)
        self.rows.append([name, theirs, ours, tolerance, "yes" if deciding else "no",
                          "yes" if passed else "no", source])


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def sections(path):
    name, out = "", collections.defaultdict(list)
    for number, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith("## "):
            name = line[3:].strip()
        else:
            out[name].append((number, line.rstrip("\n")))
    return out


def table(lines):
    rows = [(n, cells(t)) for n, t in lines if t.startswith("|") and not t.startswith("| ---")]
    return [(n, dict(zip(rows[0][1], r))) for n, r in rows[1:]]


def binomial_tail(q, n=20, low=16):
    return sum(math.comb(n, k) * q ** k * (1 - q) ** (n - k) for k in range(low, n + 1))


def aggregate(check, joint):
    """Draw-based values of the joint controls, on the 20-trial scale."""
    stats = {
        "all three recovered of 20": (20, lambda r: r["recovered"] == 3, True, True),
        "unplanted layouts with no call of 20": (19, lambda r: r["null_calls"] == 0, True, True),
        "additional calls in 20 trials": (28, lambda r: r["extra"], True, False),
        "additional calls after displacement": (4, lambda r: r["remaining"], True, False),
        "additional calls per trial": (1.40, lambda r: r["extra"] / 20, True, False),
        "additional per trial after displacement": (0.20, lambda r: r["remaining"] / 20, True,
                                                    False),
        "displaced additional calls": (24, lambda r: r["displaced"], False, False),
        "shared row or column deficits": (25, lambda r: r["shared_deficits"], False, False),
    }
    rng = random.Random(1267)
    picks = [[rng.randrange(len(joint)) for _ in range(20)] for _ in range(2000)]
    out = {}
    for name, (theirs, value, deciding, proportion) in stats.items():
        values = [value(r) for r in joint]
        sums = [sum(values[i] for i in pick) for pick in picks]
        mean = 20 * sum(values) / len(values)
        sd = math.sqrt(sum((s - sum(sums) / len(sums)) ** 2 for s in sums) / len(sums))
        if proportion:
            q = (sum(values) + 1) / (len(values) + 2)
            sd = max(sd, math.sqrt(20 * q * (1 - q)))
        limit = 3 * sd * math.sqrt(1 + 20 / len(joint))
        check.add(name, theirs, "%.4g" % mean, deciding, "results/t658/tables.md",
                  "+-%.4g" % limit, abs(theirs - mean) <= limit + 1e-9)
        out[name] = mean
    return out


def main(repo, dl, counts_dir, output):
    check = Checks()
    old = os.path.join(repo, "results/t658")
    count_rows = read_csv(os.path.join(counts_dir, "counts.csv"))
    ours = {(r["reading"], r["above"], r["below"]): r for r in count_rows}
    single = {(r["above"], r["below"]): r for r in read_csv(os.path.join(counts_dir, "single.csv"))}
    joint = [{k: int(v) for k, v in r.items() if k != "pairs" and k != "targets"}
             for r in read_csv(os.path.join(counts_dir, "joint.csv"))]
    pairs = [(r["above"], r["below"]) for r in count_rows if r["reading"] == "ZL3b"]
    parts = sections(os.path.join(old, "tables.md"))

    listed = []
    for number, line in enumerate(open(os.path.join(old, "plan.md"), encoding="utf-8"), 1):
        row = cells(line) if line.startswith("|") else []
        if len(row) == 3 and re.match(r"[\d.]+$", row[2]):
            pair = (row[0], row[1])
            listed.append(pair)
            check.add("plan mean %s->%s" % pair, row[2],
                      ours.get(("ZL3b",) + pair, {}).get("expected"), True,
                      "results/t658/plan.md:%d" % number)
    check.add("testable pairs", len(listed), len(pairs), True, "results/t658/plan.md")
    check.add("testable pair set", "plan list", "same" if set(listed) == set(pairs) else "differs",
              True, "results/t658/plan.md", passed=set(listed) == set(pairs))

    for number, row in table(parts["Reference controls"]):
        for column, pair in (("Forward", ("q", "ch")), ("Reverse", ("ch", "q"))):
            check.add("reference %s %s" % (row["Reading"], column), row[column],
                      ours[(row["Reading"],) + pair]["observed"], True,
                      "results/t658/tables.md:%d" % number)

    names = {"Observed": "observed", "Expected": "expected", "Ratio": "ratio", "Upper": "upper",
             "Lower": "lower", "Two-sided": "two_sided", "BH-p": "bh_p", "Pass": "pass",
             "Orientation-upper": "orientation_upper", "Displaced-by": "displaced_by"}
    for reading in ("ZL3b", "GC2a", "IT2a"):
        rows = table(parts[reading])
        check.add("%s table rows" % reading, len(rows), len(pairs), True, "results/t658/tables.md")
        for number, row in rows:
            key = (reading, row["Above"], row["Below"])
            for theirs, mine in names.items():
                value = "" if row[theirs] == "—" else row[theirs].replace("→", "->")
                check.add("%s %s->%s %s" % (key + (theirs,)), value,
                          ours.get(key, {}).get(mine), True, "results/t658/tables.md:%d" % number)

    def calls(reading, filtered):
        return {(r["above"], r["below"]): int(r["observed"]) > float(r["expected"])
                for r in count_rows if r["reading"] == reading and r["pass"] == "yes"
                and not (filtered and r["displaced_by"])}

    def replicated(filtered):
        zl, gc = calls("ZL3b", filtered), calls("GC2a", filtered)
        return [p for p in pairs if p in zl and p in gc and zl[p] == gc[p]]

    seven, ten = replicated(True), replicated(False)
    it = calls("IT2a", True)
    check.add("replications", 7, len(seven), True, "results/t658/tables.md")
    check.add("same direction before the filter", 10, len(ten), True, "results/t658/tables.md")
    claimed = "y>o y>d o>q d>q s>q q>ch q>sh"
    check.add("excess set", " ".join(sorted(claimed.split())),
              " ".join(sorted("%s>%s" % p for p in seven)), True, "findings.csv:741")
    check.add("excess set all in IT2a", "yes",
              "yes" if all(it.get(p) for p in seven) else "no", True, "results/t658/README.md")
    check.add("deficits dropped by the filter", "q>t s>ch y>q",
              " ".join(sorted("%s>%s" % p for p in ten if p not in seven)), True,
              "findings.csv:741")
    check.add("T586 four pairs in set", "yes", "yes" if {("o", "q"), ("q", "ch"), ("q", "sh"),
              ("d", "q")} <= set(seven) else "no", True, "findings.csv:741")

    for number, row in table(parts["Replications"]):
        pair = (row["Above"], row["Below"])
        source = "results/t658/tables.md:%d" % number
        for short, reading in (("ZL", "ZL3b"), ("GC", "GC2a"), ("IT", "IT2a")):
            mine = ours[(reading,) + pair]
            check.add("replication %s->%s %s-O" % (pair + (short,)), row[short + "-O"],
                      mine["observed"], True, source)
            check.add("replication %s->%s %s-E" % (pair + (short,)), row[short + "-E"],
                      "%.3f" % float(mine["expected"]), True, source)
            check.add("replication %s->%s %s-BH" % (pair + (short,)), row[short + "-BH"],
                      "%.6g" % float(mine["bh_p"]), True, source)
        hits = int(single[pair]["detected"]) / int(single[pair]["draws"])
        q = (int(single[pair]["detected"]) + 1) / (int(single[pair]["draws"]) + 2)
        limit = 3 * math.sqrt(20 * q * (1 - q) * 1.1)
        check.add("replication %s->%s power hits" % pair, row["Power-hits"], "%.4g" % (20 * hits),
                  False, source, "+-%.4g" % limit,
                  abs(int(row["Power-hits"]) - 20 * hits) <= limit)

    for number, row in table(parts["ZL single-pair controls"]):
        pair = tuple(row["Pair"].split("→"))
        mine, source = single[pair], "results/t658/tables.md:%d" % number
        for theirs, key in (("Mean", "mean"), ("Target", "target"), ("Maximum", "maximum"),
                            ("Feasible", "feasible")):
            check.add("single %s %s" % (row["Pair"], theirs), row[theirs], mine[key], True, source)
        k, n = int(mine["detected"]), int(mine["draws"])
        q = (k + 1) / (n + 2)
        limit = 3 * math.sqrt(20 * q * (1 - q) * 1.1)
        check.add("single %s detected of 20" % row["Pair"], row["Detected"], "%.4g" % (20 * k / n),
                  False, source, "+-%.4g" % limit, abs(int(row["Detected"]) - 20 * k / n) <= limit)
    infeasible = sum(r["feasible"] == "False" for r in single.values())
    check.add("pairs that cannot reach their target", 14, infeasible, True,
              "results/t658/README.md")
    chance = [binomial_tail((int(r["detected"]) + 1) / (int(r["draws"]) + 2))
              if int(r["detected"]) else 0.0 for r in single.values()]
    mean, limit = sum(chance), 3 * math.sqrt(sum(p * (1 - p) for p in chance))
    check.add("pairs detected 16 of 20 or more", 51, "%.4g" % mean, True,
              "results/t658/tables.md", "+-%.4g" % limit, abs(51 - mean) <= limit + 1e-9)

    means = {p: float(ours[("ZL3b",) + p]["expected"]) for p in pairs}
    pool = sum(int(single[p]["maximum"]) >= int(means[p] + 0.5) + 26 for p in pairs)
    check.add("triple candidate pool", 56, pool, False, "results/t658/tables.md")
    for number, row in table(parts["Joint controls on ZL"]):
        listed_pairs = [tuple(p.split("→")) for p in row["Pairs"].split(", ")]
        check.add("trial %s targets" % row["Trial"], row["Targets"],
                  ", ".join(str(int(means[p] + 0.5) + 26) for p in listed_pairs), False,
                  "results/t658/tables.md:%d" % number)
    paras = lib.reviewed_paragraphs(
        os.path.join(dl, "ivtff"), "ZL3b",
        os.path.join(repo, "results/t442/t442b_tables.json"))
    planted = {row["Trial"]: [tuple(p.split("→")) for p in row["Pairs"].split(", ")]
               for _, row in table(parts["Joint controls on ZL"])}
    dists, shortages, gone = {}, 0, 0
    for number, row in table(parts["Audit with amendment"]):
        pair, k = tuple(row["Pair"].split("→")), int(row["Count"])
        name = "audit trial %s %s " % (row["Trial"], row["Pair"])
        source = "results/t658/tables.md:%d" % number
        if pair not in dists:
            dists[pair] = lib.forward_distribution(paras, *pair)
        shared = any(pair[0] == a or pair[1] == b for a, b in planted[row["Trial"]])
        check.add(name + "mean", row["Mean"], "%.3f" % means[pair], True, source)
        check.add(name + "raw p", row["Raw-p"], "%.6g" % lib.tails(dists[pair], k)[2], True, source)
        check.add(name + "direction", row["Direction"],
                  "excess" if k > means[pair] else "shortage", True, source)
        check.add(name + "shares a row or column", row["Shared-with-plant"],
                  "yes" if shared else "no", True, source)
        shortages += shared and k < means[pair]
        gone += row["Displaced-by"] != "—"
    check.add("F740 extra calls of 28 displaced by the plant", 25, gone, False, "findings.csv:741")
    check.add("README shortages sharing a row or column", 25, shortages, False,
              "results/t658/README.md")
    original = sections(os.path.join(old, "controls.md"))
    title = "ZL single-pair controls"
    check.add("controls.md single-pair table equals tables.md", "same",
              "same" if [r for _, r in table(original[title])] == [r for _, r in table(parts[title])]
              else "differs", True, "results/t658/controls.md")
    audit = [[r[c] for c in ("Trial", "Pair", "Count")]
             for _, r in table(parts["Audit with amendment"])]
    extras = [[r[c] for c in ("Trial", "Pair", "Count")]
              for _, r in table(original["Extra calls in planted trials, post hoc"])]
    check.add("controls.md extra calls equal the audit's", "same",
              "same" if audit == extras else "differs", True, "results/t658/controls.md")
    aggregate(check, joint)

    ratios = {(r, p): float(ours[(r,) + p]["observed"]) / float(ours[(r,) + p]["expected"])
              for r in ("ZL3b", "GC2a", "IT2a") for p in seven}
    for pair, text in (("yo", "1.27"), ("yd", "1.28"), ("oq", "1.39"), ("dq", "1.36"),
                       ("sq", "1.26"), ("qc", "1.70"), ("qh", "1.64")):
        full = {"yo": ("y", "o"), "yd": ("y", "d"), "oq": ("o", "q"), "dq": ("d", "q"),
                "sq": ("s", "q"), "qc": ("q", "ch"), "qh": ("q", "sh")}[pair]
        check.add("F740 ratio %s>%s" % full, text, "%.2f" % ratios[("ZL3b", full)], False,
                  "findings.csv:741")
    for label, readings, text in (("GC2a ratio range", ("GC2a",), "1.25-1.60"),
                                  ("IT2a ratio range", ("IT2a",), "1.29-1.73")):
        values = [ratios[(r, p)] for r in readings for p in seven]
        mine = "%.2f-%.2f" % (min(values), max(values))
        check.add("F740 " + label, text, mine, False, "findings.csv:741")
    for number, line in enumerate(open(os.path.join(old, "README.md"), encoding="utf-8"), 1):
        row = cells(line) if line.startswith("|") else []
        if len(row) == 5 and re.match(r"\d\.\d{3}$", row[2]):
            for column, reading in enumerate(("ZL3b", "GC2a", "IT2a"), 2):
                check.add("README ratio %s>%s %s" % (row[0], row[1], reading), row[column],
                          "%.3f" % ratios[(reading, (row[0], row[1]))], False,
                          "results/t658/README.md:%d" % number)

    with open(output, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow("name T658 recount tolerance deciding pass source".split())
        writer.writerows(check.rows)
    failed = [r for r in check.rows if r[5] == "no"]
    print("checks", len(check.rows), "deciding", sum(r[4] == "yes" for r in check.rows),
          "failed", len(failed), "deciding failed", sum(r[4] == "yes" for r in failed))
    return 1 if any(r[4] == "yes" for r in failed) else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
