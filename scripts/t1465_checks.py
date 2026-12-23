"""T1465: compare the recount logs with the logged values; writes checks.csv.  usage: t1465_checks.py <results/t1465>"""
import sys, re, math, csv, os
R = sys.argv[1]
keep = open(os.path.join(R, "run_braces_keep.log")).read()
stream = open(os.path.join(R, "run_stream.log")).read()
rows = []


def L(fname, text, pat):
    for i, l in enumerate(text.split("\n"), 1):
        if re.search(pat, l):
            return "%s:%d" % (fname, i)
    return fname + ":?"


def add(group, item, target, own, tol, ok, where):
    rows.append([group, item, target, own, tol, "match" if ok else "FAIL", where])


def num(s):
    return math.inf if s == "inf" else float(s)


# deciding: counts
m = re.search(r"ZL: commas after locus (\d+); lines \d+; scored gaps (\d+) A (\d+) B (\d+); short paragraph-final gaps (\d+)", keep)
zl = list(map(int, m.groups()))
m = re.search(r"IT2a: commas after locus (\d+); lines \d+; scored gaps (\d+) A (\d+) B (\d+); short paragraph-final gaps (\d+)", keep)
it = list(map(int, m.groups()))
W = L("run_braces_keep.log", keep, r"^ZL: commas") + "," + L("run_braces_keep.log", keep, r"^IT2a: commas")
D = "deciding"
for lab, tgt, own in (("ZL commas after locus", 2749, zl[0]), ("IT2a commas after locus", 0, it[0]),
                      ("ZL gaps A+B", 19465, zl[1]), ("ZL gaps A", 4834, zl[2]), ("ZL gaps B", 14631, zl[3]), ("ZL short paragraph-final gaps", 825, zl[4]),
                      ("IT2a gaps A+B", 18836, it[1]), ("IT2a gaps A", 4389, it[2]), ("IT2a gaps B", 14447, it[3]), ("IT2a short paragraph-final gaps", 755, it[4])):
    add(D, lab, tgt, own, "exact", tgt == own, W)

# control counts
def pooled_tol(t, o, n=10):
    pbar = (t + o + 1) / (2 * n + 2)
    se = math.sqrt(2 * pbar * (1 - pbar) / n)
    return 4 * se * n + .5  # in counts, plus half the last printed digit (1 run)

lc = re.search(r"Supported out of 10 \(ZL\): T418d negative (\d+); T418d2 negative (\d+), squeeze plant (\d+), position-only plant (\d+)", keep)
own = list(map(int, lc.groups()))
sc = re.search(r"T418d2 supported out of 10 \(ZL\): \{'negative': (\d+), 'squeeze plant': (\d+), 'position-only plant': (\d+)\}", stream)
sown = list(map(int, sc.groups()))
sd = re.search(r"T418d negative: OR k1 range ([\d.]+) to ([\d.]+); supported (\d+) of 10", stream)
for lab, tgt, o, w in (("T418d negative supported of 10", 3, own[0], L("run_braces_keep.log", keep, r"^Supported out of 10")), ("T418d2 negative supported of 10", 0, own[1], L("run_braces_keep.log", keep, r"^Supported out of 10")),
                       ("T418d2 squeeze plant supported of 10", 7, own[2], L("run_braces_keep.log", keep, r"^Supported out of 10")), ("T418d2 position-only plant supported of 10", 0, own[3], L("run_braces_keep.log", keep, r"^Supported out of 10"))):
    t = pooled_tol(tgt, o)
    add(D, lab + " (own seeds)", tgt, o, "within %.1f runs (pooled rule)" % t, abs(tgt - o) <= t, w)
for lab, tgt, o in (("T418d negative supported of 10", 3, int(sd.group(3))), ("T418d2 negative supported of 10", 0, sown[0]),
                    ("T418d2 squeeze plant supported of 10", 7, sown[1]), ("T418d2 position-only plant supported of 10", 0, sown[2])):
    add(D, lab + " (reviewed seeds)", tgt, o, "exact", tgt == o, L("run_stream.log", stream, r"supported out of 10"))
add(D, "T418d negative OR k1 range", "1.38 to 1.57", "%s to %s" % (sd.group(1), sd.group(2)), "exact", (sd.group(1), sd.group(2)) == ("1.38", "1.57"), L("run_stream.log", stream, r"T418d negative: OR k1 range"))
it10 = re.search(r"IT2a supported out of 10: \{'negative': (\d+), 'squeeze plant': (\d+), 'position-only plant': (\d+)\}", keep)
for lab, o in zip(("IT2a negative", "IT2a squeeze plant", "IT2a position-only plant"), it10.groups()):
    add(D, lab + " supported of 10 (degenerate inf rows)", 10, int(o), "exact", int(o) == 10, L("run_braces_keep.log", keep, r"^IT2a supported out of 10"))
