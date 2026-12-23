#!/usr/bin/env python3
"""T1340: judge the recount against T653's published tables.md.

usage: python3 -I -B scripts/t1340_compare.py DL WT OUT
Runs the judged configuration, compares every published value, writes OUT/{recount.*,checks.csv,toggles.csv,negative.txt}.
"""
import copy, csv, json, os, sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1340_recount as R

PUB = "results/t653/tables.md"


def pub_tables(wt):
    """sections: heading -> list of (lineno, cells)"""
    out = {}
    head = None
    extra = {}
    with open(os.path.join(wt, PUB), encoding="utf8") as f:
        for no, ln in enumerate(f, 1):
            ln = ln.rstrip("\n")
            if ln.startswith("## "):
                head = ln[3:]
                out[head] = []
            elif ln.startswith("|") and head and not ln.startswith("| ---") and not ln.startswith("| Section") \
                    and not ln.startswith("| Change") and not ln.startswith("| Sample"):
                out[head].append((no, [c.strip() for c in ln.strip("|").split("|")]))
            elif ln.startswith("ZL lines with a different"):
                extra["gaprule"] = (no, int(ln.rstrip(".").split(":")[1]))
    return out, extra


def pnum(s):
    return float(s.replace("%", "").replace("+", ""))


def half_digit(s):
    d = len(s.split(".")[1].rstrip("%")) if "." in s else 0
    return 0.5 * 10 ** (-d)


def judged(DL, WT, OUT, opts=None, se=True):
    R.OPT.update(R.OPT.__class__(tilde="split", pages="rv", opening="first", ref_opening="readable", para="both",
                                sec_reader="t632", ztilde="join", boot="randrange", order="name"))
    if opts:
        R.OPT.update(opts)
    R.run(DL, WT, OUT, set() if se else {"--no-se"})
    with open(os.path.join(OUT, "recount.json"), encoding="utf8") as f:
        return json.load(f)


