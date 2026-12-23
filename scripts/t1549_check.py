"""T1549: compare stage 2 recount with the logged T071/T045 values; write checks.csv.

usage: python3 -I -B t1549_check.py RESULTS_DIR
Reads RESULTS_DIR/stage2/stage2_*.csv. Tolerances as in plan.md.
"""
import sys, csv, math, os

D = sys.argv[1]
S2 = os.path.join(D, "stage2")
N_T, N_O = 5, 500   # target shuffle draws (read from the reviewed code), own draws


def load(n):
    return list(csv.DictReader(open(os.path.join(S2, "stage2_%s.csv" % n))))


def f(r, k):
    return float(r[k])


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


# printed targets: (t071 line, edge MI T045, T045 line, excess, within, R)
TARGET = {
    "Voynich A": ("va", 3, 3, "0.144", "+0.118", "1.401", "0.08"),
    "Voynich B": ("vb", 4, 4, "0.238", "+0.226", "1.631", "0.14"),
    "Timm generator": ("timm", 5, 5, "0.031", "+0.019", "1.513", "0.01"),
    "Latin": ("latin", 6, 6, "0.039", "+0.030", "0.703", "0.04"),
    "Italian": ("italian", 7, 7, "0.091", "+0.078", "0.847", "0.09"),
    "German": ("german", 8, 8, "0.086", "+0.074", "1.039", "0.07"),
    "Finnish": ("finnish", 9, 9, "0.039", "+0.029", "0.694", "0.04"),
    "Vietnamese": ("vietnamese", 10, 10, "0.192", "+0.147", "2.321", "0.06"),
}
LANGS5 = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
rows = []


def add(loader, text, qty, target, own, cls, tol, ok, where, note=""):
    rows.append(dict(loader=loader, text=text, quantity=qty, target=target, own=own, rule=cls,
                     tolerance=tol, result="pass" if ok else "FAIL", where=where if not ok else "", source=where, note=note))


def exact(loader, text, qty, target, val, nd, where):
    s = "%.*f" % (nd, val)
    add(loader, text, qty, target, "%.6f" % val, "exact", "printed digits", s == target.lstrip("+"), where)


def draw(loader, text, qty, target, val, tol, where, note=""):
    t = float(target)
    add(loader, text, qty, target, "%.6f" % val, "draw", "%.5f" % tol, abs(val - t) <= tol, where, note)


Rown = {}   # (loader, text) -> (R, SE_R)
for loader in ("logged-loader(braces deleted)", "committed-loader(braces kept)"):
    for text, (key, l71, l45, edge, exc, wi, r) in TARGET.items():
        nm = key
        if text.startswith("Voynich"):
            nm = key + ("_d" if loader.startswith("logged") else "")
        elif loader.startswith("committed"):
            continue   # non-Voynich texts do not depend on the brace loader
        row = load(nm)[0]
        sdv = f(row, "shuf500_sd")
        se_t, se_o = sdv / math.sqrt(N_T), sdv / math.sqrt(N_O)
        se = math.sqrt(se_t ** 2 + se_o ** 2)
        lab = loader if text.startswith("Voynich") else "all"
        exact(lab, text, "edge MI (bits)", edge, f(row, "edge_mi"), 3, "results/t045.md:%d" % l45)
        exact(lab, text, "within-word MI", wi, f(row, "within"), 3, "results/t071.md:%d" % l71)
        draw(lab, text, "edge MI excess", exc, f(row, "excess500"), 4 * se + 0.0005, "results/t071.md:%d" % l71,
             "own 500 draws; SE_t from 5 target draws")
        exact(lab + "/same seeds 0-4", text, "edge MI excess", exc, f(row, "excess5"), 3, "results/t071.md:%d" % l71)
        wv = f(row, "within")
        se_r = se / wv
        draw(lab, text, "R", r, f(row, "excess500") / wv, 4 * se_r + 0.005, "results/t071.md:%d" % l71)
        exact(lab + "/same seeds 0-4", text, "R", r, f(row, "R5"), 2, "results/t071.md:%d" % l71)
        Rown[(lab, text)] = (f(row, "excess500") / wv, se_r)

