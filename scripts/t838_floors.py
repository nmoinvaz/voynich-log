"""T838: could each small-count test have reached its favoring bar?

Records audit. Reads findings.csv, tasks.csv and stored result files; computes the lowest attainable p (the
floor) for each in-scope unit by arithmetic or from stored nulls; runs three controls first; exits non-zero when
a check fails. Runs no draw beyond the brute-force order count in control C3 (5,040 orders, seconds).

usage: python3 -I -B scripts/t838_floors.py <w441 root>
"""
import csv
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "results" / "t838"
OUT.mkdir(parents=True, exist_ok=True)

FIND = {r["id"]: r for r in csv.DictReader(open(ROOT / "findings.csv"))}
TASK = {r["id"]: r for r in csv.DictReader(open(ROOT / "tasks.csv"))}
CHECKS = []
LINES = {}


def lines(rel):
    if rel not in LINES:
        LINES[rel] = (ROOT / rel).read_text().splitlines()
    return LINES[rel]


def ref(rel, snippet, nth=1):
    n = 0
    for i, line in enumerate(lines(rel), 1):
        if snippet in line:
            n += 1
            if n == nth:
                return f"{rel}:{i}"
    raise SystemExit(f"snippet not found in {rel}: {snippet!r}")


def line_of(rel, snippet, nth=1):
    return lines(rel)[int(ref(rel, snippet, nth).rsplit(":", 1)[1]) - 1]


def fref(fid):
    for i, line in enumerate(lines("findings.csv"), 1):
        if line.startswith(fid + ","):
            return f"findings.csv:{i}"
    raise SystemExit(fid)


def tref(tid):
    for i, line in enumerate(lines("tasks.csv"), 1):
        if line.startswith(tid + ","):
            return f"tasks.csv:{i}"
    raise SystemExit(tid)


def jload(rel):
    return json.loads((ROOT / rel).read_text())


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    if not ok:
        print(f"CHECK FAILED: {name} {detail}")


ITEMS = []


def add(finding, task, unit, basis, count, bar, kind, floor, cls, level, source, note=""):
    ITEMS.append(dict(finding=finding, task=task, unit=unit, basis=basis, deciding_count=count, bar=bar,
                      floor_kind=kind, floor=("" if floor is None else f"{floor:.6g}"), cls=cls,
                      level=level, logged=FIND[finding]["verdict"], source=source, note=note))


# ---------------------------------------------------------------- controls
def tie_count(rng, L=7):
    cells = {}
    for _ in range(60):
        a, b = rng.randrange(L), rng.randrange(L)
        cells[(a, b)] = cells.get((a, b), 0) + rng.randrange(1, 40)
    tot = sum(cells.values())

    def H(rank):
        h = [0] * L
        for (a, b), c in cells.items():
            h[(rank[b] - rank[a]) % L] += c
        return -sum(c / tot * math.log2(c / tot) for c in h if c)

    allh = [H(p) for p in itertools.permutations(range(L))]
    return sum(abs(h - H(list(range(L)))) < 1e-12 for h in allh), len(allh)


CONTROL = []


