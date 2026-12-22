"""T769 (exploratory). Is the vertical echo strongest where the word above starts squarely above? Plan: results/t769/plan.md.

Usage: t769_gap.py REPO BIBLES SCRIPTS DL OUTDIR fixture|repro|count|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Units are T768's (its pairing, strata and cell loader are imported unchanged).
"""
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t768_echo as T  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, BOOT, TRIALS, PLANT, FLAT_MAX = 769, 2000, 20, 1.10, 2
HITS = 15 if MUTATE == "cut" else 16
NEAR = 2 if MUTATE == "cuts" else 1
FAR = 3
NL, GMAX = 8, 6
SECTIONS, READINGS = T.SECTIONS, T.READINGS


def offs(ws):
    if MUTATE != "space":
        return T.offsets(ws)
    o, x = [], 0
    for w in ws:
        o.append(x)
        x += len(w)
    return o, x


def bin3(g):
    return 0 if g <= NEAR else (2 if g >= FAR else 1)


def rows(L):
    """T768's units with their gap: (key, lo glyph, offset partner glyph, g, partner length, lo word, partner word).
    g is the lower word's start offset minus the offset partner's start offset, in glyphs with one per space."""
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not T.same_para(L, i - 1, i) or not (T.ok(a) and T.ok(b)):
            continue
        oa, _ = offs(a[2])
        ob, nb = offs(b[2])
        for k in range(1, len(b[2]) - 1):
            c = T.cover(a[2], oa, ob[k])
            if k >= len(a[2]) or c == k:
                continue
            out.append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), b[2][k][0], a[2][c][0], ob[k] - oa[c], len(a[2][c]),
                        tuple(b[2][k]), tuple(a[2][c])))
    return out


def encode(rs, mode="ns"):
    """mode ns: bins near / mid / far; len: the same with the partner's length in the stratum; g: one bin per gap 0..6+."""
    st, gl, pg, wd = {}, {}, {}, {}

    def binof(r):
        return min(r[3], GMAX) if mode == "g" else bin3(r[3])

    def lenof(r):
        return min(r[4], NL) - 1 if mode == "len" else 0

    S = np.array([st.setdefault((r[0], binof(r), lenof(r)), len(st)) for r in rs])
    P = np.array([pg.setdefault(r[0][0], len(pg)) for r in rs])
    order = np.argsort(S, kind="stable")

    def col(f):
        return np.array([f(r) for r in rs])[order]

    c = dict(S=S[order], P=P[order], B=col(binof), Ln=col(lenof), g=col(lambda r: r[3]), n_units=len(rs), npg=len(pg), ns=len(st),
             nb=GMAX + 1 if mode == "g" else 3, nl=NL if mode == "len" else 1)
    for name, j in (("lo", 1), ("off", 2)):
        c[name] = np.array([gl.setdefault(r[j], len(gl)) for r in rs])[order]
    c["ng"] = len(gl)
    for name, j in (("low", 5), ("offw", 6)):
        c[name] = np.array([wd.setdefault(r[j], len(wd)) for r in rs])[order]
    c["nw"] = len(wd)
    sp, sb, sl = np.zeros(len(st), dtype=int), np.zeros(len(st), dtype=int), np.zeros(len(st), dtype=int)
    sp[c["S"]], sb[c["S"]], sl[c["S"]] = c["P"], c["B"], c["Ln"]
    c.update(sp=sp, sb=sb, sl=sl)
    m = np.zeros((c["ns"], c["ng"]))
    np.add.at(m, (c["S"], c["off"]), 1)
    c["coff"] = m
    c["n"] = np.bincount(c["S"], minlength=c["ns"]).astype(float)
    return c


