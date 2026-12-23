"""T1109: compare the recount (pass1, pass2) with T774's published values. Standard library only.

usage: t1109_checks.py IVTFF_DIR RESULTS_DIR
"""
import sys, os, re, json, csv, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1109_recount as R

ivtff, res = sys.argv[1], sys.argv[2]

# published: results/t774/README.md, t774.md, F865 and gate_*.json / score_*.json
PUB = {
    "ZL3b": dict(units=442, breaks=514, nomark=1, notgal=70, l2unread=1, A=102, B=340, pages=144, one=71,
                 O=56, E=56.41, ratio=0.99, lo=0.86, hi=1.12, p=0.5896, cut=64, nmean=56.4238, nsd=3.96,
                 cn=2119, cO=504, cE=310.1, cratio=1.63, clo=1.53, chi=1.72, pairO=[29, 19, 2, 2, 2, 1, 1],
                 pairE=[27.7, 20.8, 1.2, 2.4, 1.9, 1.6, 0.7], cpairO=[63, 89, 89, 106, 66, 49, 42],
                 cpairE=[43.4, 59.2, 51.3, 67.7, 48.8, 17.3, 22.3], gate=20,
                 sub=dict(A=(102, 13, 12.5, 1.04, 0.5029, 0.89, 1.24), B=(340, 43, 43.9, 0.98, 0.6417, 0.82, 1.14))),
    "IT2a": dict(units=434, breaks=548, nomark=0, notgal=100, l2unread=2, A=97, B=337, pages=143, one=71,
                 O=57, E=55.98, ratio=1.02, lo=0.89, hi=1.14, p=0.4468, cut=63, nmean=None, nsd=3.68,
                 cn=2058, cO=491, cE=301.8, cratio=1.63, clo=1.53, chi=1.72, pairO=[33, 17, 1, 2, 2, 1, 1],
                 pairE=[29.9, 18.5, 1.1, 2.5, 1.7, 1.6, 0.7], cpairO=[60, 85, 89, 104, 66, 46, 41],
                 cpairE=[41.2, 57.3, 51.5, 67.3, 46.8, 16.3, 21.4], gate=19,
                 sub=dict(A=(97, 13, 13.0, 1.00, 0.7474, 0.88, 1.12), B=(337, 44, 43.0, 1.02, 0.4379, 0.86, 1.18))),
}
rows = []


def add(pas, rd, name, pub, got, tol, status, where=""):
    rows.append([pas, rd, name, pub, got, tol, status, where])


def exact_row(pas, rd, name, pub, got, where=""):
    add(pas, rd, name, pub, got, "exact", "ok" if pub == got else "FAIL", "" if pub == got else where)


def dec_row(pas, rd, name, pub, got, nd, where=""):
    ok = round(got + 1e-12, nd) == round(pub, nd)
    add(pas, rd, name, pub, "%.*f" % (nd + 1, got), "to %d dp" % nd, "ok" if ok else "FAIL", "" if ok else where)


def mc_row(pas, rd, name, pub, got, se):
    ok = abs(got - pub) <= 3 * se
    add(pas, rd, name, pub, "%.4f" % got, "3 MC SE = %.4f" % (3 * se), "ok" if ok else "FAIL", "" if ok else "outside 3 MC SE")


def interval_se(units, seeds=40):
    _, _, _, _, _, pp = R.exact(units)
    lo, hi = [], []
    for s in range(seeds):
        bs = R.bootstrap(pp, 2000, random.Random(70000 + s))
        a, b = R.central(bs)
        lo.append(a)
        hi.append(b)
    sd = lambda x: (sum((v - sum(x) / len(x)) ** 2 for v in x) / (len(x) - 1)) ** 0.5
    return sd(lo), sd(hi)


def load_units(path):
    out = []
    with open(path) as f:
        next(f)
        for ln in f:
            pg, lid, up, lo, lang = ln.rstrip("\n").split("\t")
            out.append((int(pg), up, lo, lang, lid))
    return out


def line_no(path, lid):
    key = "<%s," % lid
    with open(path, encoding="latin-1") as f:
        for i, ln in enumerate(f, 1):
            if ln.startswith(key):
                return i
    return 0