def controls():
    t = line_of("results/t633/README.md", "101/2,001")
    m = re.search(r"101/2,001, about (\.\d+)", t)
    bar1 = float(re.search(r"exceed the null at p < (\.\d+)", TASK["T633"]["rule"]).group(1))
    floor1 = 101 / 2001
    ok1 = abs(floor1 - float(m.group(1))) < 5e-5 and floor1 > bar1
    CONTROL.append(("C1", "F709 IT2a floor above its bar (known unreachable)", f"floor {floor1:.4f} vs bar {bar1}", ok1,
                    ref("results/t633/README.md", "101/2,001") + "; " + tref("T633")))
    check("C1 F709 floor above bar", ok1, f"{floor1:.4f} vs {bar1}")

    ps = [float(f"{a}e-{b}") for a, b in re.findall(r"(\d\.\d)e-(\d+)", FIND["F718"]["key_numbers"])]
    bar2 = float(re.search(r"p < (\.\d+)", TASK["T643"]["rule"]).group(1))
    ok2 = bool(ps) and min(ps) < bar2
    CONTROL.append(("C2", "F718 stored exact p under its bar (known reachable)", f"min stored p {min(ps):.2g} vs bar {bar2}",
                    ok2, fref("F718") + "; " + tref("T643")))
    check("C2 F718 reachable", ok2, str(ps))

    rng = random.Random(838)
    res = [tie_count(rng) for _ in range(4)]
    ok3 = all(r[0] >= 14 and r[1] == 5040 for r in res) and all(r[0] == 7 * 6 for r in res)
    CONTROL.append(("C3", "ties with every order of 7: plan said at least 14 (rotation x reflection); the group is shift x unit multiplier, 42", f"ties with identity {[r[0] for r in res]}",
                    ok3, "scripts/t838_floors.py tie_count"))
    check("C3 ties >= 14 (plan) and equal 7 x phi(7) = 42 (found)", ok3, str([r[0] for r in res]))
    return ok1 and ok2 and ok3


# ---------------------------------------------------------------- items
def item_f709():
    add("F709", "T633", "IT2a, one possible same-page pair", "one possible pair (README)", 0, .01, "draws",
        101 / 2001, "unreachable", "finding",
        ref("results/t633/README.md", "101/2,001") + "; " + tref("T633"),
        "control C1; the hypothesis's own exception, not counted in the verdict")


def item_f642():
    r = "results/t476/f76r_exact.json"
    d = jload(r)
    bar = float(re.search(r"\(p < (\.\d+)\)", TASK["T476"]["rule"]).group(1))
    for lang in "AB":
        check(f"F642 f76r {lang} orders", d[lang]["orders"] == 5040)
    key_ties = max(d[x]["tied_with_key"] for x in "AB")
    check("F642 key ties 42 as logged", key_ties == 42 and "42 of 5,040" in FIND["F642"]["finding"])
    add("F642", "T476", "f76r column, 7 entries", "pool of 7 entries; 5,040 orders", 7, bar, "exact", 42 / 5040, "unreachable",
        "sub-unit", r + "; " + fref("F642"),
        f"floor 42/5040 holds for any text: shifts and unit multipliers of the ranks leave the entropy unchanged (C3); "
        f"this text ties {key_ties}; logged untestable; seen while screening")
    t = (ROOT / "scripts/t476_key_order.py").read_text()
    check("F642 draw count 1000", re.search(r"NPERM, NSHUF, NALT = 1000,", t) is not None)
    check("F642 p formula", '"p": (1 + le) / (nperm + 1)' in t)
    ctl = jload("results/t476/controls.json")
    pmin = min(min(v["p_list"]) for v in ctl["plant"].values())
    check("F642 stored plant reached 1/1001", abs(pmin - 1 / 1001) < 1e-9, str(pmin))
    for name, L in [("f57v ring", 16), ("f49v column", 12), ("f66r column", 16)]:
        phi = sum(1 for a in range(1, L) if math.gcd(a, L) == 1)
        classes = math.factorial(L) // (L * phi)
        check(f"F642 {name} symmetry classes exceed 1/bar", classes > 1 / bar)
        add("F642", "T476", name, f"pool of {L} entries; {classes:,} distinct orders; 1,000 random orders", L, bar, "draws",
            1 / 1001, "reachable", "sub-unit", "scripts/t476_key_order.py:14,110; results/t476/controls.json",
            f"floor .000999 against bar .001; a stored plant reached p {pmin:.6f}")
    add("F642", "T476", "rule as a whole", "any list scoring p < .001 in A and B", 4, bar, "draws", 1 / 1001, "reachable",
        "finding", tref("T476") + "; results/t476/run.log", "three of four lists reach the bar; f76r is unscored by its own gate")


