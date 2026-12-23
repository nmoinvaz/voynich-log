"""T1465: independent recount of T418d / T418d2 (squeezed spaces near the right margin).
usage: t1465_recount.py <ivtff dir> <out dir> [convention]   (standard library only)
convention: first | code   (first = plan.md choices; code = conventions found in the reviewed code)
"""
import sys, os, math, random, collections, statistics, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1465_parse import load, paragraph_lines, build_gaps

DATA, OUT = sys.argv[1], sys.argv[2]
CONV = sys.argv[3] if len(sys.argv) > 3 else "first"
EXTRA = int(os.environ.get("T1465_EXTRA", "200"))
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "run.log" if CONV == "first" else "run_%s.log" % CONV), "w")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.write(s + "\n")
    LOG.flush()


OPT = dict(keep_braces=False, D_space=False, minw=5, cap=8)
DROP_FIRST = True
if CONV == "code":
    exec(open(os.path.join(OUT, "code_conv.py")).read())


def fmt_or(x):
    return "inf" if x == math.inf else ("nan" if x != x else "%.2f" % x)


# ---------- data
def prep(fname):
    pages, order = load(os.path.join(DATA, fname), OPT)
    lines = paragraph_lines(pages, order, OPT)
    allg = build_gaps(lines, OPT)
    return pages, order, lines, allg


def scored(allg):
    return [g for g in allg if not g["final"] and g["pos"] in ("k1", "k2", "mid") or
            (not DROP_FIRST and not g["final"] and g["pos"] == "first")]


def fill_class(gaps):
    """hi = line glyph length at or above the page median over its scored lines."""
    per = collections.defaultdict(dict)
    for g in gaps:
        per[g["page"]][g["line"]] = g["glen"]
    med = {p: statistics.median(v.values()) for p, v in per.items()}
    for g in gaps:
        g["hi"] = g["glen"] >= med[g["page"]]


# ---------- Mantel-Haenszel
def mh_tables(gaps, target, strata, filt=None):
    """{page: {stratum: [a,b,c,d]}}: target gaps (u,clear) against mid gaps (u,clear)."""
    T = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
    for g in gaps:
        if filt and not filt(g):
            continue
        if g["pos"] == target:
            k = 0 if g["u"] else 1
        elif g["pos"] == "mid":
            k = 2 if g["u"] else 3
        else:
            continue
        key = (g["page"], g["L"], g["R"], g["len"]) if strata == "page" else (g["L"], g["R"], g["len"])
        T[g["page"]][key][k] += 1
    return T


def mh_value(tabs, weights=None):
    pooled = collections.defaultdict(lambda: [0, 0, 0, 0])
    for p, st in tabs.items():
        w = 1 if weights is None else weights.get(p, 0)
        if not w:
            continue
        for k, t in st.items():
            q = pooled[k]
            q[0] += w * t[0]; q[1] += w * t[1]; q[2] += w * t[2]; q[3] += w * t[3]
    num = den = 0.0
    for t in pooled.values():
        n = t[0] + t[1] + t[2] + t[3]
        if n < 2:
            continue
        num += t[0] * t[3] / n
        den += t[1] * t[2] / n
    if den == 0:
        return math.inf if num > 0 else float("nan")
    return num / den


def page_contrib(tabs):
    """for page-level strata: per page (num, den)."""
    out = {}
    for p, st in tabs.items():
        num = den = 0.0
        for t in st.values():
            n = t[0] + t[1] + t[2] + t[3]
            if n < 2:
                continue
            num += t[0] * t[3] / n
            den += t[1] * t[2] / n
        out[p] = (num, den)
    return out


def ratio(num, den):
    if den == 0:
        return math.inf if num > 0 else float("nan")
    return num / den


def boot_idx(pages, rng):
    return [pages[rng.randrange(len(pages))] for _ in pages]


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    i = q * (len(xs) - 1)
    lo = int(math.floor(i)); hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def ci(vals):
    v = [x for x in vals if x == x]
    if not v:
        return (float("nan"), float("nan"))
    return pct(v, .025), pct(v, .975)


