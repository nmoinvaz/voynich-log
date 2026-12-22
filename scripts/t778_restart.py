"""T778 (exploratory). Do restarts after a plant stem carry the ch/sh lead-in? Plan: results/t778/plan.md.

Usage: t778_restart.py REPO BIBLES SCRIPTS DL OUTDIR fixture|count|gate|score|beside|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a (GC2a marks no gaps). T776's statistic and gates, with the units changed: the first word after a drawing
gap (<->) inside a line, starting ch or sh with a nonempty rest R, against mid-line ch/sh words not next to a gap.
"""
import json
import math
import random
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, BOOT = 778, 20, 2000
HITS = 15 if MUTATE == "lowgate" else 16
FALSE_MAX = 5 if MUTATE == "gateb" else 4
PRE = ("ch", "sh")
NL, NF = 5, 5
NS = len(PRE) * NL * NF
MIN_LS, MIN_MID = 2, 5
READINGS = ("ZL3b", "IT2a")
CALLS = ("prefix", "lexical", "mixed")


def fbin(f):
    return 0 if f == 0 else 1 if f == 1 else 2 if f < 5 else 3 if f < 20 else 4


def stratum(prefix, n, f):
    if MUTATE == "nostrat":
        return 0
    lb = 0 if MUTATE == "nolen" else min(max(n, 2), 6) - 2
    return (PRE.index(prefix) * NL + lb) * NF + fbin(f)


def read(dl, name):
    if name != "GC2a":
        return lines(dl / "ivtff" / f"{name}-n.txt")
    ARGS_SAVE = sys.argv
    sys.argv = ARGS[:5]
    import t442_ivtff as iv
    import t442_load as mapping
    import t632_shares as shares
    shares.old.vx.setup(Path(ARGS[1]), dl)
    sys.argv = ARGS_SAVE
    table = mapping.tables()["GC"]
    with tempfile.TemporaryDirectory() as tmp:
        raw, clean = Path(tmp) / "GC-eva.txt", Path(tmp) / "GC-clean.txt"
        iv.render(dl / "ivtff/GC2a-n.txt", table, raw)
        keep = []
        for ln in raw.read_text(encoding="utf-8").splitlines():
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", ln)
            if m:
                t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
                t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
                first = next((x for x in t.split(".") if x), "")
                if first not in ("", "GAP") and not re.fullmatch(r"[a-z]+", first):
                    continue
            keep.append(ln)
        clean.write_text("\n".join(keep), encoding="utf-8")
        return lines(clean)


def corpus(L, kind="restart", pages=None):
    midc, pagec, units = Counter(), defaultdict(Counter), []
    toks = defaultdict(lambda: ([], []))
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        n = len(ws)
        if n > 2:
            for w in ws[1:-1]:
                midc[w] += 1
                pagec[pg][w] += 1
                toks[len(w)][0].append(w)
                toks[len(w)][1].append(pg)
        for j, w in enumerate(ws):
            if len(w) < 2 or w[0] not in PRE:
                continue
            if kind == "restart":
                edge = j > 0 and gaps[j]
            elif kind == "before":
                edge = j < n - 1 and gaps[j + 1]
            else:
                edge = j == 0 and not st and (pages is None or pg in pages)
            inner = 0 < j < n - 1 and not gaps[j] and (MUTATE == "adjacent" or not gaps[j + 1])
            if edge:
                units.append((lg, pg, w, 1))
            elif inner:
                units.append((lg, pg, w, 0))
    lex = defaultdict(lambda: ([], []))
    for lg, pg, w, lab in units:
        if not lab:
            lex[w[0], len(w)][0].append(w)
            lex[w[0], len(w)][1].append(pg)
    return dict(midc=midc, pagec=pagec, units=units, toks=toks, lex=lex)


def freq(C, x, page):
    own = 0 if MUTATE == "noleave" else C["pagec"][page][x]
    return C["midc"][x] - own