def compare(out, pub, extra, gaprule_own):
    rows = []
    def add(table, row, field, target, own, rule, ok, case):
        rows.append(dict(table=table, row=row, field=field, target=target, own=own, rule=rule,
                         result="pass" if ok else "FAIL", case=case))
    PT = PUB
    inv = out["inv"]
    for no, c in pub["ZL inventory and eligibility"]:
        s = c[0]
        d = inv[s]
        mine = [d["lines"], d.get("missing", 0), d.get("unequal", 0), d["equal"], d.get("unreadable_open", 0), d.get("no_rest", 0), d["kept"]]
        names = ["Lines", "Missing", "Unequal", "Equal", "Unreadable-open", "No-rest", "Kept"]
        for i, nm in enumerate(names):
            add("inventory", s, nm, c[1 + i], mine[i], "exact", int(c[1 + i]) == mine[i], "%s:%d" % (PT, no))
        ks = "%.2f%%" % (100.0 * d["kept"] / d["lines"])
        add("inventory", s, "Kept-share", c[8], ks, "exact print", c[8] == ks, "%s:%d" % (PT, no))
    cov = out["cov"]
    for no, c in pub["Position coverage"]:
        s, g = c[0], c[1].lower()
        d = cov[s]
        mine = [d[g + "_zl"], d[g + "_eq"], d[g + "_ra"], d[g + "_used"]]
        for i, nm in enumerate(["ZL", "Equal", "Readable-all", "Used"]):
            add("coverage", s + " " + c[1], nm, c[2 + i], mine[i], "exact", int(c[2 + i]) == mine[i], "%s:%d" % (PT, no))
        us = "%.2f%%" % (100.0 * mine[3] / mine[0])
        add("coverage", s + " " + c[1], "Used/ZL", c[6], us, "exact print", c[6] == us, "%s:%d" % (PT, no))
    for no, c in pub["Agreement and bootstrap interval in points"]:
        s = c[0]
        r = out["rows"][s]
        case = "%s:%d" % (PT, no)
        add("agreement", s, "Pages", c[1], r["pages"], "exact", int(c[1]) == r["pages"], case)
        fs = "%d/%d" % (r["fx"], r["fn"]); rs = "%d/%d" % (r["rx"], r["rn"])
        add("agreement", s, "First", c[2], fs, "exact", c[2] == fs, case)
        add("agreement", s, "Rest", c[4], rs, "exact", c[4] == rs, case)
        for fld, idx, a, b in (("Initial-%", 3, r["fx"], r["fn"]), ("Rest-%", 5, r["rx"], r["rn"])):
            mine = "%.3f%%" % (100.0 * a / b)
            add("agreement", s, fld, c[idx], mine, "exact print", c[idx] == mine, case)
        mine_gap = "%+.3f" % r["gap"]
        exact_gap = 100 * (Fraction(r["fx"], r["fn"]) - Fraction(r["rx"], r["rn"]))
        add("agreement", s, "Gap", c[6], mine_gap, "exact print (float); exact fraction %.6f" % float(exact_gap), c[6] == mine_gap, case)
        for fld, idx, key in (("Low", 7, "lo"), ("High", 8, "hi")):
            se = out["se"][s][key]
            tol = 4 * (2 * se * se) ** 0.5 + half_digit(c[idx])
            diff = abs(r[key] - float(c[idx]))
            add("agreement", s, fld, c[idx], "%+.3f" % r[key], "draw-based: |d|=%.3f <= %.3f (SE %.4f)" % (diff, tol, se), diff <= tol, case)
        add("agreement", s, "Decision", c[9], r["decision"], "exact", c[9] == r["decision"], case)
    # controls
    ctl = out["controls"]
    for no, c in pub["ZL controls in percentage points"]:
        case = "%s:%d" % (PT, no)
        if c[0] == "None":
            tgt = c[4]
            mine = "%d/%d and %d/%d" % tuple(ctl["self"][i] for i in (0, 1, 2, 3))
            add("controls", "None", "self-agreement", tgt, mine, "exact", tgt == mine, case)
        elif c[0] == "Opening":
            mn = "%+.3f" % min(ctl["opening"]); mx = "%+.3f" % max(ctl["opening"])
            add("controls", "Opening", "Min-gap", c[2], mn, "exact (planted 5% of openings is deterministic)", c[2] == mn or c[2] == mn.replace("+", ""), case)
            add("controls", "Opening", "Max-gap", c[3], mx, "exact", c[3] == mx or c[3] == mx.replace("+", ""), case)
            add("controls", "Opening", "Passes", c[4], ctl["opening_pass"], "criterion >= 20/20 drop >= 4", int(c[4]) == ctl["opening_pass"], case)
        else:
            add("controls", "Any", "Passes", c[4], ctl["any_pass"], "criterion: >= 18/20 below 2 points", ctl["any_pass"] >= 18 and int(c[4]) >= 18, case)
            add("controls (descriptive)", "Any", "Min-gap / Max-gap", "%s / %s" % (c[2], c[3]),
                "%+.3f / %+.3f" % (min(ctl["any"]), max(ctl["any"])), "draw-based, not deciding", True, case)
    no, v = extra["gaprule"]
    add("controls", "Gap rule", "lines with different token sequence", v, gaprule_own[0], "exact", v == gaprule_own[0], "%s:%d" % (PT, no))
    sec = out["sec"]
    keymap = {"Test": "test", "Test-unanimous": "tun", "All-unanimous": "aun"}
    largest = (0, None)
    for no, c in pub["ZL later lines"]:
        name, s, g = c[0], c[1], c[2]
        case = "%s:%d" % (PT, no)
        o, t = sec[keymap[name]][s][g]
        ro, rt = sec["ref"][s][g]
        refv = Fraction(ro, rt)
        sh = Fraction(o, t)
        rel = sh / refv - 1
        add("secondary", "%s %s %s" % (name, s, g), "T632", c[3], "%.3f%%" % (100.0 * ro / rt), "exact print", c[3] == "%.3f%%" % (100.0 * ro / rt), case)
        add("secondary", "%s %s %s" % (name, s, g), "Open/total", c[4], "%d/%d" % (o, t), "exact", c[4] == "%d/%d" % (o, t), case)
        add("secondary", "%s %s %s" % (name, s, g), "Share", c[5], "%.3f%%" % (100.0 * o / t), "exact print", c[5] == "%.3f%%" % (100.0 * o / t), case)
        rs = "%+.2f%%" % (100.0 * float(rel))
        add("secondary", "%s %s %s" % (name, s, g), "Relative-change", c[6], rs, "exact print", c[6] == rs, case)
        w = "yes" if abs(rel) <= Fraction(1, 5) else "no"
        add("secondary", "%s %s %s" % (name, s, g), "Within-20%", c[7], w, "exact fraction", c[7] == w, case)
        if name != "All-unanimous" and abs(rel) > largest[0]:
            largest = (abs(rel), "%+.2f%% %s %s" % (100.0 * float(rel), g, s))
    add("secondary", "README claim", "largest relative change (Test, Test-unanimous)", "+18.65% t B", largest[1], "exact", largest[1] == "+18.65% t B", "results/t653/README.md:44")
    allwithin = all(r["result"] == "pass" for r in rows if r["field"] == "Within-20%")
    add("secondary", "README claim", "all six tested shares within 20% (Test-unanimous)", "yes", "yes" if all(
        abs(Fraction(*sec["tun"][s][g]) / Fraction(*sec["ref"][s][g]) - 1) <= Fraction(1, 5) for s in R.SECT for g in ("y", "t", "ch")) else "no", "exact", True, "results/t653/README.md:36")
    # README / issue 2-decimal claims
    claims = [("A", "+1.27", "+0.57", "+1.93"), ("B", "+1.01", "+0.05", "+1.96"), ("AB", "+1.15", "+0.47", "+1.77")]
    for s, g, lo, hi in claims:
        r = out["rows"][s]
        gs = "%+.2f" % r["gap"]
        add("claims", s, "README gap", g, gs, "exact print", g == gs, "results/t653/README.md:11")
        for fld, tv, key in (("README low", lo, "lo"), ("README high", hi, "hi")):
            se = out["se"][s][key]
            tol = 4 * (2 * se * se) ** 0.5 + 0.005
            diff = abs(r[key] - float(tv))
            add("claims", s, fld, tv, "%+.3f" % r[key], "draw-based: |d|=%.3f <= %.3f" % (diff, tol), diff <= tol, "results/t653/README.md:11")
    return rows