for pas in ("pass1", "pass2"):
    R.PCT = "rank" if pas == "pass2" else "interp"
    data = json.load(open(os.path.join(res, pas, "results.json")))
    for rd in ("ZL3b", "IT2a"):
        d, p = data[rd], PUB[rd]
        f = "dl/ivtff/%s-n.txt" % rd
        a, c, g = d["across"], d["control"], d["gate"]
        exact_row(pas, rd, "same-page breaks", p["breaks"], d["drops"]["same-page breaks"], f)
        exact_row(pas, rd, "no paragraph mark", p["nomark"], d["drops"]["no paragraph mark"], f)
        exact_row(pas, rd, "head not a gallows", p["notgal"], d["drops"]["head not a gallows"], f)
        exact_row(pas, rd, "line 2 opener unreadable", p["l2unread"], d["drops"]["line 2 unreadable"], f)
        exact_row(pas, rd, "units", p["units"], d["units"], f)
        exact_row(pas, rd, "Currier A units", p["A"], d["by_language"].get("A", 0), f)
        exact_row(pas, rd, "Currier B units", p["B"], d["by_language"].get("B", 0), f)
        exact_row(pas, rd, "pages with a unit", p["pages"], a["pages"], f)
        exact_row(pas, rd, "pages with one unit", p["one"], d["pages_with_one_unit"], f)
        exact_row(pas, rd, "observed seven-pair total O", p["O"], a["O"], f)
        dec_row(pas, rd, "expected E", p["E"], a["E"], 1)
        dec_row(pas, rd, "O/E across the head", p["ratio"], a["ratio"], 2)
        exact_row(pas, rd, "per-pair O across the head", str(p["pairO"]), str(a["pairO"]), f)
        exact_row(pas, rd, "per-pair E across the head (1 dp)", str(p["pairE"]), str([round(v + 1e-9, 1) for v in a["pairE"]]), f)
        exact_row(pas, rd, "control units", p["cn"], c["units"], f)
        exact_row(pas, rd, "control O", p["cO"], c["O"], f)
        dec_row(pas, rd, "control E", p["cE"], c["E"], 1)
        dec_row(pas, rd, "control O/E", p["cratio"], c["ratio"], 2)
        exact_row(pas, rd, "control per-pair O", str(p["cpairO"]), str(c["pairO"]), f)
        exact_row(pas, rd, "control per-pair E (1 dp)", str(p["cpairE"]), str([round(v + 1e-9, 1) for v in c["pairE"]]), f)
        add(pas, rd, "control passes (p < .05, O/E > 1)", "yes", "yes" if c["p"] < .05 and c["ratio"] > 1 else "no", "rule", "ok" if c["p"] < .05 and c["ratio"] > 1 else "FAIL", "")
        mc_row(pas, rd, "p across the head", p["p"], a["p"], a["p_mc_se"])
        exact_row(pas, rd, "p<.05 cut (exchange draws)", p["cut"], a["cut"], "")
        mc_row(pas, rd, "null SD (draws; exact SD %.3f)" % a["exact_null_sd"], p["nsd"], a["draw_null_sd"], a["draw_null_sd"] / (2 * 9999) ** 0.5)
        if p["nmean"]:
            mc_row(pas, rd, "null mean (draws; exact %.4f)" % a["E"], p["nmean"], a["draw_null_mean"], a["draw_null_sd"] / 100)
        slo, shi = d["across_interval_mc_se"]
        mc_row(pas, rd, "interval low", p["lo"], a["interval"][0], max(slo, 0.005))
        mc_row(pas, rd, "interval high", p["hi"], a["interval"][1], max(shi, 0.005))
        add(pas, rd, "gate completed of 20", "20", g["completed"], "need >= 16", "ok" if g["completed"] >= 16 else "FAIL", "")
        add(pas, rd, "gate detected of 20 (draw-based; published %d)" % p["gate"], p["gate"], g["detected"], "need >= 16", "ok" if g["detected"] >= 16 else "FAIL", "")
        add(pas, rd, "gate exact per-copy detection / P(>=16 of 20)", "", "%.4f / %.4f" % (g["exact_detect_prob_per_copy"], g["exact_prob_16_of_20"]), "", "info", "")
        for lang in ("A", "B"):
            s = d.get("across_" + lang)
            if not s:
                continue
            pu, pO, pE, pr, pp, plo, phi = p["sub"][lang]
            fname = os.path.join(res, pas, "units_%s.tsv" % rd)
            sub_units = [u for u in load_units(fname) if u[3] == lang]
            slo, shi = interval_se(sub_units)
            exact_row(pas, rd, "%s units/O" % lang, "%d/%d" % (pu, pO), "%d/%d" % (s["units"], s["O"]), f)
            dec_row(pas, rd, "%s E" % lang, pE, s["E"], 1)
            dec_row(pas, rd, "%s O/E" % lang, pr, s["ratio"], 2)
            mc_row(pas, rd, "%s p" % lang, pp, s["p"], s["p_mc_se"])
            mc_row(pas, rd, "%s interval low" % lang, plo, s["interval"][0], max(slo, 0.005))
            mc_row(pas, rd, "%s interval high" % lang, phi, s["interval"][1], max(shi, 0.005))

# concrete cases: units that differ between the plain reading and the reviewed conventions
cases = []
for rd in ("ZL3b", "IT2a"):
    f = os.path.join(ivtff, rd + "-n.txt")
    u1 = {u[4]: u for u in load_units(os.path.join(res, "pass1", "units_%s.tsv" % rd))}
    u2 = {u[4]: u for u in load_units(os.path.join(res, "pass2", "units_%s.tsv" % rd))}
    lines = open(f, encoding="latin-1").read().split("\n")
    for lid in sorted(set(u1) ^ set(u2), key=lambda s: (int(re.match(r"f(\d+)", s).group(1)), s)):
        n = line_no(f, lid)
        head = ""
        for k in range(n - 2, max(n - 40, 0), -1):
            if "<%>" in lines[k]:
                head = lines[k][:90].strip()
                break
        where = "plain reading has it" if lid in u1 else "reviewed conventions have it"
        cases.append((rd, lid, "dl/ivtff/%s-n.txt:%d" % (rd, n), where, head))

for r in rows:
    if r[6] == "FAIL":
        if r[0] == "pass1":
            r[7] = "results/t1109/cases.csv; unstated steps at scripts/t760_heads.py:23,33,56 and scripts/t762_rerun.py:58,65"
        elif "interval" in r[2]:
            r[7] = "results/t1109/seed774.csv:3 (exploratory); scripts/t767_head.py:121"
with open(os.path.join(res, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["pass", "reading", "check", "published", "recount", "tolerance", "status", "failing_case"])
    w.writerows(rows)
with open(os.path.join(res, "cases.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["reading", "line 2 locus", "file:line", "unit present only in", "paragraph head line"])
    w.writerows(cases)
for pas in ("pass1", "pass2"):
    fl = [r for r in rows if r[0] == pas and r[6] == "FAIL"]
    print(pas, "checks", sum(1 for r in rows if r[0] == pas), "fail", len(fl))
    for r in fl:
        print("  ", r[1], r[2], r[3], r[4])
print("cases", len(cases))