def item_f652():
    d = jload("results/t574/t574.json")
    bar = float(re.search(r"p < (\.\d+) in both A and B", TASK["T574"]["rule"]).group(1))
    p = d["units"]["f57v ring|A"]["primary"]["p"]
    check("F652 stored p equals 1/2001", abs(p - 1 / 2001) < 1e-9, str(p))
    check("F652 draws 2000", "2,000 times" in TASK["T574"]["rule"])
    add("F652", "T574", "three long lists (pool 3)", "pool of 3 lists; 2,000 within-line permutations", 3, bar, "draws",
        1 / 2001, "reachable", "finding", "results/t574/t574.json; " + ref("results/t574/plan.md", "minimum .0005"),
        "f57v A reached .0005, the floor; f76r is reported only, not in the verdict (plan.md:33)")


def item_f840():
    for rd in ["ZL3b", "IT2a"]:
        d = jload(f"results/t730/gate_{rd}.json")
        for key, label in [("above", "(i) word straight above"), ("open", "(ii) first word of line n")]:
            p = d["partners"][key]
            basis = f"exact E {p['expected']:.0f}, null SD {p['null_sd']:.2f}, cut {p['cut']}"
            if p["null_sd"] == 0:
                add("F840", "T730", f"{rd} {label}", basis, int(p["expected"]), .05, "point null", 1.0, "unreachable", "sub-unit",
                    f"results/t730/gate_{rd}.json; " + ref("results/t730/t730.md", f"| {rd} | {label}"),
                    "no exchange moves the total off its expectation")
            else:
                add("F840", "T730", f"{rd} {label}", basis, int(p["expected"]), .05, "stored", None, "cannot tell", "sub-unit",
                    f"results/t730/gate_{rd}.json",
                    "SD above 0, but 0 of 63 completed binomial plants reached the cut (results/t743/calls.json); no stored null support")
    z = jload("results/t730/gate_ZL3b.json")["partners"]
    check("F840 ZL3b both SD 0", z["above"]["null_sd"] == 0 and z["open"]["null_sd"] == 0)
    body = "\n".join(lines("results/t730/t730.md"))
    check("F840 ZL3b observed equals expectation", "| (i) word straight above (T358, d = 0) | 47 | 46 | 3 | 3.0 |" in body)
    add("F840", "T730", "rule's deciding reading (ZL3b, both partners)", "observed 3 and 9, equal to expectation by construction",
        3, .05, "point null", 1.0, "unreachable", "finding",
        ref("results/t730/plan.md", "Verdict (ZL3b, primary)") + "; " + tref("T730"),
        "logged undecided (untestable); the floor, not power, blocks it; seen while screening")


def item_f818():
    d = "results/t729/notes.md"
    check("F818 zero reproduced pairs", "0 of T721's 452 post-stem pairs" in "\n".join(lines(d)))
    add("F818", "T729", "GC2a post-stem pairs", "0 of 452 pairs reproducible; no drawing gaps marked", 0, .05, "no pairs", 1.0,
        "unreachable", "finding", ref(d, "0 of T721's 452") + "; " + tref("T729"), "logged blocked; no unit exists to count")