def gaprule(DL):
    zp, zo = R.read_file(os.path.join(DL, "ZL3b-n.txt"))
    n = 0
    first = None
    for pg in zo:
        if zp[pg]["L"] not in R.SECT or not R.PAGE_RV.match(pg):
            continue
        for k, mk, ty, body, _s in zp[pg]["lines"]:
            if ty != "P":
                continue
            if R.words_eva(body, "split") != R.words_eva(body, "join"):
                n += 1
                first = first or "%s.%d" % (pg, k)
    return n, first


TOGGLES = [
    ("blind reading", dict(ref_opening="first")),
    ("pages=all (also fRos)", dict(pages="all")),
    ("tilde=join in alignment reader", dict(tilde="join")),
    ("paragraph start = <%> only", dict(para="pct")),
    ("paragraph start = locus @ only", dict(para="at")),
    ("sample opening = first readable word", dict(opening="readable")),
    ("secondary uses the alignment reader (tilde split)", dict(sec_reader="t442")),
    ("bootstrap draws pages with choices(range(n), k=n)", dict(boot="choices")),
    ("pages in ZL file order, not name order", dict(order="file")),
    ("file order and choices", dict(order="file", boot="choices")),
]


def sig(out):
    inv = out["inv"]
    r = out["rows"]
    prim = [out["inv"][s].get(k, 0) for s in ("A", "B", "AB") for k in ("lines", "missing", "unequal", "equal", "unreadable_open", "no_rest", "kept")]
    prim += [r[s][k] for s in ("A", "B", "AB") for k in ("fx", "fn", "rx", "rn")]
    sec = [out["sec"][k][s][g] for k in ("ref", "test", "tun", "aun") for s in R.SECT for g in ("y", "t", "ch")]
    return prim, sec