def tally(c, lo, words=False):
    """Observed hits and exact exchange expectations per (bin, length class, page), plus unit counts.
    words: a hit needs a different word, and the expectation drops pairs of the same word."""
    cl = np.zeros((c["ns"], c["ng"]))
    np.add.at(cl, (c["S"], lo), 1)
    e = (cl * c["coff"]).sum(1)
    hit = lo == c["off"]
    if words:
        if MUTATE != "words":
            hit = hit & (c["low"] != c["offw"])
            kl, nl_ = np.unique(c["S"] * c["nw"] + c["low"], return_counts=True)
            ko, no_ = np.unique(c["S"] * c["nw"] + c["offw"], return_counts=True)
            common, il, io = np.intersect1d(kl, ko, return_indices=True)
            e = e - np.bincount(common // c["nw"], weights=nl_[il] * no_[io], minlength=c["ns"])
    shape = (c["nb"], c["nl"], c["npg"])
    O, E, N = np.zeros(shape), np.zeros(shape), np.zeros(shape)
    np.add.at(O, (c["B"], c["Ln"], c["P"]), hit)
    np.add.at(E, (c["sb"], c["sl"], c["sp"]), e / c["n"])
    np.add.at(N, (c["B"], c["Ln"], c["P"]), 1)
    return O, E, N


def diff(near, far):
    return far - near if MUTATE == "sign" else near - far


def stat(t):
    O, E, _ = t
    o, e = O.sum((1, 2)), E.sum((1, 2))
    with np.errstate(invalid="ignore", divide="ignore"):
        oe = o / e
    return dict(oe=[float(x) for x in oe], o=[float(x) for x in o], e=[float(x) for x in e], d=float(diff(oe[0], oe[2])))


def draws_of(t, rng, draws=BOOT):
    """Per-draw page sums, shape (draws, bins, lengths), of a whole-page bootstrap."""
    npg = t[0].shape[2]
    ix = rng.integers(0, npg, (draws, npg))
    M = np.zeros((draws, npg))
    for j in range(npg):
        M[:, j] = (ix == j).sum(1)
    return [np.einsum("dp,blp->dbl", M, x) for x in t]


def matched_d(O, E, N):
    """Near against far with the far units reweighted to the near units' length mix; lengths in both only. Arrays (..., bins, lengths)."""
    n0, n2 = N[..., 0, :], N[..., 2, :]
    common = (n0 > 0) & (n2 > 0)
    a = np.where(common, n0 / np.where(n2 > 0, n2, 1), 0.0)
    if MUTATE == "nolen":
        a, common = np.ones_like(a), np.ones_like(common)
    near = (O[..., 0, :] * common).sum(-1) / (E[..., 0, :] * common).sum(-1)
    far = (a * O[..., 2, :] * common).sum(-1) / (a * E[..., 2, :] * common).sum(-1)
    return diff(near, far)


def interval(t, rng, which="d"):
    Os, Es, Ns = draws_of(t, rng)
    if which == "d":
        d = diff(Os[:, 0].sum(-1) / Es[:, 0].sum(-1), Os[:, 2].sum(-1) / Es[:, 2].sum(-1))
    else:
        d = matched_d(Os, Es, Ns)
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def verdict(testable, lo, hi):
    if not testable:
        return "untestable"
    return "glance" if lo > 0 else ("reversed" if hi < 0 else "flat")


def enough(h):
    return h >= HITS


def weights(c, kind):
    near = c["g"] <= 1
    if MUTATE == "plantflat" and kind == "strong":
        return np.ones(len(near))
    return {"strong": near.astype(float), "flat": np.ones(len(near)), "weak": np.where(near, 1.0, .5)}[kind]


def exchange(c, rng):
    return c["lo"][np.argsort(c["S"] + rng.random(len(c["S"])))]


def plant(c, lo, q, rng, kind):
    return np.where(rng.random(len(lo)) < q * weights(c, kind), c["off"], lo)


def total_oe(t):
    s = stat(t)
    return sum(s["o"]) / sum(s["e"])


def calibrate(c, goal, kind):
    bases = [exchange(c, np.random.default_rng(SEED * 1000 + 900 + j)) for j in range(3)]

    def reach(q):
        return sum(total_oe(tally(c, plant(c, b, q, np.random.default_rng(SEED * 1000 + 950 + j), kind))) for j, b in enumerate(bases)) / 3

    if reach(1.0) < goal:
        return 1.0, reach(1.0)
    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if reach(mid) < goal:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, reach((lo + hi) / 2)


def cell_units(dl, name, section):
    return rows(T.cell_rows(dl, name, section))


def split_row(rs):
    cnt = Counter(bin3(r[3]) for r in rs)
    ln = {b: (sum(r[4] for r in rs if bin3(r[3]) == b) / max(cnt[b], 1)) for b in (0, 1, 2)}
    return dict(units=len(rs), pages=len({r[0][0] for r in rs}), near=cnt[0], mid=cnt[1], far=cnt[2], mean_len=dict(near=ln[0], mid=ln[1], far=ln[2]),
                gaps={str(g): sum(1 for r in rs if min(r[3], GMAX) == g) for g in range(GMAX + 1)})


def run_count(dl, out, names):
    res = {n: {s: split_row(cell_units(dl, n, s)) for s in SECTIONS} for n in names}
    (out / "count.json").write_text(json.dumps(res, indent=1))
    for n, v in res.items():
        for s, r in v.items():
            print(n, s, r["units"], r["near"], r["mid"], r["far"], {k: round(x, 2) for k, x in r["mean_len"].items()}, flush=True)


def run_gate(dl, out, names):
    fixture()
    for name in names:
        res = {}
        for section in SECTIONS:
            rs = cell_units(dl, name, section)
            c = encode(rs)
            row = dict(units=len(rs), pages=c["npg"], near=int((c["B"] == 0).sum()), far=int((c["B"] == 2).sum()))
            for kind in ("strong", "flat", "weak"):
                q, got = calibrate(c, PLANT, kind)
                copies = []
                for i in range(TRIALS):
                    lo = plant(c, exchange(c, np.random.default_rng(SEED * 1000 + i)), q, np.random.default_rng(SEED * 1000 + 100 + i), kind)
                    t = tally(c, lo)
                    lo_, hi_ = interval(t, np.random.default_rng(SEED * 1000 + 200 + i))
                    s = stat(t)
                    copies.append(dict(d=s["d"], oe_near=s["oe"][0], oe_far=s["oe"][2], total=total_oe(t), lo=lo_, hi=hi_, detected=bool(lo_ > 0)))
                row[kind] = dict(q=q, calibrated=got, detected=sum(x["detected"] for x in copies), copies=copies,
                                 mean_d=float(np.mean([x["d"] for x in copies])), mean_total=float(np.mean([x["total"] for x in copies])))
            plain = []
            for i in range(TRIALS):
                t = tally(c, exchange(c, np.random.default_rng(SEED * 1000 + 500 + i)))
                lo_, hi_ = interval(t, np.random.default_rng(SEED * 1000 + 600 + i))
                plain.append(dict(lo=lo_, hi=hi_))
            row["false_up"], row["false_down"] = sum(x["lo"] > 0 for x in plain), sum(x["hi"] < 0 for x in plain)
            row["testable"] = enough(row["strong"]["detected"])
            row["flat_ok"] = row["flat"]["detected"] <= FLAT_MAX
            res[section] = row
            print(name, section, {k: v for k, v in row.items() if k not in ("strong", "flat", "weak")},
                  {k: row[k]["detected"] for k in ("strong", "flat", "weak")}, flush=True)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))


