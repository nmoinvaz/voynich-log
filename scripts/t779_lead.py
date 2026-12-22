"""T779 (exploratory). Do labels and ring or circle starts carry the ch/sh lead-in? Plan: results/t779/plan.md.

Usage: t779_lead.py REPO BIBLES SCRIPTS DL OUTDIR fixture|count|gate|score|beside|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. T776's statistic and gates, with Currier language (A, B, none) added to the strata. Units: labels (type L
loci, first word), ring and circle starts (types R and C, first word), each starting ch or sh with a nonempty rest R. Pool: mid-line
running-text ch/sh words not next to a gap. Beside: T776's line starts and T778's restarts, rescored with the language stratum.
"""
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t726_labels as LB  # noqa: E402
import vx  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, BOOT = 779, 20, 2000
HITS = 15 if MUTATE == "lowgate" else 16
FALSE_MAX = 5 if MUTATE == "gateb" else 4
PRE = ("ch", "sh")
LANGS = ("A", "B", "none")
NL, NF = 5, 5
NB = len(PRE) * NL * NF
NS = NB * len(LANGS)
MIN_LS, MIN_MID = 2, 5
READINGS = ("ZL3b", "IT2a")
MAIN = ("label", "ring")
BESIDE = ("linestart", "restart")
FBINS = ("0", "1", "2-4", "5-19", "20+")
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")


def fbin(f):
    return 0 if f == 0 else 1 if f == 1 else 2 if f < 5 else 3 if f < 20 else 4


def stratum(prefix, n, f, lang="A"):
    if MUTATE == "nostrat":
        return 0
    lb = 0 if MUTATE == "nolen" else min(max(n, 2), 6) - 2
    base = (PRE.index(prefix) * NL + lb) * NF + fbin(f)
    return base if MUTATE == "nolang" else LANGS.index(lang) * NB + base


def words_of(text):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return [x for x in t.split(".") if x]


def loci_of(src):
    """Label and ring/circle units as (language, page, word): the first token of the locus must be plain a-z (T737) and start ch or sh
    with a nonempty rest. Pages without a $L= header have language none."""
    langs, out = {}, {"label": [], "ring": []}
    total = Counter()
    for raw in src:
        h = HEADER.match(raw)
        if h:
            langs[h[1]] = h[2]
            continue
        m = LB.LOCUS.match(raw)
        if not m or m[4] not in ("L", "R", "C"):
            continue
        key = "label" if m[4] == "L" else "ring"
        toks = words_of(m[6])
        total[key] += 1
        if not toks or not re.fullmatch(r"[a-z]+", toks[0]):
            continue
        total[key + "_readable"] += 1
        w = tuple(vx.glyphs(toks[0]))
        if len(w) >= 2 and w[0] in PRE:
            out[key].append((langs.get(m[1], "none"), m[1], w))
    return out, dict(total)


def read(dl, name):
    return lines(dl / "ivtff" / f"{name}-n.txt")


def read_none(dl, name):
    """Paragraph lines on pages without a $L= header, as T328's loader would read them, language none. They feed only the
    language-none pool."""
    langs, out = {}, []
    for raw in open(dl / "ivtff" / f"{name}-n.txt", encoding="utf-8"):
        h = HEADER.match(raw)
        if h:
            langs[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] in langs:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws, gaps, g = [], [], False
        for x in t.split("."):
            if x == "GAP":
                g = True
            elif re.fullmatch(r"[a-z]+", x):
                ws.append(vx.glyphs(x))
                gaps.append(g and bool(ws[:-1]))
                g = False
        if ws:
            out.append(("none", m[1], ws, gaps, start, end))
    return out


def read_loci(dl, name):
    with open(dl / "ivtff" / f"{name}-n.txt", encoding="utf-8") as f:
        return loci_of(f)


