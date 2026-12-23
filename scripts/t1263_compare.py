"""T1263: compare the recount run with the published T679 tables under the plan's tolerances.

Usage: t1263_compare.py WT RUN OUT
WT   worktree (reads results/t679/tables.md, the published figures)
RUN  folder written by t1263_recount.py (observed.md, null.md, summary.json)
OUT  folder for checks.csv (failing cases only) and compare.md (every check)

Reads published figures only from results/t679/tables.md. Does not import or run any reviewed script.
"""
import csv
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

READINGS = ("ZL3b", "IT2a", "GC2a")
N = 10000


def numbered(path):
    return [(i, l.rstrip("\n")) for i, l in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1)]


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def published(tpath):
    rows = numbered(tpath)
    pub = {r: {"classes": {}, "ranks": {"Raw": {}, "Excess": {}}} for r in READINGS}
    sect = None
    for i, l in rows:
        m = re.match(r"^## (\w+) · (.*)$", l)
        if m:
            sect = (m.group(1), m.group(2))
            continue
        if l.startswith("## "):
            sect = (l[3:], "")
            continue
        if sect is None:
            continue
        if sect[1] == "opening classes" and l.startswith("| ") and not l.startswith("| Pair") and not l.startswith("| ---"):
            c = cells(l)
            pub[sect[0]]["classes"][c[0].replace("→", ">")] = (int(c[1]), int(c[2]), int(c[3]), i)
        m = re.match(r"^\w+ has (\d+) later edges\. Plant (\d+) and separately (\d+) in o→q \(capacity (\d+)\)", l)
        if m and sect[0] in pub:
            pub[sect[0]].update(edges=int(m.group(1)), plant=int(m.group(2)), single=int(m.group(3)),
                                capacity=int(m.group(4)), edges_line=i)
        m = re.match(r"^Formula calls for (\w+) · clean (\d+)/20, planted (\d+)/20, single (.*)\.$", l)
        if m:
            pub[m.group(1)].update(clean=int(m.group(2)), planted=int(m.group(3)), single_txt=m.group(4), calls_line=i)
        if sect[0] == "Concentration" and l.startswith("| ") and l[2:6] in ("ZL3b", "IT2a", "GC2a"):
            c = cells(l)
            pub[c[0]][c[1]] = dict(edges=int(c[2]), types=int(c[3]), top=c[4], total=c[5], share=c[6], p25=float(c[7]),
                                   p975=float(c[8]), p99=float(c[9]), upper=float(c[10]), verdict=c[11], line=i)
        if sect[0] == "Highest counts and positive differences" and l.startswith("| ") and l[2:6] in READINGS:
            c = cells(l)
            pub[c[0]]["ranks"][c[1]][int(c[2])] = (c[3], c[4], int(c[5]), c[6], c[7], i)
    return pub


def trial_rows(rows):
    out = {r: {} for r in READINGS}
    sect = None
    for i, l in rows:
        m = re.match(r"^## (\w+)", l)
        if m:
            sect = m.group(1)
            continue
        if sect in out and re.match(r"^\| \d+ \|", l):
            c = cells(l)
            out[sect][int(c[0])] = (i, c[1:])
    return out


def mine_observed(opath):
    rows = numbered(opath)
    out = {}
    cur = None
    for i, l in rows:
        if l.startswith("## "):
            cur = l[3:]
            out[cur] = {"classes": {}, "ranks": {"Raw": {}, "Excess": {}}}
            continue
        if cur is None:
            continue
        m = re.match(r"^\| (\w>\w+|All) \| (\d+) \| (\d+) \| (\d+) \|$", l)
        if m:
            out[cur]["classes"][m.group(1)] = (int(m.group(2)), int(m.group(3)), int(m.group(4)), i)
        m = re.match(r"^Distinct word pairs (\d+); top-ten (\d+) / (\d+) = ([\d.]+); positive types (\d+)", l)
        if m:
            out[cur].update(distinct=int(m.group(1)), top=int(m.group(2)), edges=int(m.group(3)), share=m.group(4),
                            positive=int(m.group(5)), line=i)
        m = re.match(r"^Positive excess top-ten / mass ([\d.]+) / ([\d.]+) = ([\d.]+)", l)
        if m:
            out[cur].update(ex_top=m.group(1), ex_total=m.group(2), ex_share=m.group(3), ex_line=i)
        m = re.match(r"^\| (Raw|Excess) \| (\d+) \| (\S+) \| (\S+) \| (\d+) \| (\S+) \| (\S+) \|$", l)
        if m:
            out[cur]["ranks"][m.group(1)][int(m.group(2))] = (m.group(3), m.group(4), int(m.group(5)), m.group(6),
                                                              m.group(7), i)
    return out