def item_f721():
    rows = {}
    for ln in lines("results/t641/t641.md"):
        m = re.match(r"\| (L\d|F\d|B\d) \| (\d+) \| (\d+) \| (\d+) \| ([\d.]+) \| (.*?) \| (.*?) \| (\d+/\d+) \| (\d+)/20 \|", ln)
        if m:
            rows[m.group(1)] = (int(m.group(2)), float(m.group(5)), int(m.group(9)))
    check("F721 twelve manuscripts", len(rows) == 12, str(len(rows)))
    check("F721 five failing manuscripts", sorted(k for k, v in rows.items() if v[2] == 0) == ["L1", "L3", "L5", "L6", "L7"])
    zbar = float(re.search(r"\|z\| >= (\d+)", TASK["T641"]["rule"]).group(1))
    for k, (n, z, found) in sorted(rows.items()):
        check(f"F721 {k} z below bar iff plants failed", (z < zbar) == (found == 0), f"{z} {found}")
        if found == 0:
            add("F721", "T641", k, f"{n} eligible letters; best attainable |z| {z}", n, zbar, "z", None, "unreachable", "sub-unit",
                ref("results/t641/t641.md", f"| {k} | {n} |"),
                f"z bar {zbar:g}, counted as a p bar; best attainable {z}; seen while screening")
    ok = sum(1 for v in rows.values() if v[2] == 20)
    need = math.ceil(.25 * 12)
    check("F721 reachable manuscripts cover the rule's quota", ok >= need, f"{ok} vs {need}")
    add("F721", "T641", "rule as a whole", f"{ok} of 12 manuscripts can reach |z| >= 5; the rule needs {need} (25%)", ok, zbar, "z",
        None, "reachable", "finding", ref("results/t641/README.md", "Witnesses recovering") + "; " + tref("T641"),
        "logged control-failed because controls are required of every manuscript; the favoring count could still be met")


def item_f651():
    d = "results/t569/results.md"
    check("F651 four differing rings", "Rings that differ (IT2a): 4 of 32. Bar: 8." in "\n".join(lines(d)))
    add("F651", "T569", "IT2a differing rings", "4 differing rings; the rule stops below 8", 4, .05, "stored", None, "cannot tell",
        "finding", ref(d, "Rings that differ") + "; " + tref("T569"),
        "the stop is a count gate, not a p floor; no null was run (plan.md:22), no closed form for 4 rings")


def item_f743_f824():
    calls = jload("results/t743/calls.json")
    t662 = "\n".join(lines("results/t662/t662.md"))
    n743 = n824 = 0
    for c in calls:
        run = c["run"]
        if c["finding"] == "F743":
            check(f"F743 {c['id']} E in t662.md", f"{c['E']:.2f}" in t662)
            add("F743", "T662", c["id"],
                f"{c['pairs']} pairs, E {c['E']:.2f}; {run['detected']} of {run['completed']} binomial plants reached p < {c['level']}",
                round(c["E"]), c["level"], "stored", None, "reachable" if run["detected"] > 0 else "cannot tell", "sub-unit",
                "results/t743/calls.json; results/t662/t662.md", "reached by plant, so floor under the bar; power is separate")
            n743 += 1
        if c["finding"] == "F824" and c["E"] < 6:
            add("F824", "T736", c["id"],
                f"{c['pairs']} pairs, E {c['E']:.2f}; {run['detected']} of {run['completed']} binomial plants reached p < .05",
                round(c["E"]), .05, "stored", None, "reachable" if run["detected"] > 0 else "cannot tell", "sub-unit",
                "results/t743/calls.json; results/t736/gate_*.json", "reached by plant, so floor under the bar")
            n824 += 1
    check("F743 six units", n743 == 6, str(n743))
    check("F824 small-E units (ZL hand 5, ZL section B, IT2a hand 5, IT2a section B, IT2a section P)", n824 == 5, str(n824))
    g = jload("results/t736/gate_ZL3b.json")
    h3 = [x for x in g if x["group"] == "hand|3"][0]
    check("F824 hand 3 has 11 pairs and is not gated", h3["pairs"] == 11 and h3.get("floor") is True)
    add("F824", "T736", "ZL3b hand 3", "11 pairs on 3 pages; under the 20-pair size floor, never gated", 11, .05, "stored", None,
        "cannot tell", "sub-unit", "results/t736/gate_ZL3b.json; " + ref("results/t736/t736.md", "| hand|3 | 11 | 3 |"),
        "no stored null for this group")
    add("F743", "T662", "rule as a whole", "p < .01 facing and not turned; 6 units", 6, .01, "stored", None, "reachable", "finding",
        tref("T662"), "every unit reached the bar in at least 12 of about 200 plants")
    add("F824", "T736", "rule as a whole", "every testable group above expectation at p < .05", 4, .05, "stored", None,
        "reachable", "finding", tref("T736"), "hand 2 and section H reached it; hand 3 is not scored")