def corpus(L, kind="restart", pages=None, loc=None):
    midc, pagec, units = Counter(), defaultdict(Counter), []
    toks = defaultdict(lambda: ([], []))
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        n = len(ws)
        if n > 2:
            for w in ws[1:-1]:
                if lg != "none":
                    midc[w] += 1
                    pagec[pg][w] += 1
                toks[lg, len(w)][0].append(w)
                toks[lg, len(w)][1].append(pg)
        for j, w in enumerate(ws):
            if len(w) < 2 or w[0] not in PRE:
                continue
            if lg == "none":
                edge = False
            elif kind == "restart":
                edge = j > 0 and gaps[j]
            elif kind == "linestart":
                edge = j == 0 and not st and (pages is None or pg in pages)
            else:
                edge = False
            inner = 0 < j < n - 1 and not gaps[j] and (MUTATE == "adjacent" or not gaps[j + 1])
            if edge:
                units.append((lg, pg, w, 1))
            elif inner:
                units.append((lg, pg, w, 0))
    if kind in MAIN:
        units += [(lg, pg, w, 1) for lg, pg, w in loc[kind]]
    lex = defaultdict(lambda: ([], []))
    for lg, pg, w, lab in units:
        if not lab:
            lex[lg, w[0], len(w)][0].append(w)
            lex[lg, w[0], len(w)][1].append(pg)
    return dict(midc=midc, pagec=pagec, units=units, toks=toks, lex=lex)


def freq(C, x, page):
    own = 0 if MUTATE == "noleave" else C["pagec"][page][x]
    return C["midc"][x] - own


def unit_stat(C, page, w, lang="A"):
    s = math.log1p(freq(C, w[1:], page))
    return stratum(w[0], len(w), freq(C, w, page), lang), s, 1.0 if freq(C, w[1:], page) > 0 else 0.0


def encode(C, sections=None):
    us = [u for u in C["units"] if sections is None or u[0] in sections]
    pages = sorted({u[1] for u in us})
    pi = {p: i for i, p in enumerate(pages)}
    e = dict(P=len(pages), pages=pages, lang=[u[0] for u in us], page=[u[1] for u in us], word=[u[2] for u in us],
             pg=np.array([pi[u[1]] for u in us], dtype=int), lab=np.array([u[3] for u in us], dtype=int))
    stat = [unit_stat(C, u[1], u[2], u[0]) for u in us]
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
        w, page, lang = e["word"][u], e["page"][u], e["lang"][u]
        if which == "prefix":
            words, pgs = C["toks"].get((lang, len(w) - 1), ([], []))
        else:
            words, pgs = C["lex"].get((lang, w[0], len(w)), ([], []))
        if not words:
            kept += 1
            continue
        for _ in range(50):
            k = int(rng.integers(len(words)))
            if pgs[k] != page:
                break
        w2 = (w[0],) + words[k] if which == "prefix" else words[k]
        st[u], s[u], s01[u] = unit_stat(C, page, w2, lang)
    return st, s, s01, kept


def counts(e):
    n, _ = sums(e, e["st"], e["s"])
    return n[1].sum(0), n[0].sum(0)


def sname(k):
    lang, k = divmod(k, NB)
    p, rest = divmod(k, NL * NF)
    n, b = divmod(rest, NF)
    return LANGS[lang], PRE[p], (str(n + 2) if n < 4 else "6+"), FBINS[b]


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
            L.append(("A" if p < 30 else "B", f"f{p}r", [list(w) for w in ws], [False] * 4 + [True] + [False] * 3, False, False))
    return L


SAMPLE = """<f1r>      <! $I=H $L=A>
<f1r.1,@P0>      fchor.daiin.chol
<f1r.2,@Lf>      chol.dar
<f1r.3,=Rb>      shedy.ar
<f1r.4,=Cc>      qokar
<f1r.5,=Lf>      ch*ol
<f2r>      <! $I=H>
<f2r.1,@Lf>      shol
<f2r.2,=Rb>      cheky.dar
<f3r>      <! $I=H $L=B>
<f3r.1,@Lf>      chaiin
<f3r.2,=Lf>      yshol.chol
"""