# call
fail_d = own[0] > 1 or int(sd.group(3)) > 1
fail_d2 = sown[1] < 8
add(D, "T418d call: control-failed (negative > 1 of 10)", "control-failed", "control-failed" if fail_d else "pass", "call", fail_d, L("run_stream.log", stream, r"T418d negative: OR k1 range"))
add(D, "T418d2 call: control-failed (squeeze plant < 8 of 10)", "control-failed", "control-failed" if fail_d2 else "pass", "call", fail_d2, L("run_stream.log", stream, r"T418d2 supported out of 10"))

# exploratory rows from the stream pass: exact
E = "exploratory"
tg = {"Voynich ZL A+B": "OR k1 2.24 (1.68 to 3.01) OR k2 1.03 (0.78 to 1.32) hi/lo 2.44 / 1.87 ratio 1.30 (0.56 to 2.91)",
      "Voynich ZL A": "OR k1 2.66 (1.40 to 5.82) OR k2 0.80 (0.40 to 1.63) hi/lo 2.27 / 1.54 ratio 1.47 (0.26 to inf)",
      "Voynich ZL B": "OR k1 2.16 (1.58 to 3.02) OR k2 1.06 (0.78 to 1.41) hi/lo 2.49 / 1.93 ratio 1.29 (0.53 to 3.12)"}
for k, t in tg.items():
    m = re.search(re.escape(k) + r": gaps \d+ (OR k1.*)", stream)
    own = m.group(1)
    add(E, k + " ORs and intervals (reviewed seeds)", t, own, "exact", t == own, L("run_stream.log", stream, re.escape(k) + ": gaps"))
# own-seed code pass vs target, intervals with SE rule
se = {}
for m in re.finditer(r"SE_own of (\w+) over 5 seeds: ([\d.]+) \(mean ([\d.]+)\)", keep):
    se[m.group(1)] = (float(m.group(2)), float(m.group(3)))
vz = re.search(r"\| Voynich ZL, A\+B \(scored\) \| 19465 \| ([\d.]+) / ([\d.]+) / ([\d.]+) \| ([\d.]+) \(([\d.]+) to ([\d.]+)\) \| ([\d.]+) \(([\d.]+) to ([\d.]+)\) \| ([\d.]+) / ([\d.]+) \| ([\d.]+) \(([\d.]+) to ([\d.]+)\)", keep)
g = list(map(float, vz.groups()))
for lab, tgt, o in (("rate mid", .070, g[0]), ("rate k2", .076, g[1]), ("rate k1", .130, g[2]), ("OR k1", 2.24, g[3]), ("OR k2", 1.03, g[6]),
                    ("OR k1 hi", 2.44, g[9]), ("OR k1 lo", 1.87, g[10]), ("hi/lo ratio", 1.30, g[11])):
    add(E, "own-seed " + lab, tgt, o, "exact (3 digits)", abs(tgt - o) < .0005 + 1e-9 if lab.startswith("rate") else abs(tgt - o) < .005 + 1e-9, L("run_braces_keep.log", keep, r"Voynich ZL, A\+B \(scored\)"))
for lab, tgt, o, key in (("OR k1 lower end", 1.68, g[4], "k1_lo"), ("OR k1 upper end", 3.01, g[5], "k1_hi"), ("OR k2 lower end", .78, g[7], "k2_lo"), ("OR k2 upper end", 1.32, g[8], "k2_hi"),
                         ("ratio lower end", .56, g[12], "ratio_lo"), ("ratio upper end", 2.91, g[13], "ratio_hi")):
    s = se[key][0]
    tol = 4 * math.sqrt(2) * s + .005
    add(E, "own-seed " + lab, tgt, o, "%.3f (4 SE_diff + .005)" % tol, abs(tgt - o) <= tol, L("run_braces_keep.log", keep, r"Voynich ZL, A\+B \(scored\)"))
add(E, "short paragraph-final lines ZL rate mid / k1", ".098 / .088", re.search(r"short paragraph-final lines ZL: gaps \d+, uncertain rate mid ([\d.]+) k1 ([\d.]+)", keep).expand(r"\1 / \2").replace("0.", "."), "exact",
    re.search(r"short paragraph-final lines ZL: gaps \d+, uncertain rate mid ([\d.]+) k1 ([\d.]+)", keep).groups() == ("0.098", "0.088"), L("run_braces_keep.log", keep, r"^short paragraph-final lines ZL"))
m = re.search(r"\| IT2a negative, run 1 \| 18836 \|.*\| (\S+ \(inf to inf\)) \| (\w+) \|$", keep, re.M)
add(E, "IT2a negative run 1 hi/lo ratio printed", "nan (inf to inf)", m.group(1), "exact", m.group(1) == "nan (inf to inf)", L("run_braces_keep.log", keep, r"IT2a negative, run 1"))
with open(os.path.join(R, "checks.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["group", "item", "logged", "recount", "tolerance", "result", "where (file:line is the log row)"])
    w.writerows(rows)
print(len(rows), "rows;", sum(r[5] == "FAIL" for r in rows), "fail")
for r in rows:
    if r[5] == "FAIL": print(r)