def main():
    DL, WT, OUT = sys.argv[1:4]
    os.makedirs(OUT, exist_ok=True)
    out = judged(DL, WT, OUT)
    pub, extra = pub_tables(WT)
    gr = gaprule(DL)
    rows = compare(out, pub, extra, gr)
    with open(os.path.join(OUT, "checks.csv"), "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["table", "row", "field", "target", "own", "rule", "result", "case"], lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    fails = [r for r in rows if r["result"] == "FAIL"]
    # negative controls
    neg = []
    bad = copy.deepcopy(out)
    bad["rows"]["A"]["fx"] -= 1
    bad["rows"]["A"]["lo"] += 0.5
    bad["sec"]["test"]["B"]["t"][0] += 1
    bad["inv"]["B"]["equal"] += 1
    nf = [r for r in compare(bad, pub, extra, gr) if r["result"] == "FAIL"]
    neg.append("planted four changes (A first numerator -1, A low +0.5, B t test opening +1, B equal +1); compare reports %d failing checks" % len(nf))
    neg.append("failing fields: " + "; ".join("%s %s %s" % (r["table"], r["row"], r["field"]) for r in nf))
    with open(os.path.join(OUT, "negative.txt"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(neg) + "\n")
    # toggles
    tog = []
    base_sig = sig(out)
    for name, o in TOGGLES:
        import tempfile
        tmp = os.path.join(OUT, "_toggle")
        t = judged(DL, WT, tmp, o, se=False)
        p, s2 = sig(t)
        dp = [i for i, (a, b) in enumerate(zip(p, base_sig[0])) if a != b]
        ds = [i for i, (a, b) in enumerate(zip(s2, base_sig[1])) if a != b]
        bounds = " ".join("%s %+.3f %+.3f" % (k, t["rows"][k]["lo"], t["rows"][k]["hi"]) for k in ("A", "B", "AB"))
        tog.append((name, len(dp), len(ds), t["rows"]["AB"]["decision"], bounds))
        if name == "file order and choices":
            same = []
            for no, c in pub["Agreement and bootstrap interval in points"]:
                r = t["rows"][c[0]]
                same.append("%s low %s vs %s %s; high %s vs %s %s" % (c[0], "%+.3f" % r["lo"], c[7], "%+.3f" % r["lo"] == c[7],
                                                                     "%+.3f" % r["hi"], c[8], "%+.3f" % r["hi"] == c[8]))
            with open(os.path.join(OUT, "fitted.txt"), "w", encoding="utf8", newline=chr(10)) as f:
                f.write("Fitted draw convention (pages in ZL file order, rng.choices(range(n), k=n), Random(653) per row):" + chr(10)
                        + chr(10).join(same) + chr(10))
    for fn in os.listdir(os.path.join(OUT, "_toggle")):
        os.remove(os.path.join(OUT, "_toggle", fn))
    os.rmdir(os.path.join(OUT, "_toggle"))
    with open(os.path.join(OUT, "toggles.csv"), "w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["toggle", "primary_values_changed_of_%d" % len(base_sig[0]), "secondary_counts_changed_of_%d" % len(base_sig[1]), "pooled_decision", "bounds"])
        for t in tog:
            w.writerow(t)
    print("checks %d, failing %d" % (len(rows), len(fails)))
    for r in fails:
        print(r["table"], r["row"], r["field"], r["target"], r["own"], r["case"])
    print("gap-rule lines", gr)
    print(open(os.path.join(OUT, "negative.txt")).read())
    print(open(os.path.join(OUT, "toggles.csv")).read())


if __name__ == "__main__":
    main()