def summary(t, seed, which=None):
    s = stat(t)
    lo, hi = interval(t, np.random.default_rng(seed))
    return dict(s, lo=lo, hi=hi)


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        res = {}
        for section in SECTIONS:
            rs = cell_units(dl, name, section)
            c = encode(rs)
            row = dict(split_row(rs), testable=gate[section]["testable"], flat_ok=gate[section]["flat_ok"])
            row["main"] = summary(tally(c, c["lo"]), SEED)
            row["call"] = verdict(row["testable"], row["main"]["lo"], row["main"]["hi"])
            cw = encode(rs)
            row["words"] = summary(tally(cw, cw["lo"], words=True), SEED + 10)
            cl = encode(rs, "len")
            tl = tally(cl, cl["lo"])
            row["matched_d"] = float(matched_d(*(x.sum(-1) for x in tl)))
            row["matched_ci"] = interval(tl, np.random.default_rng(SEED + 20), which="m")
            row["len_split"] = summary(tl, SEED + 30)
            cg = encode(rs, "g")
            O, E, N = tally(cg, cg["lo"])
            row["by_gap"] = [dict(g=g, n=int(N[g].sum()), oe=float(O[g].sum() / E[g].sum()) if E[g].sum() else None) for g in range(GMAX + 1)]
            res[section] = row
            print(name, section, row["call"], flush=True)
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))