def item_f867():
    t = line_of("results/t775/t775.md", "paragraph and class (filed)")
    cells = [c.strip() for c in t.strip("|").split("|")]
    movable, found = int(cells[3]), int(cells[6])
    check("F867 gate row parsed", movable == 62 and found == 3, str(cells))
    add("F867", "T775", "ZL3b line 2, exchange within paragraph and class",
        f"{movable} of 664 line-2 openers can move; classes with 1 to 13 movable", movable, .01, "stored", None, "reachable",
        "finding", ref("results/t775/t775.md", "paragraph and class (filed)") + "; " + tref("T775"),
        f"planted q shortage reached p < .01 in {found} of 20 copies; observed p .0458")


def item_f874():
    d = "results/t782/plan.md"
    body = "\n".join(lines(d))
    check("F874 10,000 draws and formula", "p = (1 + draws at or above observed) / (1 + draws)" in body and "10,000 draws" in body)
    check("F874 ten groups", "10 groups" in TASK["T782"]["rule"])
    add("F874", "T782", "ten plant groups, 18 pairs", "pool of 10 groups; 10,000 draws from non-group pages", 10, .0125, "draws",
        1 / 10001, "reachable", "finding", ref(d, "10,000 draws") + "; " + tref("T782"),
        "this test failed its power gate instead, which is separate")


def item_f783():
    d = jload("results/t702/score_ZL3b.json")
    ps = [x["p"] for x in d["seven"]]
    for x in ps:
        check("F783 p on the 10,001 grid", abs(x * 10001 - round(x * 10001)) < 1e-6, str(x))
    check("F783 draws 10,000", "10,000 within-line shuffles" in "\n".join(lines("results/t702/plan.md")))
    add("F783", "T702", "seven directed pairs, raw p < .05 each",
        "pool of 7 pairs; counts 100 to 900 each; 10,000 within-line shuffles", 7, .05, "draws", 1 / 10001, "reachable", "finding",
        "results/t702/score_ZL3b.json; " + ref("results/t702/plan.md", "10,000 within-line shuffles"),
        f"{sum(p < .05 for p in ps)} of 7 stored p under .05; the rule needs 5")


# ---------------------------------------------------------------- screen
IN_SCOPE = {"F642", "F652", "F651", "F721", "F743", "F783", "F818", "F824", "F840", "F867", "F874"}
OUT_REASON = {
    "F709": "control row: the hypothesis's named exception, counted separately",
    "F757": "observed triples 101 and 45 movable paragraphs; exact SD 3.5, floor far under .01",
    "F739": "A inside-paragraph count 10 of 18 expected; deficit-tail floor tiny; count above 5",
    "F773": "deciding count is 0 excess pairs among 60 powered pairs; null side; BH call count, not a p floor",
    "F787": "pool of 4 manuscripts but the favoring side is the null side (fewer than 3 BH calls)",
    "F800": "pool of 6 quires but the rule is decided by an interval and a heterogeneity test",
    "F763": "bar is a share of at least .5 plus the null's 99th percentile; counts 624, not small",
    "F736": "pool of 5 Latin manuscripts but a power check, not a p bar",
    "F717": "counts 96/103 and 319/372, not small",
    "F801": "counts 20/248 and 21/227, not small",
    "F829": "design finding on power; its units are covered under F743 and F824",
    "F847": "audit of gates; its units are covered under F743 and F824",
    "F811": "post-stem total 31 expected; q 0 of 3.7 is descriptive",
    "F738": "gap of 8 to 10 points on thousands of lines",
}
PBAR = re.compile(r"(\bp\s*(<|<=|≤|at most|below|under|>)\s*0?\.\d|permutation|exact p|\|z\|\s*>=|BH|alpha\s*\.\d)", re.I)


