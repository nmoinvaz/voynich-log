"""T1428: compare recount CSVs with results/t049.md. usage: t1428_checks.py RESULTS_DIR T049_MD
Reads pass1_*.csv / pass2_*.csv from RESULTS_DIR (counts only), writes checks.csv. Standard library only."""
import csv
import os
import re
import sys
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP

CRIT = Fraction(20515, 1000)  # chi-square 5 df, p = .001
JUDGE = "pass2_R_bracedrop"   # logged-era loader
BESIDE = ["pass2_R", "pass1_P0", "pass1_P0_bracedrop"]


def r(fr, nd):
    return Decimal(fr.numerator) / Decimal(fr.denominator)


def rd(fr, nd):
    return str((Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def targets(md):
    t, lang, n = {}, None, 0
    for ln, line in enumerate(open(md, encoding="utf-8"), 1):
        m = re.match(r"\*\*Voynich ([AB])\*\*: (\d+) adjacent one-off pairs, (\d+) pairs 10-50 apart; chi-square ([\d.]+) on 5 df", line)
        if m:
            lang = m[1]
            t[lang] = dict(adj=int(m[2]), far=int(m[3]), chi=m[4], ref=ln, rows=[])
            continue
        m = re.match(r"\| ((?:sub|indel) at \w+) \| ([\d.]+)% \| ([\d.]+)% \| ([\d.]+) \|", line)
        if m and lang:
            t[lang]["rows"].append((m[1], m[2], m[3], m[4], ln))
    return t


def read(path):
    out = {}
    for ln, line in enumerate(open(path), 1):
        p = line.rstrip("\n").split(",")
        if p[0] == "lang":
            cur = p[1]
            out[cur] = dict(adj=int(p[7]), far=int(p[9]), chi=Fraction(p[11]), rows={}, order=[], ref=ln)
        elif p[0] == "row":
            out[p[1]]["rows"][p[2]] = (int(p[3]), int(p[4]), ln)
            out[p[1]]["order"].append(p[2])
    return out


def chi(adj, far, keys):
    ta, tf = sum(adj), sum(far)
    tot = ta + tf
    x = Fraction(0)
    for a, f in zip(adj, far):
        c = a + f
        ea, ef = Fraction(ta * c, tot), Fraction(tf * c, tot)
        x += (a - ea) ** 2 / ea + (f - ef) ** 2 / ef
    return x


def main():
    res, md = sys.argv[1], sys.argv[2]
    tgt = targets(md)
    mdname = "results/t049.md"
    rows = []
    for name in [JUDGE] + BESIDE:
        path = os.path.join(res, name + ".csv")
        own = read(path)
        decides = "yes" if name == JUDGE else "no"
        fname = "results/t1428/" + name + ".csv"
        for L in "AB":
            o, t = own[L], tgt[L]
            keys = [k for k in o["rows"] if sum(o["rows"][k][:2]) >= 10]
            ref = f"{fname}:{o['ref']}"

            def add(check, item, target, mine, match, oref, tref):
                res_ = "info" if "flag" in check else ("match" if match else "FAIL")
                rows.append([name, decides, check, L, item, target, mine, res_, oref, tref])
            add("count", "adjacent pairs", t["adj"], o["adj"], o["adj"] == t["adj"], ref, f"{mdname}:{t['ref']}")
            add("count", "far pairs", t["far"], o["far"], o["far"] == t["far"], ref, f"{mdname}:{t['ref']}")
            ta, tf = o["adj"], o["far"]
            for (typ, sa, sf, rat, tl) in t["rows"]:
                a, f, ol = o["rows"][typ]
                shA, shF = Fraction(a * 100, ta), Fraction(f * 100, tf)
                oref = f"{fname}:{ol}"
                add("share adjacent", typ, sa, rd(shA, 1), rd(shA, 1) == sa, oref, f"{mdname}:{tl}")
                add("share far", typ, sf, rd(shF, 1), rd(shF, 1) == sf, oref, f"{mdname}:{tl}")
                ratio = shA / shF
                ratio2 = Fraction(Decimal(rd(shA, 1))) / Fraction(Decimal(rd(shF, 1)))
                add("ratio", typ, rat, rd(ratio, 2), rd(ratio, 2) == rat, oref, f"{mdname}:{tl}")
                if rd(ratio, 2) != rd(ratio2, 2):
                    add("ratio (from rounded shares, flag)", typ, rat, rd(ratio2, 2), rd(ratio2, 2) == rat, oref, f"{mdname}:{tl}")
            x = chi([o["rows"][k][0] for k in keys], [o["rows"][k][1] for k in keys], keys)
            add("chi-square (5 df)", "2x6 table", t["chi"], rd(x, 1), rd(x, 1) == t["chi"], ref, f"{mdname}:{t['ref']}")
            torder = [x[0] for x in t["rows"]]
            order = sorted(keys, key=lambda k: (-Fraction(o["rows"][k][0], ta), ["sub at start", "sub at mid", "sub at end", "indel at start", "indel at mid", "indel at end"].index(k)))
            add("row order", "by adjacent share", ">".join(torder), ">".join(order), order == torder, ref, f"{mdname}:{t['ref']}")
            ratios = [Fraction(o["rows"][k][0] * tf, o["rows"][k][1] * ta) for k in keys]
            call = x < CRIT and all(Fraction(1, 2) < q < 2 for q in ratios)
            add("call", "not adjacency-specific (chi2<20.515, ratios in .5-2)", "not specific", "not specific" if call else "specific", call, ref, f"{mdname}:{t['ref']}")
    with open(os.path.join(res, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "decides", "check", "lang", "item", "target", "own", "result", "own_ref", "target_ref"])
        w.writerows(rows)
    for name in [JUDGE] + BESIDE:
        sub = [x for x in rows if x[0] == name]
        print(name, "checks", len(sub), "fail", sum(1 for x in sub if x[7] == "FAIL"))


main()
