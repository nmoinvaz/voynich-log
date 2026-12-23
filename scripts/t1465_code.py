"""T1465 second pass: recount of T418d / T418d2 with the conventions read from the reviewed code (own implementation).
usage: t1465_code.py <ivtff dir> <out dir> <brace: keep|delete>   (standard library only)
"""
import sys, os, math, random, collections, statistics, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1465_parse import code_lines, code_gaps

DATA, OUT = sys.argv[1], sys.argv[2]
CONV = sys.argv[3] if len(sys.argv) > 3 else "keep"
EXTRA = int(os.environ.get("T1465_EXTRA", "200"))
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "run_braces_%s.log" % CONV), "w")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.write(s + "\n")
    LOG.flush()


KEEP = CONV == "keep"


def fmt_or(x):
    return "inf" if x == math.inf else ("nan" if x != x else "%.2f" % x)


# ---------- data
def prep(fname):
    L = code_lines(os.path.join(DATA, fname), KEEP)
    return L, code_gaps(L), code_gaps(L, short=True)


def scored(allg):
    return allg


def fill_class(gaps):
    pass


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
    return num / den if den else math.inf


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
    return num / den if den else math.inf


def boot_idx(pages, rng):
    return [pages[rng.randrange(len(pages))] for _ in pages]


def pct(xs, q):
    xs = sorted(xs)
    n = len(xs)
    return xs[int(.025 * n)] if q < .5 else xs[int(.975 * n) - 1]


def ci(vals):
    return pct(vals, .025), pct(vals, .975)


def stats(gaps, strata, nboot, rng, want_fill=True):
    """OR k1, OR k2, hi/lo, with page-resampled intervals."""
    pages = sorted({g["page"] for g in gaps})
    specs = {"k1": ("k1", None), "k2": ("k2", None)}
    if want_fill:
        specs["k1hi"] = ("k1", lambda g: g["hi"])
        specs["k1lo"] = ("k1", lambda g: not g["hi"])
    tabs = {n: mh_tables(gaps, t, strata, f) for n, (t, f) in specs.items()}
    pt = {n: mh_value(tabs[n]) for n in tabs}
    pt["ratio"] = (pt["k1hi"] / pt["k1lo"] if pt["k1lo"] else math.inf) if want_fill else math.nan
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
            draws["ratio"].append(vals["k1hi"] / lo if lo not in (0, math.inf) else math.inf)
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
    if st["k1"][1] > 1 and st["ratio"][1] > 1:
        return "supported"
    return "refuted" if st["k1"][2] < 1.2 else "undecided"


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


def plant(gaps, mode, rng):
    k1 = [g for g in gaps if g["pos"] == "k1"]
    base = sum(g["u"] for g in k1) / len(k1)
    p = .5 * base / (1 - base)
    out = []
    for g in gaps:
        g = dict(g)
        if g["pos"] == "k1" and not g["u"] and (mode == "pos" or g["hi"]) and rng.random() < p:
            g["u"] = True
        out.append(g)
    return out


# ---------- main
say("# T1465 second pass, braces: %s" % CONV)
res = {}
import re as _re
for name, fname in (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
    L, sc, fin = prep(fname)
    ncom = 0
    for raw in open(os.path.join(DATA, fname), encoding="utf-8"):
        m = _re.match(r"<f[^>]*\.\d+[^,>]*(?:,[^>]*)?>\s*(.*)", raw)
        if m:
            ncom += m.group(1).count(",")
    res[name] = dict(sc=sc, fin=fin, ncom=ncom)
    ab = collections.Counter(g["lang"] for g in sc)
    say("%s: commas after locus %d; lines %d; scored gaps %d A %d B %d; short paragraph-final gaps %d; pages %d" % (
        name, ncom, len(L), len(sc), ab["A"], ab["B"], len(fin), len({g['page'] for g in sc})))

Z = res["ZL"]["sc"]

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
    pl = plant(neg, "hi", r_)
    s = row("T418d2 squeeze plant, run %d" % (run + 1), pl, "page", 500, r_)
    cnt["d2_sq"] += reading(s) == "supported"
    pp = plant(neg, "pos", r_)
    s = row("T418d2 position-only plant, run %d" % (run + 1), pp, "page", 500, r_)
    cnt["d2_pos"] += reading(s) == "supported"
say("\nSupported out of 10 (ZL): T418d negative %d; T418d2 negative %d, squeeze plant %d, position-only plant %d" % (
    cnt["d_neg"], cnt["d2_neg"], cnt["d2_sq"], cnt["d2_pos"]))

# IT2a (no marks): same controls, 10 runs each, 500 draws
I = res["IT2a"]["sc"]
say("\n## IT2a (no marks)")
say(HEAD)
itc = collections.Counter()
for run in range(10):
    r_ = random.Random(300 + run)
    neg = shuffle_marks(I, r_)
    for kind, g_ in (("negative", neg), ("squeeze plant", plant(neg, "hi", r_)), ("position-only plant", plant(neg, "pos", r_))):
        s_ = row("IT2a %s, run %d" % (kind, run + 1), g_, "page", 500, r_) if run < 2 else stats(g_, "page", 500, r_)
        itc[kind] += reading(s_) == "supported"
say("IT2a supported out of 10: %s" % dict(itc))

# extra runs
if EXTRA:
    say("\n## Extra control runs (labelled extra): %d runs each, 200 page draws, page strata" % EXTRA)
    ex = collections.Counter()
    exr = []
    for run in range(EXTRA):
        r_ = random.Random(5000 + run)
        neg = shuffle_marks(Z, r_)
        a = reading(stats(neg, "page", 200, r_)); ex["neg"] += a == "supported"
        b = reading(stats(plant(neg, "hi", r_), "page", 200, r_)); ex["sq"] += b == "supported"
        c = reading(stats(plant(neg, "pos", r_), "page", 200, r_)); ex["pos"] += c == "supported"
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
# short paragraph-final lines (descriptive)
for nm_ in ("ZL", "IT2a"):
    fin = res[nm_]["fin"]
    fr, fn = rates(fin)
    orv = mh_value(mh_tables(fin, "k1", "ctx"))
    say("short paragraph-final lines %s: gaps %d, uncertain rate mid %.3f k1 %.3f, OR k1 (context strata) %s" % (
        nm_, len(fin), fr.get("mid", 0), fr.get("k1", 0), fmt_or(orv)))
for nm_ in ("IT2a",):
    row("Voynich IT2a, A+B (scored)", res[nm_]["sc"], "page", 1000, random.Random(14))
    for lang in ("A", "B"):
        row("Voynich IT2a, %s" % lang, [g for g in res[nm_]["sc"] if g["lang"] == lang], "page", 1000, random.Random(15))
# pooled-strata Voynich (what T418d would have scored)
say("\nVoynich ZL with pages pooled (T418d style), 500 draws")
say(HEAD)
row("Voynich ZL pooled strata", Z, "ctx", 500, random.Random(13))
LOG.close()