def fixture():
    ch = lambda *g: ("ch",) + g  # noqa: E731
    L = [("A", "p1", [["x"], list(ch("a", "b")), ["q"], list(ch("a", "b")), ["z"]], [False] * 5, False, False),
         ("A", "p2", [["y"], list(ch("a", "b")), list(ch("a", "b")), ["w"]], [False] * 4, False, False),
         ("B", "p3", [list(ch("a", "b")), ["a", "b"], ["a", "b"], ["a", "b"]], [False, True, False, False], False, False),
         ("A", "p4", [["x"], ["y"], list(ch("a", "b"))], [False, False, True], False, False),
         ("B", "p5", [list(ch("a", "b")), ["a", "b"]], [False, True], False, False),
         ("A", "p6", [["x"], list(ch("a", "b")), ["y"], ["z"]], [False, False, True, False], False, False)]
    C = corpus(L)
    if C["midc"][ch("a", "b")] != 5 or freq(C, ch("a", "b"), "p1") != 3 or freq(C, ch("a", "b"), "p9") != 5:
        raise ValueError("frequency is not leave-page-out")
    if freq(C, ("a", "b"), "p3") != 0 or freq(C, ("a", "b"), "p1") != 2:
        raise ValueError("rest frequency differs")
    kinds = {k: corpus(L, k)["units"] for k in ("restart", "linestart")}
    if [(u[0], u[1]) for u in kinds["restart"] if u[3]] != [("A", "p4")]:
        raise ValueError("restart units differ")
    if [(u[0], u[1]) for u in kinds["linestart"] if u[3]] != [("B", "p3"), ("B", "p5")]:
        raise ValueError("line-start units differ")
    if [u[1] for u in corpus(L, "linestart", {"p5"})["units"] if u[3]] != ["p5"]:
        raise ValueError("page filter differs")
    if [u[3] for u in kinds["restart"]].count(0) != 4:
        raise ValueError("a mid-line unit next to a gap was kept, or one is missing")
    if stratum("ch", 3, 2) != 7 or stratum("sh", 6, 20) != 49 or stratum("ch", 9, 0) != 20 or stratum("ch", 3, 2, "B") != 57 or stratum("ch", 3, 2, "none") != 107:
        raise ValueError("units or strata differ")
    if stratum("ch", 4, 0) == stratum("ch", 3, 0) or stratum("sh", 3, 0) == stratum("ch", 3, 0) or stratum("ch", 3, 5) == stratum("ch", 3, 2):
        raise ValueError("strata do not separate length, prefix and frequency")
    if stratum("ch", 3, 2, "A") == stratum("ch", 3, 2, "B") or stratum("ch", 3, 2, "B") == stratum("ch", 3, 2, "none"):
        raise ValueError("strata do not separate language")
    if sname(107) != ("none", "ch", "3", "2-4"):
        raise ValueError("stratum names differ")
    if unit_stat(C, "p1", ch("a", "b"), "A") != (7, math.log1p(2), 1.0) or unit_stat(C, "p1", ch("a", "b"), "B")[0] != 57:
        raise ValueError("unit statistic differs")
    # label and ring units from locus text
    loc, total = loci_of(SAMPLE.splitlines())
    want = {"label": [("A", "f1r", ("ch", "o", "l")), ("none", "f2r", ("sh", "o", "l")), ("B", "f3r", ("ch", "a", "i", "i", "n"))],
            "ring": [("A", "f1r", ("sh", "e", "d", "y")), ("none", "f2r", ("ch", "e", "k", "y"))]}
    if loc != want:
        raise ValueError(f"locus units differ: {loc}")
    if total != {"label": 5, "label_readable": 4, "ring": 3, "ring_readable": 3}:
        raise ValueError(f"locus totals differ: {total}")
    Cl = corpus(L, "label", loc=loc)
    if [u[3] for u in Cl["units"]].count(1) != 3 or [u[3] for u in corpus(L, "ring", loc=loc)["units"]].count(1) != 2:
        raise ValueError("label or ring units differ")
    el = encode(Cl)
    if sorted(set(el["st"][el["lab"] == 1] // NB)) != [0, 1, 2]:
        raise ValueError("language strata of label units differ")
    # difference of means on hand numbers: strata 2 and 6 weigh 2 and 6, a third has too few units
    N1 = np.zeros(NS); S1 = np.zeros(NS); N0 = np.zeros(NS); S0 = np.zeros(NS)
    N1[[0, 1, 2]], S1[[0, 1, 2]], N0[[0, 1, 2]], S0[[0, 1, 2]] = [2, 6, 1], [4, 6, 1], [5, 10, 9], [5, 15, 9]
    d = float(dstat(N1, S1, N0, S0))
    if abs(d - (2 * 1 + 6 * -.5) / 8) > 1e-12:
        raise ValueError(f"d differs: {d}")
    e = dict(P=2, pg=np.array([0] * 7 + [1] * 7), lab=np.array(([1] * 2 + [0] * 5) * 2), st=np.zeros(14, dtype=int),
             s=np.array(([2.] * 2 + [1.] * 5) * 2))
    dd, lo, hi = interval(e, e["st"], e["s"], mult(2, 1))
    if not (abs(dd - 1) < 1e-9 and abs(lo - 1) < 1e-9 and abs(hi - 1) < 1e-9):
        raise ValueError("interval differs for equal pages")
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
    if one(.1, .5) != "prefix" or one(-.1, .5) != "lexical" or one(-.5, -.1) != "below" or one(0, .4) != "lexical":
        raise ValueError("calls differ")
    if verdict(False, .1, .5) != "untestable" or verdict(True, -.5, -.1) != "mixed":
        raise ValueError("verdicts differ")
    if overall(["prefix", "prefix"]) != "prefix" or overall(["prefix", "lexical"]) != "mixed" or overall(["lexical", "untestable"]) != "untestable":
        raise ValueError("overall calls differ")
    if not (gate_a(16) and not gate_a(15) and gate_b(16, 4) and not gate_b(15, 4) and not gate_b(16, 5)) or HITS != 16 or FALSE_MAX != 4:
        raise ValueError("gate thresholds differ")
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
    Cs = corpus(synth("prefix", 7))
    e = encode(Cs)
    st, s, s01, kept = plant(Cs, e, "prefix", np.random.default_rng(1))
    ls = e["lab"] == 1
    if (st[~ls] != e["st"][~ls]).any() or (s[~ls] != e["s"][~ls]).any():
        raise ValueError("a plant changed a mid-line unit")
    if ((st[ls] // NB) != (e["st"][ls] // NB)).any():
        raise ValueError("a plant changed a unit's language")
    if (((st[ls] % NB) // NF % NL) != ((e["st"][ls] % NB) // NF % NL)).any() and kept == 0:
        raise ValueError("a plant changed a unit's length")
    print("fixture ok")


def sets_for(L, loc, kind, pages):
    return corpus(L, kind, pages, loc)


def prep(dl, name):
    L = read(dl, name) + read_none(dl, name)
    loc, total = read_loci(dl, name)
    pages = {u[1] for u in corpus(L, "restart")["units"] if u[3]}
    return L, loc, total, pages


def run_count(dl, out, names):
    fixture()
    res = {}
    for name in names:
        L, loc, total, pages = prep(dl, name)
        row = dict(loci=total)
        for kind in MAIN + BESIDE:
            e = encode(corpus(L, kind, pages if kind == "linestart" and False else None, loc))
            n1, n0 = counts(e)
            inc = (n1 >= MIN_LS) & (n0 >= MIN_MID)
            by = {lg: int(((np.array(e["lang"]) == lg) & (e["lab"] == 1)).sum()) for lg in LANGS}
            row[kind] = dict(ls=int(n1.sum()), by_language=by, mid=int(n0.sum()), pages=e["P"], included=int(inc.sum()),
                             ls_included=int(n1[inc].sum()), n1=n1.astype(int).tolist(), n0=n0.astype(int).tolist())
            print(name, kind, {k: row[kind][k] for k in ("ls", "by_language", "mid", "pages", "included", "ls_included")})
        res[name] = row
    (out / "count.json").write_text(json.dumps(res))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        L, loc, total, pages = prep(dl, name)
        for kind in MAIN:
            C = corpus(L, kind, None, loc)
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
                                  mean_d=float(np.nanmean([x["d"] for x in copies])))
            row["gate_a"] = gate_a(row["prefix"]["calls"]["prefix"])
            row["gate_b"] = gate_b(row["lex"]["calls"]["lexical"], row["lex"]["calls"]["prefix"])
            row["testable"] = bool(row["gate_a"] and row["gate_b"])
            print(name, kind, {k: row[k] for k in ("units", "mid", "pages", "gate_a", "gate_b", "testable")}, row["prefix"]["calls"], row["lex"]["calls"], "kept", row["prefix"]["kept"], row["lex"]["kept"])
            (out / f"gate_{name}_{kind}.json").write_text(json.dumps(row))


def masked(e, M, mask):
    n, sm = sums(e, e["st"], e["s"])
    m = mask.astype(float)
    d = float(dstat(m * n[1].sum(0), m * sm[1].sum(0), n[0].sum(0), sm[0].sum(0)))
    b = dstat(m * (M @ n[1]), m * (M @ sm[1]), M @ n[0], M @ sm[0])
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    return dict(d=d, lo=float(lo), hi=float(hi), units=int(((m * n[1].sum(0)) * ((n[1].sum(0) >= MIN_LS) & (n[0].sum(0) >= MIN_MID))).sum()))


SPLITS = {"f(chR) 20+": lambda k: k % NF == 4, "f(chR) under 20": lambda k: k % NF < 4,
          "ch": lambda k: (k % NB) // (NL * NF) == 0, "sh": lambda k: (k % NB) // (NL * NF) == 1}


def block(e, M, splits=True):
    d, lo, hi = interval(e, e["st"], e["s"], M)
    d01, lo01, hi01 = interval(e, e["st"], e["s01"], M)
    n1, n0 = counts(e)
    inc = (n1 >= MIN_LS) & (n0 >= MIN_MID)
    n, sm = sums(e, e["st"], e["s"])
    cells = [dict(k=int(k), stratum=list(sname(int(k))), n1=int(n1[k]), n0=int(n0[k]), s1=float(sm[1].sum(0)[k] / n1[k]),
                  s0=float(sm[0].sum(0)[k] / n0[k])) for k in np.flatnonzero(inc)]
    sp = {name: masked(e, M, np.array([fn(k) for k in range(NS)])) for name, fn in SPLITS.items()} if splits else {}
    return dict(units=int(n1.sum()), mid=int(n0.sum()), pages=e["P"], included=int(inc.sum()), ls_included=int(n1[inc].sum()),
                d=d, lo=lo, hi=hi, d01=d01, lo01=lo01, hi01=hi01, cells=cells, splits=sp)


def run_score(dl, out, names):
    fixture()
    for name in names:
        L, loc, total, pages = prep(dl, name)
        for kind in MAIN:
            g = json.loads((out / f"gate_{name}_{kind}.json").read_text())
            C = corpus(L, kind, None, loc)
            res = dict(testable=g["testable"], gate_a=g["gate_a"], gate_b=g["gate_b"])
            e = encode(C)
            res["AB"] = block(e, mult(e["P"], SEED))
            res["call"] = verdict(g["testable"], res["AB"]["lo"], res["AB"]["hi"])
            for k, sec in enumerate("AB"):
                es = encode(C, (sec,))
                res[sec] = block(es, mult(es["P"], SEED + 1 + k))
            print(name, kind, res["call"], {k: round(res["AB"][k], 3) for k in ("d", "lo", "hi", "d01")})
            (out / f"score_{name}_{kind}.json").write_text(json.dumps(res))


def run_beside(dl, out, names):
    fixture()
    for name in names:
        L, loc, total, pages = prep(dl, name)
        res = {}
        for i, kind in enumerate(BESIDE):
            C = corpus(L, kind, None, loc)
            e = encode(C)
            res[kind] = block(e, mult(e["P"], SEED + 10 + i))
            for k, sec in enumerate("AB"):
                es = encode(C, (sec,))
                res[kind][sec] = block(es, mult(es["P"], SEED + 20 + 2 * i + k), False)
            print(name, kind, {x: round(res[kind][x], 3) for x in ("d", "lo", "hi", "units")})
        (out / f"beside_{name}.json").write_text(json.dumps(res))


def fmt(x):
    return f"{x:+.3f}"


def run_report(dl, out, names):
    md = ["# T779 tables\n"]
    cnt = json.loads((out / "count.json").read_text())
    md += ["## Units, mid-line pool and strata with both classes (before any observed D)\n",
           "| Reading | Unit set | Units | A | B | none | Mid-line pool | Pages | Strata included | Units in included strata |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, row in cnt.items():
        for kind in MAIN + BESIDE:
            r = row[kind]
            b = r["by_language"]
            md.append(f"| {name} | {kind} | {r['ls']} | {b['A']} | {b['B']} | {b['none']} | {r['mid']} | {r['pages']} | {r['included']} | {r['ls_included']} |")
    md += ["", "Loci in the readings:\n", "| Reading | Label loci | Readable first token | Ring and circle loci | Readable first token |", "|---|---:|---:|---:|---:|"]
    for name, row in cnt.items():
        t = row["loci"]
        md.append(f"| {name} | {t['label']} | {t['label_readable']} | {t['ring']} | {t['ring_readable']} |")
    md += ["", "## Unit / mid-line pool per language, prefix, length and f(chR) bin (before any observed D)\n"]
    for name, row in cnt.items():
        for kind in MAIN:
            for li, lang in enumerate(LANGS):
                n1, n0 = row[kind]["n1"], row[kind]["n0"]
                md += [f"**{name} {kind}, language {lang}**\n", "| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |", "|---|---|---|---|---|---|---|"]
                for p in range(2):
                    for n in range(NL):
                        ks = [li * NB + (p * NL + n) * NF + b for b in range(NF)]
                        md.append(f"| {PRE[p]} | {n + 2 if n < 4 else '6+'} | " + " | ".join(f"{n1[k]} / {n0[k]}" for k in ks) + " |")
                md.append("")
    gs = {(n, k): json.loads((out / f"gate_{n}_{k}.json").read_text()) for n in names for k in MAIN if (out / f"gate_{n}_{k}.json").exists()}
    if not gs:
        (out / "tables.md").write_text("\n".join(md))
        return
    md += ["## Gates: 20 copies each\n",
           "| Reading | Unit set | Prefix plant called prefix (need 16) | lexical | below | Lexical plant called lexical (need 16) | prefix (limit 4) | below | Mean D prefix plant | Mean D lexical plant | Testable |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|"]
    for (n, k), g in gs.items():
        a, b = g["prefix"]["calls"], g["lex"]["calls"]
        md.append(f"| {n} | {k} | {a['prefix']} | {a['lexical']} | {a['below']} | {b['lexical']} | {b['prefix']} | {b['below']} | {fmt(g['prefix']['mean_d'])} | {fmt(g['lex']['mean_d'])} | {'yes' if g['testable'] else 'no'} |")
    ss = {(n, k): json.loads((out / f"score_{n}_{k}.json").read_text()) for n in names for k in MAIN if (out / f"score_{n}_{k}.json").exists()}
    if not ss:
        (out / "tables.md").write_text("\n".join(md))
        return
    md += ["", "## D: unit minus mid-line, mean of log(1 + f(R)) within language, prefix, length and f(chR) strata\n",
           "| Reading | Unit set | Section | Units (in included strata) | D | 95% interval | Old 0/1 rest-is-a-word, same strata | 95% interval | Call |", "|---|---|---|---:|---:|---|---:|---|---|"]
    for (n, k), r in ss.items():
        for sec in ("AB", "A", "B"):
            b = r[sec]
            call = r["call"] if sec == "AB" else "post hoc"
            if not b["ls_included"]:
                md.append(f"| {n} | {k} | {sec} | {b['units']} (0) | none in counted strata | | | | {call} |")
                continue
            md.append(f"| {n} | {k} | {sec} | {b['units']} ({b['ls_included']}) | {fmt(b['d'])} | [{fmt(b['lo'])}, {fmt(b['hi'])}] | {fmt(b['d01'])} | [{fmt(b['lo01'])}, {fmt(b['hi01'])}] | {call} |")
    md += ["", "## Overall call per unit set (both readings; prefix = start, lexical = running text)\n", "| Unit set | ZL3b | IT2a | Overall |", "|---|---|---|---|"]
    for k in MAIN:
        vs = [ss[(n, k)]["call"] for n in names if (n, k) in ss]
        md.append(f"| {k} | " + " | ".join(vs) + f" | {overall(vs)} |")
    bs = {n: json.loads((out / f"beside_{n}.json").read_text()) for n in names if (out / f"beside_{n}.json").exists()}
    if bs:
        md += ["", "## Beside: T776 line starts and T778 restarts with the language stratum (no new gates; run after the gates)\n",
               "| Reading | Unit set | Section | Units (in included strata) | D | 95% interval |", "|---|---|---|---:|---:|---|"]
        for n, r in bs.items():
            for kind in BESIDE:
                for sec in ("AB", "A", "B"):
                    b = r[kind][sec] if sec != "AB" else r[kind]
                    if not b["ls_included"]:
                        continue
                    md.append(f"| {n} | {kind} | {sec} | {b['units']} ({b['ls_included']}) | {fmt(b['d'])} | [{fmt(b['lo'])}, {fmt(b['hi'])}] |")
    md += ["", "## Post hoc: D within parts of the strata (seen after the call; no gate)\n",
           "| Reading | Unit set | Section | Part | Units | D | 95% interval |", "|---|---|---|---|---:|---:|---|"]
    for (n, k), r in ss.items():
        for sec in ("AB", "A", "B"):
            for part, v in r[sec]["splits"].items():
                if not v["units"]:
                    continue
                md.append(f"| {n} | {k} | {sec} | {part} | {v['units']} | {fmt(v['d'])} | [{fmt(v['lo'])}, {fmt(v['hi'])}] |")
    md += ["", "## Mean s by included stratum\n"]
    for (n, k), r in ss.items():
        md += [f"**{n} {k}**\n", "| Language | Prefix | Length | f(chR) | Unit n | mean s | Mid-line n | mean s |", "|---|---|---|---|---:|---:|---:|---:|"]
        for c in r["AB"]["cells"]:
            lg, p, ln, fb = c["stratum"]
            md.append(f"| {lg} | {p} | {ln} | {fb} | {c['n1']} | {c['s1']:.3f} | {c['n0']} | {c['s0']:.3f} |")
        md.append("")
    (out / "tables.md").write_text("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]), Path(ARGS[5])
    phase = ARGS[6]
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    {"fixture": lambda *a: fixture(), "count": run_count, "gate": run_gate, "score": run_score, "beside": run_beside, "report": run_report}[phase](dl, out, names)