def stats(gaps, strata, nboot, rng, want_fill=True):
    """OR k1, OR k2, hi/lo, with page-resampled intervals."""
    pages = sorted({g["page"] for g in gaps})
    specs = {"k1": ("k1", None), "k2": ("k2", None)}
    if want_fill:
        specs["k1hi"] = ("k1", lambda g: g["hi"])
        specs["k1lo"] = ("k1", lambda g: not g["hi"])
    tabs = {n: mh_tables(gaps, t, strata, f) for n, (t, f) in specs.items()}
    pt = {n: mh_value(tabs[n]) for n in tabs}
    pt["ratio"] = pt["k1hi"] / pt["k1lo"] if want_fill and pt["k1lo"] not in (0, math.inf) else float("nan")
    contrib = {n: page_contrib(tabs[n]) for n in tabs} if strata == "page" else None
    draws = {n: [] for n in list(specs) + ["ratio"]}
    for _ in range(nboot):
        sample = boot_idx(pages, rng)
        w = collections.Counter(sample)
        vals = {}
        for n in specs:
            if contrib is not None:
                nu = sum(contrib[n].get(p, (0, 0))[0] * c for p, c in w.items())
                de = sum(contrib[n].get(p, (0, 0))[1] * c for p, c in w.items())
                vals[n] = ratio(nu, de)
            else:
                vals[n] = mh_value(tabs[n], w)
            draws[n].append(vals[n])
        if want_fill:
            lo = vals["k1lo"]
            draws["ratio"].append(vals["k1hi"] / lo if lo not in (0, math.inf) and lo == lo else float("nan"))
    out = {}
    for n in draws:
        out[n] = (pt[n],) + (ci(draws[n]) if nboot else (float("nan"), float("nan")))
    return out


def rates(gaps):
    c = collections.defaultdict(lambda: [0, 0])
    for g in gaps:
        c[g["pos"]][0] += g["u"]
        c[g["pos"]][1] += 1
    return {k: (v[0] / v[1] if v[1] else float("nan")) for k, v in c.items()}, {k: v[1] for k, v in c.items()}


def reading(st):
    o, lo, _ = st["k1"]
    r = st["ratio"]
    if o == math.inf or (lo == lo and lo > 1 and r[1] > 1):
        return "supported"
    return "undecided"


def row(label, gaps, strata, nboot, rng):
    st = stats(gaps, strata, nboot, rng)
    r, n = rates(gaps)
    f = lambda t: "%s (%s to %s)" % (fmt_or(t[0]), fmt_or(t[1]), fmt_or(t[2]))
    say("| %s | %d | %.3f / %.3f / %.3f | %s | %s | %s / %s | %s | %s |" % (
        label, len(gaps), r.get("mid", float("nan")), r.get("k2", float("nan")), r.get("k1", float("nan")),
        f(st["k1"]), f(st["k2"]), fmt_or(st["k1hi"][0]), fmt_or(st["k1lo"][0]), f(st["ratio"]), reading(st)))
    return st


# ---------- controls
def shuffle_marks(gaps, rng):
    groups = collections.defaultdict(list)
    for i, g in enumerate(gaps):
        groups[(g["page"], g["L"], g["R"], g["len"])].append(i)
    new = [g["u"] for g in gaps]
    for k in sorted(groups):
        idx = groups[k]
        vals = [gaps[i]["u"] for i in idx]
        rng.shuffle(vals)
        for i, v in zip(idx, vals):
            new[i] = v
    return [dict(g, u=v) for g, v in zip(gaps, new)]


def plant(gaps, d, mode, rng):
    out = []
    for g in gaps:
        u = g["u"]
        if g["pos"] == "k1" and not u and (mode == "pos" or g["hi"]) and rng.random() < d:
            u = True
        out.append(dict(g, u=u))
    return out


def calibrate(gaps, mode, target, rng):
    base = [shuffle_marks(gaps, rng) for _ in range(3)]
    def val(d):
        v = []
        for b in base:
            pb = plant(b, d, mode, rng)
            tabs = mh_tables(pb, "k1", "page", (lambda g: g["hi"]) if mode == "hi" else None)
            v.append(mh_value(tabs))
        return statistics.mean(math.log(x) for x in v)
    lo, hi = 0.0, 0.6
    for _ in range(9):
        mid = (lo + hi) / 2
        if val(mid) < math.log(target):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------- main