def unit_stat(C, page, w):
    s = math.log1p(freq(C, w[1:], page))
    return stratum(w[0], len(w), freq(C, w, page)), s, 1.0 if freq(C, w[1:], page) > 0 else 0.0


def encode(C, sections=None):
    us = [u for u in C["units"] if sections is None or u[0] in sections]
    pages = sorted({u[1] for u in us})
    pi = {p: i for i, p in enumerate(pages)}
    e = dict(P=len(pages), pages=pages, page=[u[1] for u in us], word=[u[2] for u in us],
             pg=np.array([pi[u[1]] for u in us], dtype=int), lab=np.array([u[3] for u in us], dtype=int))
    stat = [unit_stat(C, u[1], u[2]) for u in us]
    e["st"] = np.array([x[0] for x in stat], dtype=int)
    e["s"] = np.array([x[1] for x in stat])
    e["s01"] = np.array([x[2] for x in stat])
    return e


def sums(e, st, val):
    n, sm = np.zeros((2, e["P"], NS)), np.zeros((2, e["P"], NS))
    np.add.at(n, (e["lab"], e["pg"], st), 1)
    np.add.at(sm, (e["lab"], e["pg"], st), val)
    return n, sm


def dstat(N1, S1, N0, S0):
    with np.errstate(all="ignore"):
        inc = (N1 >= MIN_LS) & (N0 >= MIN_MID)
        diff = S1 / N1 - S0 / N0
        den = np.where(inc, N1, 0).sum(-1)
        num = np.where(inc, N1 * diff, 0).sum(-1)
        d = np.where(den > 0, num / den, np.nan)
    return -d if MUTATE == "dflip" else d


def mult(P, seed):
    idx = np.random.default_rng(seed).integers(0, P, (BOOT, P))
    return np.stack([np.bincount(r, minlength=P) for r in idx]).astype(float)


def interval(e, st, val, M):
    n, sm = sums(e, st, val)
    d = float(dstat(n[1].sum(0), sm[1].sum(0), n[0].sum(0), sm[0].sum(0)))
    b = dstat(M @ n[1], M @ sm[1], M @ n[0], M @ sm[0])
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    return d, float(lo), float(hi)


def one(lo, hi):
    return "prefix" if lo > 0 else "lexical" if hi >= 0 else "below"


def gate_a(h):
    return h >= HITS


def gate_b(h_lex, h_pre):
    return h_lex >= HITS and h_pre <= FALSE_MAX


def verdict(testable, lo, hi):
    if not testable:
        return "untestable"
    c = one(lo, hi)
    return "mixed" if c == "below" else c


def overall(vs):
    if "untestable" in vs:
        return "untestable"
    return vs[0] if len(set(vs)) == 1 else "mixed"


def plant(C, e, which, rng):
    if MUTATE == "swapplant":
        which = "lex" if which == "prefix" else "prefix"
    st, s, s01 = e["st"].copy(), e["s"].copy(), e["s01"].copy()
    kept = 0
    for u in np.flatnonzero(e["lab"] == 1):
        w, page = e["word"][u], e["page"][u]
        if which == "prefix":
            words, pgs = C["toks"].get(len(w) - 1, ([], []))
        else:
            words, pgs = C["lex"].get((w[0], len(w)), ([], []))
        if not words:
            kept += 1
            continue
        for _ in range(50):
            k = int(rng.integers(len(words)))
            if pgs[k] != page:
                break
        w2 = (w[0],) + words[k] if which == "prefix" else words[k]
        st[u], s[u], s01[u] = unit_stat(C, page, w2)
    return st, s, s01, kept


def counts(e):
    n, _ = sums(e, e["st"], e["s"])
    return n[1].sum(0), n[0].sum(0)


def sname(k):
    p, rest = divmod(k, NL * NF)
    n, b = divmod(rest, NF)
    return PRE[p], (str(n + 2) if n < 4 else "6+"), ("0", "1", "2-4", "5-19", "20+")[b]