def main(argv):
    wt, run, out = (Path(a) for a in argv)
    out.mkdir(parents=True, exist_ok=True)
    tpath = wt / "results/t679/tables.md"
    pub = published(tpath)
    mine = mine_observed(run / "observed.md")
    summ = json.load(open(run / "summary.json"))
    nullrows = numbered(run / "null.md")
    calls_line = {}
    for i, l in nullrows:
        m = re.match(r"^Formula calls for (\w+):", l)
        if m:
            calls_line[m.group(1)] = i
    checks = []

    def add(group, reading, item, want, got, ok, ploc, mloc, note=""):
        checks.append(dict(group=group, reading=reading, item=item, published=want, mine=got, ok=ok,
                           published_at=ploc, mine_at=mloc, note=note))

    pt = "results/t679/tables.md"
    ob = str(run).replace("\\", "/")
    ob = "results/t1263/run" if "t1263" in ob else ob
    for r in READINGS:
        P, M, S = pub[r], mine[r], summ[r]
        # exact: class tables
        for k in ("y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh", "All"):
            pa, pb, pp, pl = P["classes"][k]
            ma, mb, mp, ml = M["classes"][k]
            add("exact", r, "class %s A/B/pooled" % k, "%d/%d/%d" % (pa, pb, pp), "%d/%d/%d" % (ma, mb, mp),
                (pa, pb, pp) == (ma, mb, mp), "%s:%d" % (pt, pl), "%s/observed.md:%d" % (ob, ml))
        C = P["Raw"]
        E = P["Excess"]
        add("exact", r, "later edges", P["edges"], M["edges"], P["edges"] == M["edges"], "%s:%d" % (pt, P["edges_line"]),
            "%s/observed.md:%d" % (ob, M["line"]))
        add("exact", r, "distinct word pairs", C["types"], M["distinct"], C["types"] == M["distinct"],
            "%s:%d" % (pt, C["line"]), "%s/observed.md:%d" % (ob, M["line"]))
        add("exact", r, "raw top-ten", C["top"], M["top"], int(float(C["top"])) == M["top"], "%s:%d" % (pt, C["line"]),
            "%s/observed.md:%d" % (ob, M["line"]))
        add("exact", r, "raw share (6 dec)", C["share"], M["share"], C["share"] == M["share"], "%s:%d" % (pt, C["line"]),
            "%s/observed.md:%d" % (ob, M["line"]))
        add("exact", r, "positive types", E["types"], M["positive"], E["types"] == M["positive"],
            "%s:%d" % (pt, E["line"]), "%s/observed.md:%d" % (ob, M["line"]))
        add("exact", r, "excess top-ten (4 dec)", E["top"], M["ex_top"], E["top"] == M["ex_top"], "%s:%d" % (pt, E["line"]),
            "%s/observed.md:%d" % (ob, M["ex_line"]))
        add("exact", r, "excess total (4 dec)", E["total"], M["ex_total"], E["total"] == M["ex_total"],
            "%s:%d" % (pt, E["line"]), "%s/observed.md:%d" % (ob, M["ex_line"]))
        add("exact", r, "excess share (6 dec)", E["share"], M["ex_share"], E["share"] == M["ex_share"],
            "%s:%d" % (pt, E["line"]), "%s/observed.md:%d" % (ob, M["ex_line"]))
        # exact: ranked pairs
        for kind in ("Raw", "Excess"):
            for rk in range(1, 11):
                a, b = P["ranks"][kind].get(rk), M["ranks"][kind].get(rk)
                if a is None or b is None:
                    add("exact", r, "%s rank %d" % (kind, rk), a, b, False, pt, "%s/observed.md" % ob, "missing row")
                    continue
                ok = a[:4] == b[:4]
                add("exact", r, "%s rank %d words/observed/expected" % (kind, rk), " ".join(map(str, a[:4])),
                    " ".join(map(str, b[:4])), ok, "%s:%d" % (pt, a[5]), "%s/observed.md:%d" % (ob, b[5]))
        # controls
        add("exact", r, "plant edges", P["plant"], S["plant_target"], P["plant"] == S["plant_target"],
            "%s:%d" % (pt, P["edges_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        add("exact", r, "single-plant target", P["single"], S["single_target"], P["single"] == S["single_target"],
            "%s:%d" % (pt, P["edges_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        add("exact", r, "largest class capacity", P["capacity"], S["capacity"], P["capacity"] == S["capacity"],
            "%s:%d" % (pt, P["edges_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        feas_pub = "infeasible" not in P["single_txt"]
        feas_mine = S["single_feasible"] == 20
        add("exact", r, "single plant feasibility", "feasible" if feas_pub else "infeasible",
            "feasible" if feas_mine else "infeasible", feas_pub == feas_mine, "%s:%d" % (pt, P["calls_line"]),
            "%s/null.md:%d" % (ob, calls_line[r]))
        # draw based
        add("draw", r, "clean formula calls (<=1 of 20)", P["clean"], S["clean_calls"], S["clean_calls"] <= 1,
            "%s:%d" % (pt, P["calls_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        add("draw", r, "plant formula calls (>=18 of 20)", P["planted"], S["plant_calls"], S["plant_calls"] >= 18,
            "%s:%d" % (pt, P["calls_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        if feas_mine:
            add("draw", r, "single plant formula calls (0)", P["single_txt"], S["single_calls"], S["single_calls"] == 0,
                "%s:%d" % (pt, P["calls_line"]), "%s/null.md:%d" % (ob, calls_line[r]))
        for kind, pk, upper_m, bands, scale in (("Raw", C, S["upper"], S["rank_bands"], S["edges"]),
                                                 ("Excess", E, S["excess_upper"], S["excess_bands"], 1)):
            se = 3 * math.sqrt(upper_m * (1 - upper_m) / N)
            d = abs(pk["upper"] - upper_m)
            add("draw", r, "%s upper-tail p (3 SE = %.6f)" % (kind, se), "%.6f" % pk["upper"], "%.6f" % upper_m,
                d <= se + 1e-12, "%s:%d" % (pt, pk["line"]), "%s/summary.json" % ob,
                "difference %.6f = %.2f SE" % (d, d / (se / 3) if se else 0))
            for key, lab in (("p25", "P2.5"), ("p975", "P97.5"), ("p99", "P99")):
                lo, hi = bands[key]
                lo, hi = lo / scale, hi / scale
                v = pk[key]
                add("draw", r, "%s %s in my rank band [%.6f, %.6f]" % (kind, lab, lo, hi), "%.6f" % v,
                    "%.6f" % S[("" if kind == "Raw" else "excess_") + key], lo - 5e-7 <= v <= hi + 5e-7, "%s:%d" % (pt, pk["line"]), "%s/summary.json" % ob)
        add("draw", r, "raw verdict", C["verdict"], S["label"], C["verdict"] == S["label"], "%s:%d" % (pt, C["line"]),
            "%s/null.md" % ob)
        add("draw", r, "excess verdict", E["verdict"], S["excess_label"], E["verdict"] == S["excess_label"],
            "%s:%d" % (pt, E["line"]), "%s/null.md" % ob)

    # trial rows: informational, not gating (plan gates only the formula-call counts)
    trial_pub, trial_mine = trial_rows(numbered(tpath)), trial_rows(nullrows)
    for r in READINGS:
        for k in range(1, 21):
            a, b = trial_pub[r].get(k), trial_mine[r].get(k)
            if a is None or b is None:
                continue
            pick = (0, 1, 2, 3, 5, 6, 8)
            va, vb = [a[1][i] for i in pick], [b[1][i] for i in pick]
            add("trial", r, "trial %d clean/call/affected/plant/plant-call/single/single-call" % k, " ".join(va),
                " ".join(vb), va == vb, "%s:%d" % (pt, a[0]), "%s/null.md:%d" % (ob, b[0]), "not gating")

    fields = ["group", "reading", "item", "published", "mine", "ok", "published_at", "mine_at", "note"]
    bad = [c for c in checks if not c["ok"] and c["group"] != "trial"]
    soft = [c for c in checks if not c["ok"] and c["group"] == "trial"]
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for c in bad:
            w.writerow(c)
    with open(out / "compare.md", "w", newline="\n", encoding="utf-8") as fh:
        fh.write("# T1263 comparison with T679\n\n")
        fh.write("Checks: %d; passing: %d; failing: %d\n\n" % (len(checks), len(checks) - len(bad), len(bad)))
        for grp in ("exact", "draw", "trial"):
            sub = [c for c in checks if c["group"] == grp]
            fh.write("## %s checks: %d of %d pass\n\n" % (grp, sum(c["ok"] for c in sub), len(sub)))
            fh.write("| Reading | Item | Published | Mine | Result | Note |\n| --- | --- | --- | --- | --- | --- |\n")
            for c in sub:
                if grp == "exact" and c["ok"] and c["item"].startswith(("class ", "Raw rank", "Excess rank")):
                    continue
                fh.write("| %s | %s | %s | %s | %s | %s |\n" % (c["reading"], c["item"], c["published"], c["mine"],
                                                               "pass" if c["ok"] else "FAIL", c["note"]))
            fh.write("\n")
    print("checks %d, failing %d, trial rows not matching %d" % (len(checks), len(bad), len(soft)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