def run_repro(dl, out, names):
    res = {}
    for name in names:
        for section in SECTIONS:
            L = T.cell_rows(dl, name, section)
            mine = [(r[0], r[1], r[2]) for r in rows(L)]
            theirs = [(u[0], u[1], u[2]) for u in T.units(L)]
            res[f"{name}_{section}"] = dict(units=len(mine), equal=mine == theirs)
            print(name, section, res[f"{name}_{section}"], flush=True)
    (out / "repro.json").write_text(json.dumps(res, indent=1))


def fmt(x, n=3):
    return f"{x:.{n}f}"


def run_report(out):
    cnt = json.loads((out / "count.json").read_text())
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS if (out / f"gate_{n}.json").exists()}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    md = ["## Split counts (units: partners differ)", "", "| Cell | Units | Near g<=1 | Mid g=2 | Far g>=3 | Mean partner length near / mid / far |", "|---|---:|---:|---:|---:|---|"]
    for n, v in cnt.items():
        for s, r in v.items():
            ml = r["mean_len"]
            md.append(f"| {n} {s} | {r['units']} | {r['near']} | {r['mid']} | {r['far']} | {ml['near']:.2f} / {ml['mid']:.2f} / {ml['far']:.2f} |")
    if gates:
        md += ["", "## Gate: 1.10 planted on the offset partner, 20 copies per plant", "",
               "| Cell | Strong (g<=1 only) found | Testable | Flat found | Flat <= 2 | Weak found | Mean d strong | False up | False down |", "|---|---:|:---:|---:|:---:|---:|---:|---:|---:|"]
        for n, g in gates.items():
            for s, r in g.items():
                md.append(f"| {n} {s} | {r['strong']['detected']} | {'yes' if r['testable'] else 'no'} | {r['flat']['detected']} | {'yes' if r['flat_ok'] else 'no'} | "
                          f"{r['weak']['detected']} | {r['strong']['mean_d']:+.3f} | {r['false_up']} | {r['false_down']} |")
    if scores:
        md += ["", "## Echo O/E by gap bin and near minus far", "",
               "| Cell | O/E near | O/E mid | O/E far | Near - far | 95% interval | Call |", "|---|---:|---:|---:|---:|---|---|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                m = r["main"]
                md.append(f"| {n} {s} | {fmt(m['oe'][0])} | {fmt(m['oe'][1])} | {fmt(m['oe'][2])} | {m['d']:+.3f} | [{m['lo']:+.3f}, {m['hi']:+.3f}] | {r['call']} |")
        md += ["", "## Beside: whole-word repeats removed, and far matched to near on the partner's length", "",
               "| Cell | Words differ: near | far | near - far | 95% interval | Length matched near - far | 95% interval |", "|---|---:|---:|---:|---|---:|---|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                w = r["words"]
                md.append(f"| {n} {s} | {fmt(w['oe'][0])} | {fmt(w['oe'][2])} | {w['d']:+.3f} | [{w['lo']:+.3f}, {w['hi']:+.3f}] | {r['matched_d']:+.3f} | [{r['matched_ci'][0]:+.3f}, {r['matched_ci'][1]:+.3f}] |")
        md += ["", "## Beside: O/E by gap g (strata with the gap)", "", "| Cell | " + " | ".join(f"g={g}" if g < GMAX else f"g>={g}" for g in range(GMAX + 1)) + " |",
               "|---|" + "---:|" * (GMAX + 1)]
        for n, sc in scores.items():
            for s, r in sc.items():
                md.append(f"| {n} {s} | " + " | ".join(f"{fmt(x['oe'], 2)} ({x['n']})" for x in r["by_gap"]) + " |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def line(page, words, start=False, end=False):
    return T.line(page, words, start, end)


def fixture():
    A = ["qo", "ka", "tol", "da"]
    L = [line("p1", A, start=True), line("p1", ["o", "tol", "ka", "dal", "so"], end=True),
         line("p2", A, start=True), line("p2", ["da", "ka", "qo", "tol", "o", "ko"], end=True),
         line("p3", A, start=True), line("p3", ["o"] * 6, end=True),
         line("p4", ["qo", "ka", "tol", "da", "so", "ko"], start=True), line("p4", ["o", "o", "tol", "ka"], end=True),
         line("p5", ["o", "t", "k", "d"], start=True), line("p5", ["qqqqqqq", "ssssss", "cc", "o", "y"], end=True)]
    rs = rows(L)
    if [(r[3], r[4]) for r in rs] != [(2, 2), (3, 3), (3, 3), (2, 2), (1, 2), (0, 3), (2, 2), (1, 2), (2, 1), (9, 1)]:
        raise ValueError(f"gaps and partner lengths differ: {[(r[3], r[4]) for r in rs]}")
    if [bin3(r[3]) for r in rs] != [1, 2, 2, 1, 0, 0, 1, 0, 1, 2]:
        raise ValueError("bins differ")
    if [(r[0], r[1], r[2]) for r in rs] != [(u[0], u[1], u[2]) for u in T.units(L)]:
        raise ValueError("units differ from T768's")
    if bin3(1) != 0 or bin3(2) != 1 or bin3(3) != 2:
        raise ValueError("cuts differ")
    # tally against a hand count: bin 0 stratum of four units (E 2, O 1), bin 2 stratum of two (E 1, O 2), one page each
    c = dict(S=np.array([0, 0, 0, 0, 1, 1]), P=np.array([0, 0, 0, 0, 1, 1]), B=np.array([0, 0, 0, 0, 2, 2]), Ln=np.zeros(6, dtype=int), g=np.array([0, 0, 1, 1, 4, 5]),
             lo=np.array([0, 0, 1, 1, 0, 1]), off=np.array([0, 1, 0, 0, 0, 1]), low=np.array([0, 0, 1, 1, 0, 1]), offw=np.array([0, 1, 0, 0, 0, 1]), nw=2,
             ns=2, ng=2, npg=2, nb=3, nl=1, sp=np.array([0, 1]), sb=np.array([0, 2]), sl=np.zeros(2, dtype=int), n=np.array([4.0, 2.0]))
    m = np.zeros((2, 2))
    np.add.at(m, (c["S"], c["off"]), 1)
    c["coff"] = m
    O, E, N = tally(c, c["lo"])
    if O[0].tolist() != [[1, 0]] or E[0].tolist() != [[2, 0]] or O[2].tolist() != [[0, 2]] or E[2].tolist() != [[0, 1]] or N[0].tolist() != [[4, 0]]:
        raise ValueError(f"tally differs: {O.tolist()} {E.tolist()}")
    s = stat((O, E, N))
    if abs(s["d"] - (.5 - 2.0)) > 1e-12 or abs(s["oe"][0] - .5) > 1e-12:
        raise ValueError(f"stat differs: {s}")
    # words: exact expectation by enumerating every placement of the lower words
    lw, ow = [0, 0, 1, 2], [0, 3, 1, 3]
    fg = {0: "a", 1: "b", 2: "a", 3: "a"}
    perms = list(itertools.permutations(range(4)))
    brute = sum(sum(fg[lw[p[i]]] == fg[ow[i]] and lw[p[i]] != ow[i] for i in range(4)) for p in perms) / len(perms)
    cw = dict(S=np.zeros(4, dtype=int), P=np.zeros(4, dtype=int), B=np.zeros(4, dtype=int), Ln=np.zeros(4, dtype=int), g=np.zeros(4, dtype=int),
              lo=np.array([0, 0, 1, 0]), off=np.array([0, 0, 1, 0]), low=np.array(lw), offw=np.array(ow), nw=4, ns=1, ng=2, npg=1, nb=3, nl=1,
              sp=np.zeros(1, dtype=int), sb=np.zeros(1, dtype=int), sl=np.zeros(1, dtype=int), n=np.array([4.0]))
    mm = np.zeros((1, 2))
    np.add.at(mm, (cw["S"], cw["off"]), 1)
    cw["coff"] = mm
    Ow, Ew, _ = tally(cw, cw["lo"], words=True)
    if abs(Ew.sum() - brute) > 1e-12 or Ow.sum() != 2:
        raise ValueError(f"word-excluded expectation differs: {Ew.sum()} {brute} {Ow.sum()}")
    # length-matched far, by hand: near n (2, 1), far n (1, 3); far O (1, 3), E (.5, 2); near O (1, 1), E (1, 1) at lengths 2, 3
    N3 = np.zeros((3, 2))
    O3, E3 = np.zeros((3, 2)), np.zeros((3, 2))
    N3[0], N3[2] = [2, 1], [1, 3]
    O3[0], O3[2], E3[0], E3[2] = [1, 1], [1, 3], [1, 1], [.5, 2]
    want = 1.0 - 3.0 / (2 * .5 + 2 / 3)
    if abs(matched_d(O3, E3, N3) - want) > 1e-12:
        raise ValueError(f"matched d differs: {matched_d(O3, E3, N3)} {want}")
    N4 = N3.copy()
    N4[2, 0] = 0
    if abs(matched_d(O3, E3, N4) - (1.0 - 3 / 2)) > 1e-12:
        raise ValueError("length present on one side only should drop out")
    Op, Ep = np.zeros((3, 1, 8)), np.full((3, 1, 8), 2.0)
    Op[0], Op[1], Op[2] = 3, 2, 1
    same = (Op, Ep, np.ones((3, 1, 8)))
    lo_, hi_ = interval(same, np.random.default_rng(1))
    if abs(lo_ - hi_) > 1e-12 or abs(lo_ - stat(same)["d"]) > 1e-12:
        raise ValueError("equal pages should give a point interval")
    rng = np.random.default_rng(3)
    big = encode([((f"p{i % 20}", 0, i % 2), g1, g2, int(rng.integers(0, 8)), 3, (g1, i), (g2, i + 1)) for i in range(4000)
                  for g1, g2 in [tuple(rng.choice(list("abcd"), 2, p=[.4, .3, .2, .1]))]])
    near = big["g"] <= 1
    full = plant(big, big["lo"], 1.0, np.random.default_rng(1), "strong")
    if not (full[near] == big["off"][near]).all():
        raise ValueError("strong plant differs")
    if (full[~near] != big["lo"][~near]).any():
        raise ValueError("strong plant touched far units")
    if not (plant(big, big["lo"], 1.0, np.random.default_rng(1), "flat") == big["off"]).all():
        raise ValueError("flat plant differs")
    wk = plant(big, big["lo"], 1.0, np.random.default_rng(1), "weak")
    if not (wk[near] == big["off"][near]).all() or not .3 < (wk[~near] == big["off"][~near]).mean() < .8:
        raise ValueError("weak plant differs")
    q, got = calibrate(big, 1.10, "strong")
    if abs(got - 1.10) > .02 or not 0 < q < 1:
        raise ValueError(f"calibration differs: {q} {got}")
    cases = [(False, .1, .3, "untestable"), (True, .01, .3, "glance"), (True, -.3, -.01, "reversed"), (True, -.1, .2, "flat"), (True, 0.0, .2, "flat")]
    got = [verdict(*x[:3]) for x in cases]
    if got != [x[3] for x in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16):
        raise ValueError("gate threshold differs")
    if diff(1.5, 1.0) != .5:
        raise ValueError("difference sign differs")


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "repro":
        run_repro(dl, out, names)
    elif phase == "count":
        run_count(dl, out, names)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