def synth(kind, seed):
    rng = random.Random(seed)
    base = list(dict.fromkeys(tuple(rng.choice("abcdefgh") for _ in range(rng.randint(2, 4))) for _ in range(300)))
    zb = [1 / (i + 1) ** .9 for i in range(len(base))]
    whole = list(dict.fromkeys((rng.choice(PRE),) + tuple(rng.choice("wxyz") for _ in range(rng.randint(2, 4))) for _ in range(1500)))
    zw = [1 / (i + 1) ** .6 for i in range(len(whole))]
    L = []
    for p in range(60):
        for ln in range(20):
            ws = [rng.choices(base, zb)[0] for _ in range(8)]
            for j in range(1, 7):
                if rng.random() < .12:
                    ws[j] = rng.choices(whole, zw)[0]
            if rng.random() < .6:
                ws[4] = (rng.choice(PRE),) + rng.choices(base, zb)[0] if kind == "prefix" else rng.choices(whole, zw)[0]
            L.append(("B", f"f{p}r", [list(w) for w in ws], [False] * 4 + [True] + [False] * 3, False, False))
    return L


def fixture():
    # strata keys and leave-page-out frequency on a hand-built corpus
    ch = lambda *g: ("ch",) + g  # noqa: E731
    L = [("B", "p1", [["x"], list(ch("a", "b")), ["q"], list(ch("a", "b")), ["z"]], [False] * 5, False, False),
         ("B", "p2", [["y"], list(ch("a", "b")), list(ch("a", "b")), ["w"]], [False] * 4, False, False),
         ("B", "p3", [list(ch("a", "b")), ["a", "b"], ["a", "b"], ["a", "b"]], [False, True, False, False], False, False),
         ("B", "p4", [["x"], ["y"], list(ch("a", "b"))], [False, False, True], False, False),
         ("B", "p5", [list(ch("a", "b")), ["a", "b"]], [False, True], False, False),
         ("B", "p6", [["x"], list(ch("a", "b")), ["y"], ["z"]], [False, False, True, False], False, False)]
    C = corpus(L)
    if C["midc"][ch("a", "b")] != 5 or freq(C, ch("a", "b"), "p1") != 3 or freq(C, ch("a", "b"), "p9") != 5:
        raise ValueError("frequency is not leave-page-out")
    if freq(C, ("a", "b"), "p3") != 0 or freq(C, ("a", "b"), "p1") != 2:
        raise ValueError("rest frequency differs")
    kinds = {k: corpus(L, k)["units"] for k in ("restart", "before", "linestart")}
    if [u[1] for u in kinds["restart"] if u[3]] != ["p4"]:
        raise ValueError("restart units differ")
    if [u[1] for u in kinds["before"] if u[3]] != ["p3", "p5", "p6"] or [u[1] for u in kinds["linestart"] if u[3]] != ["p3", "p5"]:
        raise ValueError("before or line-start units differ")
    if [u[1] for u in corpus(L, "linestart", {"p5"})["units"] if u[3]] != ["p5"]:
        raise ValueError("page filter differs")
    if [u[3] for u in kinds["restart"]].count(0) != 4:
        raise ValueError("a mid-line unit next to a gap was kept, or one is missing")
    if stratum("ch", 3, 2) != 7 or stratum("sh", 6, 20) != 49 or stratum("ch", 9, 0) != 20:
        raise ValueError("units or strata differ")
    if stratum("ch", 4, 0) == stratum("ch", 3, 0) or stratum("sh", 3, 0) == stratum("ch", 3, 0) or stratum("ch", 3, 5) == stratum("ch", 3, 2):
        raise ValueError("strata do not separate length, prefix and frequency")
    if unit_stat(C, "p1", ch("a", "b")) != (7, math.log1p(2), 1.0):
        raise ValueError("unit statistic differs")
    # difference of means on hand numbers: strata 2 and 6 weigh 2 and 6, a third has too few units
    N1 = np.zeros(NS); S1 = np.zeros(NS); N0 = np.zeros(NS); S0 = np.zeros(NS)
    N1[[0, 1, 2]], S1[[0, 1, 2]], N0[[0, 1, 2]], S0[[0, 1, 2]] = [2, 6, 1], [4, 6, 1], [5, 10, 9], [5, 15, 9]
    d = float(dstat(N1, S1, N0, S0))
    if abs(d - (2 * 1 + 6 * -.5) / 8) > 1e-12:
        raise ValueError(f"d differs: {d}")
    # point interval when every page is alike
    e = dict(P=2, pg=np.array([0] * 7 + [1] * 7), lab=np.array(([1] * 2 + [0] * 5) * 2), st=np.zeros(14, dtype=int),
             s=np.array(([2.] * 2 + [1.] * 5) * 2))
    dd, lo, hi = interval(e, e["st"], e["s"], mult(2, 1))
    if not (abs(dd - 1) < 1e-9 and abs(lo - 1) < 1e-9 and abs(hi - 1) < 1e-9):
        raise ValueError("interval differs for equal pages")
    # brute-force D against the vectorized one
    rng = np.random.default_rng(3)
    n = 400
    e = dict(P=9, pg=rng.integers(0, 9, n), lab=(rng.random(n) < .3).astype(int), st=rng.integers(0, 4, n), s=rng.random(n) * 3)
    n_, s_ = sums(e, e["st"], e["s"])
    got = float(dstat(n_[1].sum(0), s_[1].sum(0), n_[0].sum(0), s_[0].sum(0)))
    num = den = 0.
    for k in range(4):
        a, b = e["s"][(e["st"] == k) & (e["lab"] == 1)], e["s"][(e["st"] == k) & (e["lab"] == 0)]
        if len(a) >= MIN_LS and len(b) >= MIN_MID:
            num += len(a) * (a.mean() - b.mean())
            den += len(a)
    if abs(got - num / den) > 1e-9:
        raise ValueError("d differs from the brute-force mean")
    # calls and gates
    if one(.1, .5) != "prefix" or one(-.1, .5) != "lexical" or one(-.5, -.1) != "below" or one(0, .4) != "lexical":
        raise ValueError("calls differ")
    if verdict(False, .1, .5) != "untestable" or verdict(True, -.5, -.1) != "mixed":
        raise ValueError("verdicts differ")
    if overall(["prefix", "prefix"]) != "prefix" or overall(["prefix", "lexical"]) != "mixed" or overall(["lexical", "untestable"]) != "untestable":
        raise ValueError("overall calls differ")
    if not (gate_a(16) and not gate_a(15) and gate_b(16, 4) and not gate_b(15, 4) and not gate_b(16, 5)) or HITS != 16 or FALSE_MAX != 4:
        raise ValueError("gate thresholds differ")
    # planted corpora: observed corpus with prefix process, and one with whole words
    res = {}
    for kind in ("prefix", "lexical"):
        Cs = corpus(synth(kind, 7))
        e = encode(Cs)
        M = mult(e["P"], 5)
        obs = interval(e, e["st"], e["s"], M)
        pl = {w: [] for w in ("prefix", "lex")}
        for w in pl:
            for i in range(4):
                st, s, s01, kept = plant(Cs, e, w, np.random.default_rng(100 + i))
                pl[w].append(interval(e, st, s, M)[0])
        res[kind] = (obs, {w: float(np.mean(v)) for w, v in pl.items()})
    po, lo_ = res["prefix"][0], res["lexical"][0]
    if not (po[1] > 0 and po[0] > .5):
        raise ValueError(f"prefix corpus is not called prefix: {po}")
    if not (lo_[1] <= 0 <= lo_[2] and abs(lo_[0]) < .3):
        raise ValueError(f"lexical corpus is not called lexical: {lo_}")
    for kind in res:
        if res[kind][1]["prefix"] < .5:
            raise ValueError(f"prefix plant shape differs on {kind}: {res[kind][1]}")
        if abs(res[kind][1]["lex"]) > .3:
            raise ValueError(f"lexical plant shape differs on {kind}: {res[kind][1]}")
    # plants keep the unit's page, prefix and length
    Cs = corpus(synth("prefix", 7))
    e = encode(Cs)
    st, s, s01, kept = plant(Cs, e, "prefix", np.random.default_rng(1))
    ls = e["lab"] == 1
    if (st[~ls] != e["st"][~ls]).any() or (s[~ls] != e["s"][~ls]).any():
        raise ValueError("a plant changed a mid-line unit")
    sl = (e["st"][ls] // NF) % NL
    if (((st[ls] // NF) % NL) != sl).any() and kept == 0:
        raise ValueError("a plant changed a unit's length")
    print("fixture ok")


def run_count(dl, out, names):
    fixture()
    res = {}
    for name in names:
        C = corpus(read(dl, name))
        row = {}
        for sec, secs in (("AB", None), ("A", ("A",)), ("B", ("B",))):
            e = encode(C, secs)
            n1, n0 = counts(e)
            inc = (n1 >= MIN_LS) & (n0 >= MIN_MID)
            row[sec] = dict(ls=int(n1.sum()), mid=int(n0.sum()), pages=e["P"], included=int(inc.sum()),
                            ls_included=int(n1[inc].sum()), n1=n1.astype(int).tolist(), n0=n0.astype(int).tolist())
        L = read(dl, name)
        pages = {u[1] for u in corpus(L)["units"] if u[3]}
        row["beside"] = {k: dict(ls=int(counts(e)[0].sum()), ls_included=int(counts(e)[0][(counts(e)[0] >= MIN_LS) & (counts(e)[1] >= MIN_MID)].sum()))
                         for k, e in (("before", encode(corpus(L, "before"))), ("linestart_same_pages", encode(corpus(L, "linestart", pages))))}
        res[name] = row
        r = row["AB"]
        print(name, {k: r[k] for k in ("ls", "mid", "pages", "included", "ls_included")})
    (out / "count.json").write_text(json.dumps(res))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        C = corpus(read(dl, name))
        e = encode(C)
        M = mult(e["P"], SEED)
        row = dict(units=int((e["lab"] == 1).sum()), mid=int((e["lab"] == 0).sum()), pages=e["P"])
        for which in ("prefix", "lex"):
            copies, kept = [], 0
            for i in range(TRIALS):
                st, s, s01, k = plant(C, e, which, np.random.default_rng(SEED * 1000 + (0 if which == "prefix" else 100) + i))
                kept += k
                d, lo, hi = interval(e, st, s, M)
                copies.append(dict(d=d, lo=lo, hi=hi, call=one(lo, hi)))
            row[which] = dict(copies=copies, kept=kept, calls={c: sum(x["call"] == c for x in copies) for c in ("prefix", "lexical", "below")},
                              mean_d=float(np.mean([x["d"] for x in copies])))
        row["gate_a"] = gate_a(row["prefix"]["calls"]["prefix"])
        row["gate_b"] = gate_b(row["lex"]["calls"]["lexical"], row["lex"]["calls"]["prefix"])
        row["testable"] = bool(row["gate_a"] and row["gate_b"])
        print(name, {k: row[k] for k in ("units", "mid", "pages", "gate_a", "gate_b", "testable")}, row["prefix"]["calls"], row["lex"]["calls"])
        (out / f"gate_{name}.json").write_text(json.dumps(row))


def masked(e, M, mask):
    n, sm = sums(e, e["st"], e["s"])
    m = mask.astype(float)
    d = float(dstat(m * n[1].sum(0), m * sm[1].sum(0), n[0].sum(0), sm[0].sum(0)))
    b = dstat(m * (M @ n[1]), m * (M @ sm[1]), M @ n[0], M @ sm[0])
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    return dict(d=d, lo=float(lo), hi=float(hi), units=int(((m * n[1].sum(0)) * ((n[1].sum(0) >= MIN_LS) & (n[0].sum(0) >= MIN_MID))).sum()))


SPLITS = {"f(chR) 20+": lambda k: k % NF == 4, "f(chR) under 20": lambda k: k % NF < 4,
          "ch": lambda k: k // (NL * NF) == 0, "sh": lambda k: k // (NL * NF) == 1}


def block(e, M):
    d, lo, hi = interval(e, e["st"], e["s"], M)
    d01, lo01, hi01 = interval(e, e["st"], e["s01"], M)
    n1, n0 = counts(e)
    inc = (n1 >= MIN_LS) & (n0 >= MIN_MID)
    n, sm = sums(e, e["st"], e["s"])
    cells = [dict(k=int(k), stratum=list(sname(int(k))), n1=int(n1[k]), n0=int(n0[k]), s1=float(sm[1].sum(0)[k] / n1[k]),
                  s0=float(sm[0].sum(0)[k] / n0[k])) for k in np.flatnonzero(inc)]
    splits = {name: masked(e, M, np.array([fn(k) for k in range(NS)])) for name, fn in SPLITS.items()}
    return dict(units=int(n1.sum()), mid=int(n0.sum()), pages=e["P"], included=int(inc.sum()), ls_included=int(n1[inc].sum()),
                d=d, lo=lo, hi=hi, d01=d01, lo01=lo01, hi01=hi01, cells=cells, splits=splits)


def run_score(dl, out, names):
    fixture()
    for name in names:
        g = json.loads((out / f"gate_{name}.json").read_text())
        C = corpus(read(dl, name))
        res = dict(testable=g["testable"], gate_a=g["gate_a"], gate_b=g["gate_b"])
        e = encode(C)
        res["AB"] = block(e, mult(e["P"], SEED))
        res["call"] = verdict(g["testable"], res["AB"]["lo"], res["AB"]["hi"])
        for k, sec in enumerate("AB"):
            es = encode(C, (sec,))
            res[sec] = block(es, mult(es["P"], SEED + 1 + k))
        print(name, res["call"], {k: round(res["AB"][k], 3) for k in ("d", "lo", "hi", "d01")})
        (out / f"score_{name}.json").write_text(json.dumps(res))


def run_beside(dl, out, names):
    fixture()
    for name in names:
        L = read(dl, name)
        pages = {u[1] for u in corpus(L)["units"] if u[3]}
        res = {}
        for k, C in (("before", corpus(L, "before")), ("linestart_same_pages", corpus(L, "linestart", pages))):
            e = encode(C)
            res[k] = block(e, mult(e["P"], SEED + 10))
            print(name, k, {x: round(res[k][x], 3) for x in ("d", "lo", "hi", "units")} if "units" in res[k] else res[k])
        (out / f"beside_{name}.json").write_text(json.dumps(res))


def fmt(x):
    return f"{x:+.3f}"


def run_report(dl, out, names):
    md = ["# T778 tables\n"]
    cnt = json.loads((out / "count.json").read_text())
    md += ["## Units, mid-line pool and strata with both classes (before any observed D)\n",
           "| Reading | Section | Restart units | Mid-line pool | Pages | Strata included | Line-start units in included strata |", "|---|---|---:|---:|---:|---:|---:|"]
    for name, row in cnt.items():
        for sec in ("AB", "A", "B"):
            r = row[sec]
            md.append(f"| {name} | {sec} | {r['ls']} | {r['mid']} | {r['pages']} | {r['included']} | {r['ls_included']} |")
    md += ["", "## Restart / mid-line units per prefix, length and f(chR) bin, A+B pooled (before any observed D)\n"]
    for name, row in cnt.items():
        md += [f"**{name}**\n", "| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |", "|---|---|---|---|---|---|---|"]
        n1, n0 = row["AB"]["n1"], row["AB"]["n0"]
        for p in range(2):
            for n in range(NL):
                ks = [(p * NL + n) * NF + b for b in range(NF)]
                md.append(f"| {PRE[p]} | {n + 2 if n < 4 else '6+'} | " + " | ".join(f"{n1[k]} / {n0[k]}" for k in ks) + " |")
        md.append("")
    names = [n for n in names if (out / f"gate_{n}.json").exists()]
    if not names:
        (out / "tables.md").write_text("\n".join(md))
        return
    md += ["## Gates: 20 copies each, A+B pooled\n",
           "| Reading | Prefix plant called prefix (need 16) | lexical | below | Lexical plant called lexical (need 16) | prefix (limit 4) | below | Mean D prefix plant | Mean D lexical plant | Testable |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|"]
    gs = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
    for n, g in gs.items():
        a, b = g["prefix"]["calls"], g["lex"]["calls"]
        md.append(f"| {n} | {a['prefix']} | {a['lexical']} | {a['below']} | {b['lexical']} | {b['prefix']} | {b['below']} | {fmt(g['prefix']['mean_d'])} | {fmt(g['lex']['mean_d'])} | {'yes' if g['testable'] else 'no'} |")
    ss = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if not ss:
        (out / "tables.md").write_text("\n".join(md))
        return
    md += ["", "## D: restart chR minus mid-line chR, mean of log(1 + f(R)) within strata\n",
           "| Reading | Section | Units (in included strata) | D | 95% interval | Old 0/1 rest-is-a-word, same strata | 95% interval | Call |", "|---|---|---:|---:|---|---:|---|---|"]
    for n, r in ss.items():
        for sec in ("AB", "A", "B"):
            b = r[sec]
            call = r["call"] if sec == "AB" else "post hoc"
            md.append(f"| {n} | {sec} | {b['units']} ({b['ls_included']}) | {fmt(b['d'])} | [{fmt(b['lo'])}, {fmt(b['hi'])}] | {fmt(b['d01'])} | [{fmt(b['lo01'])}, {fmt(b['hi01'])}] | {call} |")
    bs = {n: json.loads((out / f"beside_{n}.json").read_text()) for n in names if (out / f"beside_{n}.json").exists()}
    if bs:
        md += ["", "## Beside (run after the gates; same statistic and strata)\n",
               "| Reading | Units | Word set | Units (in included strata) | D | 95% interval |", "|---|---|---|---:|---:|---|"]
        for n, r in bs.items():
            md.append(f"| {n} | restart (scored) | first word after a gap | {ss[n]['AB']['units']} ({ss[n]['AB']['ls_included']}) | {fmt(ss[n]['AB']['d'])} | [{fmt(ss[n]['AB']['lo'])}, {fmt(ss[n]['AB']['hi'])}] |")
            for k, lab in (("before", "last word before a gap"), ("linestart_same_pages", "line starts on pages with a restart (T776 rule)")):
                b = r[k]
                md.append(f"| {n} | {k} | {lab} | {b['units']} ({b['ls_included']}) | {fmt(b['d'])} | [{fmt(b['lo'])}, {fmt(b['hi'])}] |")
    md += ["", "## Post hoc: D within parts of the strata (seen after the call; no gate)\n",
           "| Reading | Section | Part | Restart units | D | 95% interval |", "|---|---|---|---:|---:|---|"]
    for n, r in ss.items():
        for sec in ("AB", "A", "B"):
            for part, v in r[sec]["splits"].items():
                md.append(f"| {n} | {sec} | {part} | {v['units']} | {fmt(v['d'])} | [{fmt(v['lo'])}, {fmt(v['hi'])}] |")
    md += ["", "## Mean s by included stratum, A+B pooled\n"]
    for n, r in ss.items():
        md += [f"**{n}**\n", "| Prefix | Length | f(chR) | Restart n | mean s | Mid-line n | mean s |", "|---|---|---|---:|---:|---:|---:|"]
        for c in r["AB"]["cells"]:
            p, ln, fb = c["stratum"]
            md.append(f"| {p} | {ln} | {fb} | {c['n1']} | {c['s1']:.3f} | {c['n0']} | {c['s0']:.3f} |")
        md.append("")
    (out / "tables.md").write_text("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]), Path(ARGS[5])
    phase = ARGS[6]
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    {"fixture": lambda *a: fixture(), "count": run_count, "gate": run_gate, "score": run_score, "beside": run_beside, "report": run_report}[phase](dl, out, names)