say("# T1465 run, convention=%s, options=%s drop_first=%s" % (CONV, OPT, DROP_FIRST))
ZLp = os.path.join(DATA, "ZL3b-n.txt")
res = {}
for name, fname in (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
    pages, order, lines, allg = prep(fname)
    # comma count after the locus
    ncom = 0
    for p in order:
        for ln in pages[p]["lines"]:
            ncom += ln["text"].count(",")
    sc = scored(allg)
    fill_class(sc)
    fin = [g for g in allg if g["final"]]
    res[name] = dict(sc=sc, fin=fin, ncom=ncom, pages=pages, order=order)
    ab = collections.Counter(g["lang"] for g in sc)
    say("%s: commas after locus (all text lines) %d; scored gaps %d A %d B %d; paragraph-final-line gaps %d; pages %d" % (
        name, ncom, len(sc), ab["A"], ab["B"], len(fin), len({g['page'] for g in sc})))

rng = random.Random(1465)
Z = res["ZL"]["sc"]
# calibrate plants
dq = calibrate(Z, "hi", 2.44, random.Random(14650))
dp = calibrate(Z, "pos", 2.1, random.Random(14651))
say("plant probabilities: squeeze (hi-fill k1) d=%.3f, position-only d=%.3f" % (dq, dp))

HEAD = "| Text | Gaps | rate mid / k2 / k1 | OR k1 (CI) | OR k2 (CI) | OR k1 hi / lo | hi/lo ratio (CI) | Reading |\n|---|---:|---|---|---|---|---|---|"
say("\n## Controls first, ZL, 10 runs, 500 page draws")
say(HEAD)
cnt = collections.Counter()
for run in range(10):
    r_ = random.Random(100 + run)
    neg = shuffle_marks(Z, r_)
    s = row("T418d negative (pages pooled), run %d" % (run + 1), neg, "ctx", 500, r_)
    cnt["d_neg"] += reading(s) == "supported"
for run in range(10):
    r_ = random.Random(200 + run)
    neg = shuffle_marks(Z, r_)
    s = row("T418d2 negative, run %d" % (run + 1), neg, "page", 500, r_)
    cnt["d2_neg"] += reading(s) == "supported"
    pl = plant(neg, dq, "hi", r_)
    s = row("T418d2 squeeze plant, run %d" % (run + 1), pl, "page", 500, r_)
    cnt["d2_sq"] += reading(s) == "supported"
    pp = plant(neg, dp, "pos", r_)
    s = row("T418d2 position-only plant, run %d" % (run + 1), pp, "page", 500, r_)
    cnt["d2_pos"] += reading(s) == "supported"
say("\nSupported out of 10 (ZL): T418d negative %d; T418d2 negative %d, squeeze plant %d, position-only plant %d" % (
    cnt["d_neg"], cnt["d2_neg"], cnt["d2_sq"], cnt["d2_pos"]))

# IT2a degenerate rows
I = res["IT2a"]["sc"]
fill_class(I)
say("\n## IT2a (no marks)")
say(HEAD)
for run in range(2):
    r_ = random.Random(300 + run)
    row("IT2a negative, run %d" % (run + 1), shuffle_marks(I, r_), "page", 100, r_)
row("IT2a Voynich A+B", I, "page", 100, random.Random(5))

# extra runs
if EXTRA:
    say("\n## Extra control runs (labelled extra): %d runs each, 200 page draws, page strata" % EXTRA)
    ex = collections.Counter()
    exr = []
    for run in range(EXTRA):
        r_ = random.Random(5000 + run)
        neg = shuffle_marks(Z, r_)
        a = reading(stats(neg, "page", 200, r_)); ex["neg"] += a == "supported"
        b = reading(stats(plant(neg, dq, "hi", r_), "page", 200, r_)); ex["sq"] += b == "supported"
        c = reading(stats(plant(neg, dp, "pos", r_), "page", 200, r_)); ex["pos"] += c == "supported"
    say("supported rate over %d runs: negative %.3f, squeeze plant %.3f, position-only plant %.3f" % (
        EXTRA, ex["neg"] / EXTRA, ex["sq"] / EXTRA, ex["pos"] / EXTRA))
    n30 = min(EXTRA, 30)
    e2 = 0
    for run in range(n30):
        r_ = random.Random(7000 + run)
        neg = shuffle_marks(Z, r_)
        e2 += reading(stats(neg, "ctx", 150, r_)) == "supported"
    say("T418d negative (pages pooled), 150 draws: supported %d of %d runs" % (e2, n30))

# Voynich rows
say("\n## Voynich (ZL), 1000 page draws, page strata")
say(HEAD)
st = row("Voynich ZL, A+B (scored)", Z, "page", 1000, random.Random(11))
for lang in ("A", "B"):
    row("Voynich ZL, %s" % lang, [g for g in Z if g["lang"] == lang], "page", 1000, random.Random(12))
# seeds for SE of interval ends
ends = collections.defaultdict(list)
for sd in range(5):
    s2 = stats(Z, "page", 1000, random.Random(900 + sd))
    for n in ("k1", "k2", "ratio"):
        ends[n + "_lo"].append(s2[n][1]); ends[n + "_hi"].append(s2[n][2])
for k, v in sorted(ends.items()):
    say("SE_own of %s over 5 seeds: %.3f (mean %.3f)" % (k, statistics.stdev(v), statistics.mean(v)))
# final lines
fin = res["ZL"]["fin"]
fr, fn = rates([g for g in fin if g["pos"] in ("k1", "k2", "mid")])
say("Paragraph-final lines ZL: gaps by pos %s rates mid %.3f k2 %.3f k1 %.3f" % (fn, fr.get("mid", 0), fr.get("k2", 0), fr.get("k1", 0)))
finA = len([g for g in fin])
say("Paragraph-final lines ZL: all gaps %d" % finA)
fr2, fn2 = rates(res["IT2a"]["fin"]); say("IT2a paragraph-final gaps %d" % len(res["IT2a"]["fin"]))
# pooled-strata Voynich (what T418d would have scored)
say("\nVoynich ZL with pages pooled (T418d style), 500 draws")
say(HEAD)
row("Voynich ZL pooled strata", Z, "ctx", 500, random.Random(13))
LOG.close()