def screen():
    rows = []
    for fid, f in FIND.items():
        if not 600 <= int(fid[1:]) <= 924:
            continue
        pbar = bool(PBAR.search(TASK.get(f["task_id"], {}).get("rule", "")))
        if fid in IN_SCOPE:
            scope, why = "Y", "small deciding count or pool under a p bar (items.csv)"
        elif fid in OUT_REASON:
            scope, why = "N", OUT_REASON[fid]
        elif pbar:
            scope, why = "N", "p bar present; deciding counts above 5 and pools above 10 in the key numbers (read)"
        else:
            scope, why = "N", "no p bar in the rule"
        rows.append(dict(finding=fid, task=f["task_id"], logged=f["verdict"], p_bar_in_rule="Y" if pbar else "N",
                         in_scope=scope, reason=why))
    with open(OUT / "screen.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    check("screen covers 325 findings", len(rows) == 325, str(len(rows)))
    check("every in-scope finding has an item", IN_SCOPE <= {i["finding"] for i in ITEMS})
    return rows


def sweep():
    dr = re.compile(r"(\d[\d,]*)\s*(?:independent\s+)?(draws|shuffles|permutations|exchanges)", re.I)
    bar = re.compile(r"\bp\s*(?:<=|<|≤|at most|under)\s*(0?\.\d+)", re.I)
    seen, rows = set(), []
    for fid, f in FIND.items():
        if not 600 <= int(fid[1:]) <= 924 or f["task_id"] in seen:
            continue
        seen.add(f["task_id"])
        rule = TASK[f["task_id"]]["rule"]
        ns = [int(m.group(1).replace(",", "")) for m in dr.finditer(rule)]
        bs = [float(("0" + b) if b.startswith(".") else b) for b in bar.findall(rule)]
        if ns and bs:
            n, b = min(ns), min(bs)
            rows.append(dict(task=f["task_id"], finding=fid, min_draws=n, min_bar=b, draw_floor=f"{1/(n+1):.6f}",
                             floor_over_bar=f"{1/(n+1)/b:.3f}", flag="floor >= bar" if 1 / (n + 1) >= b else ""))
    with open(OUT / "sweep.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    return rows


def write_checks():
    with open(OUT / "checks.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["check", "pass", "detail"])
        for n, ok, d in CHECKS:
            w.writerow([n, "pass" if ok else "FAIL", d])
    print(f"{sum(c[1] for c in CHECKS)} of {len(CHECKS)} checks passed")


def main():
    ok = controls()
    with open(OUT / "controls.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["control", "what", "result", "pass", "source"])
        for c in CONTROL:
            w.writerow([*c[:3], "pass" if c[3] else "FAIL", c[4]])
    if not ok:
        print("control failed: nothing else scored")
        write_checks()
        sys.exit(2)
    item_f709()
    for fn in (item_f642, item_f652, item_f840, item_f818, item_f721, item_f651, item_f743_f824, item_f867, item_f874, item_f783):
        fn()
    screen()
    sw = sweep()
    check("sweep: no stated draw count has a floor at or above its bar except a gate count",
          all(r["flag"] == "" or r["task"] == "T781" for r in sw), str([r for r in sw if r["flag"]]))
    with open(OUT / "items.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ITEMS[0].keys())
        w.writeheader()
        w.writerows(ITEMS)
    fin = [i for i in ITEMS if i["level"] == "finding" and i["finding"] != "F709"]
    unreach = sorted({i["finding"] for i in fin if i["cls"] == "unreachable"})
    sub = [i for i in ITEMS if i["level"] == "sub-unit" and i["cls"] == "unreachable"]
    print("finding-level classes:", {i["finding"]: i["cls"] for i in fin})
    print("unreachable findings other than F709:", unreach)
    print("unreachable sub-units:", [(i["finding"], i["unit"]) for i in sub])
    verdict = "refuted" if unreach else "supported"
    print("verdict:", verdict)
    (OUT / "verdict.txt").write_text(verdict + "\n")
    write_checks()
    if any(not c[1] for c in CHECKS):
        sys.exit(1)


main()