# control: target is one draw (seed 1)
c = load("control")
ex = [f(r, "excess5") for r in c]
wi = [f(r, "within") for r in c]
R = [f(r, "R5") for r in c]
n = len(c)
for qty, vals, tgt, nd, hd in (("edge MI excess", ex, "+0.488", 3, 0.0005), ("within-word MI", wi, "0.495", 3, 0.0005),
                               ("R", R, "0.98", 2, 0.005)):
    s = sd(vals)
    tol = 4 * math.sqrt(s * s + s * s / n) + hd
    draw("all", "Latin re-cut at random (control)", qty, tgt, mean(vals), tol, "results/t071.md:11",
         "mean of %d re-cuts; SD of one draw %.5f" % (n, s))
    s1 = vals[1]
    exact("all/same seed 1", "Latin re-cut at random (control)", qty, tgt, s1, nd, "results/t071.md:11")
ctl_R, ctl_sd = mean(R), sd(R)
ctl_R_seed1 = R[1]

# gates
gate_rows = []
for lab in ("logged-loader(braces deleted)", "committed-loader(braces kept)"):
    for L in "AB":
        text = "Voynich " + L
        r, se_r = Rown[(lab, text)]
        langs = {k: Rown[("all", k)] for k in LANGS5}
        kmax = max(langs, key=lambda k: langs[k][0])
        lmax, se_l = langs[kmax]
        thr_sc = 0.8 * ctl_R_seed1
        stream = r >= thr_sc
        word = r <= lmax
        m_sc = abs(r - thr_sc) <= 4 * math.sqrt(se_r ** 2 + (0.8 * ctl_sd) ** 2)
        m_wl = abs(r - lmax) <= 4 * math.sqrt(se_r ** 2 + se_l ** 2)
        logged = {"A": ("False", "True"), "B": ("False", "False")}[L]
        ln = 12 if L == "A" else 13
        for nm, val, lg, marg, thr in (("stream-cut gate", stream, logged[0], m_sc, thr_sc),
                                       ("word-like gate", word, logged[1], m_wl, lmax)):
            ok = str(val) == lg
            add(lab, text, nm, lg, "%s (R %.4f vs %.4f)" % (val, r, thr), "gate",
                "marginal" if marg else "clear", ok, "results/t071.md:%d" % ln,
                "max language R is %s" % kmax)

# claim: B above every language, A below the language maximum
for lab in ("logged-loader(braces deleted)", "committed-loader(braces kept)"):
    rb = Rown[(lab, "Voynich B")][0]
    above = all(rb > Rown[("all", k)][0] for k in LANGS5)
    add(lab, "Voynich B", "call: R above every language", "True", str(above), "call", "-", above, "results/t071.md:13")
    ra = Rown[(lab, "Voynich A")][0]
    inside = min(Rown[("all", k)][0] for k in LANGS5) <= ra <= max(Rown[("all", k)][0] for k in LANGS5)
    add(lab, "Voynich A", "call: R inside language range", "True", str(inside), "call", "-", inside, "results/t071.md:12")
    add(lab, "control", "call: control R near 1 (>= 0.9)", "True", "%.4f" % ctl_R, "call", "-", ctl_R >= 0.9, "results/t071.md:11")

keys = ["loader", "text", "quantity", "target", "own", "rule", "tolerance", "result", "where", "source", "note"]
with open(os.path.join(D, "checks.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
npass = sum(1 for r in rows if r["result"] == "pass")
print("checks", len(rows), "pass", npass, "fail", len(rows) - npass)
for r in rows:
    if r["result"] == "FAIL":
        print("FAIL", r["loader"], r["text"], r["quantity"], r["target"], r["own"], r["where"])
