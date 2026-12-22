"""T773 (exploratory). Is the line-above reuse plain clustering by running word distance? Plan: results/t773/plan.md.

Usage: t773_distance.py REPO BIBLES SCRIPTS DL OUTDIR fixture|count|gate|score|report [READING,...] [--inner] [--mutate=NAME]
READING is ZL3b or IT2a. Loader, strata, vocabulary and reuse relation are T768's and T771's, imported unchanged.
Each mid-line word pairs with the earlier word D words back in its paragraph (D = 3..12). That word stands in the same line,
the line above or the line two above. --inner keeps only candidates that are not the first or last word of their line.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t768_echo as T  # noqa: E402
import t771_reuse as R  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
INNER = "--inner" in ARGS
SUF = "_inner" if INNER else ""
SEED, TRIALS, GOAL, MIN_PAIRS = 773, 20, 1.30, 100
DLO, DHI, NB = 3, 12, 5
HITS = 15 if MUTATE == "lowgate" else 16
FALSE_MAX = 4
SECTIONS, READINGS = T.SECTIONS, T.READINGS
CALLS = ("line effect", "distance", "mixed")


def dbin(d):
    return 0 if MUTATE == "nodmatch" else (d - DLO) // 2


def inner_ok(j, n):
    return not INNER or 1 <= j <= n - 2


def unit_pairs(L):
    """Units (key, lower word, pairs); key = (page, fifth, parity); a pair is (candidate word, D, class, aligned)."""
    out = []
    for i, b in enumerate(L):
        if not T.ok(b):
            continue
        a = L[i - 1] if i >= 1 and T.same_para(L, i - 1, i) and T.ok(L[i - 1]) else None
        aa = L[i - 2] if a is not None and i >= 2 and T.same_para(L, i - 2, i - 1) and T.ok(L[i - 2]) else None
        ob, nb = R.G.offs(b[2])
        oa = R.G.offs(a[2])[0] if a is not None else None
        for k in range(1, len(b[2]) - 1):
            cov = T.cover(a[2], oa, ob[k]) if a is not None else -1
            ps = []
            for d in range(DLO, DHI + 1):
                j = k - d
                if j >= 0:
                    if inner_ok(j, len(b[2])):
                        ps.append((tuple(b[2][j]), d, 0, False))
                    continue
                if a is None:
                    continue
                j2 = len(a[2]) + j - (1 if MUTATE == "linecls" else 0)
                if j2 >= 0:
                    if inner_ok(j2, len(a[2])):
                        ps.append((tuple(a[2][j2]), d, 1, j2 == cov))
                    continue
                if aa is None:
                    continue
                j3 = len(aa[2]) + j2
                if j3 >= 0 and inner_ok(j3, len(aa[2])):
                    ps.append((tuple(aa[2][j3]), d, 2, False))
            if ps:
                out.append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), tuple(b[2][k]), ps))
    return out


def encode(us, voc, split_aligned=False):
    """Pair arrays plus unit arrays. The exchange is over units within their stratum (page, fifth, parity)."""
    ust, pg = {}, {}
    uS = np.array([ust.setdefault(u[0], len(ust)) for u in us], dtype=np.int64)
    sp = {u[0]: pg.setdefault(u[0][0], len(pg)) for u in us}
    rows = [(i, p) for i, u in enumerate(us) for p in u[2] if not split_aligned or p[2] == 1]
    unit = np.array([r[0] for r in rows], dtype=np.int64)
    cl = [(1 if r[1][3] else 0) if split_aligned else r[1][2] for r in rows]
    c = dict(voc=voc, exp={}, uS=uS, nus=len(ust), n_units=len(us), n_pairs=len(rows), unit=unit,
             nU=np.bincount(uS, minlength=len(ust)).astype(float),
             P=np.array([sp[us[r[0]][0]] for r in rows], dtype=np.int64), npg=len(pg),
             cand=np.array([voc.id[r[1][0]] for r in rows], dtype=np.int64), Db=np.array([dbin(r[1][1]) for r in rows], dtype=np.int64),
             Cl=np.array(cl, dtype=np.int64), D=np.array([r[1][1] for r in rows], dtype=np.int64), ulow=np.array([voc.id[u[1]] for u in us], dtype=np.int64))
    return c


def tally(c, ulow, kind="both"):
    """Per-pair hits and exact exchange expectations of reuse of the candidate by the unit's lower word."""
    voc = c["voc"]
    low = ulow[c["unit"]]
    hit = R.hit_of(voc, c["cand"], low, kind).astype(float)
    if kind not in c["exp"]:
        c["exp"][kind] = R.expand(voc, c["cand"], kind)
    rep, nb = c["exp"][kind]
    keys, cnt = np.unique(c["uS"].astype(np.int64) * voc.V + ulow, return_counts=True)
    q = c["uS"][c["unit"][rep]].astype(np.int64) * voc.V + nb
    pos = np.clip(np.searchsorted(keys, q), 0, len(keys) - 1)
    w = np.where(keys[pos] == q, cnt[pos], 0)
    e = np.bincount(rep, weights=w, minlength=len(hit)) / c["nU"][c["uS"][c["unit"]]]
    return hit, e


def table(c, ulow, kind="both"):
    hit, e = tally(c, ulow, kind)
    shape = (NB, 3, c["npg"])
    O, E, N = np.zeros(shape), np.zeros(shape), np.zeros(shape)
    for A, v in ((O, hit), (E, e), (N, np.ones(len(hit)))):
        np.add.at(A, (c["Db"], c["Cl"], c["P"]), v)
    return O, E, N


def included(N, a, b):
    n = N.sum(-1)
    return np.flatnonzero((n[:, a] >= MIN_PAIRS) & (n[:, b] >= MIN_PAIRS))


def dmean(O, E, incl, a, b):
    """Mean over the included D bins of O/E(class a) minus O/E(class b); arrays (..., bins, classes)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        r = O[..., incl, :] / E[..., incl, :]
    d = r[..., a].mean(-1) - r[..., b].mean(-1)
    return -d if MUTATE == "d1flip" else d


def point(O, E, incl, a, b):
    return float(dmean(O.sum(-1), E.sum(-1), incl, a, b))


def interval(O, E, incl, a, b, rng):
    M = R.draw_counts(O.shape[-1], rng)
    Os, Es = np.einsum("dp,bcp->dbc", M, O), np.einsum("dp,bcp->dbc", M, E)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = dmean(Os, Es, incl, a, b)
    return float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))


def call(i1, i2):
    if i1[0] > 0 and i2[0] > 0:
        return "line effect"
    if i1[0] <= 0 <= i1[1] and i2[0] <= 0 <= i2[1]:
        return "distance"
    return "mixed"


def verdict(testable, bins1, bins2, i1, i2):
    return "untestable" if not testable or not len(bins1) or not len(bins2) else call(i1, i2)


def gate_a(h):
    return h >= HITS


def gate_b(h_line, h_dist):
    return h_line <= FALSE_MAX and (MUTATE == "gateb" or h_dist >= HITS)


def exchange(c, rng):
    ord_s = np.argsort(c["uS"], kind="stable")
    ord_r = np.argsort(c["uS"] + rng.random(len(c["uS"])), kind="stable")
    new = c["ulow"].copy()
    new[ord_s] = c["ulow"][ord_r]
    return new


def plant(c, ulow, q, rng, which):
    """Each unit draws a distance D uniformly from 3..12; with probability q it takes the word D back when that pair exists
    (line: only when the word is in the line above; all: whatever line it is in), so every distance is planted at one rate."""
    d = rng.integers(DLO, DHI + 1, c["n_units"])
    elig = (c["Cl"] == 1) if (which == "line" and MUTATE != "plantall") else np.ones(len(c["Cl"]), dtype=bool)
    pick = elig & (c["D"] == d[c["unit"]]) if MUTATE != "plantrank" else elig & (c["D"] == d[c["unit"]] + 1)
    word = np.zeros(c["n_units"], dtype=np.int64)
    has = np.zeros(c["n_units"], dtype=bool)
    word[c["unit"][pick]] = c["cand"][pick]
    has[c["unit"][pick]] = True
    return np.where(has & (rng.random(c["n_units"]) < q), word, ulow)


def reach(c, ulow):
    O, E, _ = table(c, ulow)
    return O[:, 1].sum() / E[:, 1].sum()


def calibrate(c, which):
    bases = [exchange(c, np.random.default_rng(SEED * 1000 + 900 + j)) for j in range(3)]

    def got(q):
        return sum(reach(c, plant(c, b, q, np.random.default_rng(SEED * 1000 + 950 + j), which)) for j, b in enumerate(bases)) / 3

    if got(1.0) < GOAL:
        return 1.0, got(1.0)
    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if got(mid) < GOAL:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, got((lo + hi) / 2)


def evaluate(c, ulow, incl1, incl2, seed):
    O, E, _ = table(c, ulow)
    i1 = interval(O, E, incl1, 1, 2, np.random.default_rng(seed))
    i2 = interval(O, E, incl2, 1, 0, np.random.default_rng(seed + 1))
    return dict(d1=point(O, E, incl1, 1, 2), d2=point(O, E, incl2, 1, 0), i1=i1, i2=i2, call=call(i1, i2),
                oe=[float(O[:, k].sum() / E[:, k].sum()) for k in range(3)])


def cell_units(dl, name, section):
    return unit_pairs(T.cell_rows(dl, name, section))


def make(us):
    return R.Vocab([w for u in us for w in [u[1]] + [p[0] for p in u[2]]])


def count_calls(copies):
    return {k: sum(x["call"] == k for x in copies) for k in CALLS}


def run_count(dl, out, names):
    res = {}
    for n in names:
        res[n] = {}
        for s in SECTIONS:
            us = cell_units(dl, n, s)
            c = encode(us, make(us))
            O, E, N = table(c, c["ulow"])
            row = dict(units=len(us), pairs=c["n_pairs"], pages=c["npg"], aligned=int(sum(1 for u in us for p in u[2] if p[3])),
                       n=[[int(N[b, k].sum()) for k in range(3)] for b in range(NB)], e=[[float(E[b, k].sum()) for k in range(3)] for b in range(NB)],
                       incl_d1=[int(x) for x in included(N, 1, 2)], incl_d2=[int(x) for x in included(N, 1, 0)])
            res[n][s] = row
            print(n, s, row["units"], row["pairs"], row["aligned"], row["n"], row["incl_d1"], row["incl_d2"], flush=True)
    (out / f"count{SUF}.json").write_text(json.dumps(res, indent=1))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        res = {}
        for section in SECTIONS:
            us = cell_units(dl, name, section)
            c = encode(us, make(us))
            _, _, N = table(c, c["ulow"])
            incl1, incl2 = included(N, 1, 2), included(N, 1, 0)
            row = dict(units=len(us), pairs=c["n_pairs"], pages=c["npg"], bins_d1=[int(x) for x in incl1], bins_d2=[int(x) for x in incl2])
            if not (len(incl1) and len(incl2)):
                row.update(gate_a=False, gate_b=False, testable=False)
                res[section] = row
                print(name, section, "no common bins", row, flush=True)
                continue
            for which in ("line", "all"):
                q, got = calibrate(c, which)
                copies = []
                for i in range(TRIALS):
                    ul = plant(c, exchange(c, np.random.default_rng(SEED * 1000 + i)), q, np.random.default_rng(SEED * 1000 + 100 + i), which)
                    copies.append(evaluate(c, ul, incl1, incl2, SEED * 1000 + 200 + i))
                row[which] = dict(q=q, calibrated=got, calls=count_calls(copies), mean_d1=float(np.mean([x["d1"] for x in copies])),
                                  mean_d2=float(np.mean([x["d2"] for x in copies])), mean_oe=np.mean([x["oe"] for x in copies], 0).tolist(), copies=copies)
            plain = [evaluate(c, exchange(c, np.random.default_rng(SEED * 1000 + 500 + i)), incl1, incl2, SEED * 1000 + 600 + i) for i in range(TRIALS)]
            row["plain"] = dict(calls=count_calls(plain), mean_d1=float(np.mean([x["d1"] for x in plain])), mean_d2=float(np.mean([x["d2"] for x in plain])))
            row["gate_a"] = bool(gate_a(row["line"]["calls"]["line effect"]))
            row["gate_b"] = bool(gate_b(row["all"]["calls"]["line effect"], row["all"]["calls"]["distance"]))
            row["testable"] = bool(row["gate_a"] and row["gate_b"])
            res[section] = row
            print(name, section, {k: v for k, v in row.items() if k not in ("line", "all", "plain")}, row["line"]["calls"], row["all"]["calls"],
                  row["plain"]["calls"], flush=True)
        (out / f"gate_{name}{SUF}.json").write_text(json.dumps(res, indent=1))


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}{SUF}.json").read_text())
        res = {}
        for section in SECTIONS:
            us = cell_units(dl, name, section)
            voc = make(us)
            c = encode(us, voc)
            O, E, N = table(c, c["ulow"])
            incl1, incl2 = included(N, 1, 2), included(N, 1, 0)
            row = dict(units=len(us), pairs=c["n_pairs"], testable=gate[section]["testable"], bins_d1=[int(x) for x in incl1], bins_d2=[int(x) for x in incl2])
            i1 = i2 = None
            if len(incl1):
                i1 = interval(O, E, incl1, 1, 2, np.random.default_rng(SEED))
                row.update(d1=point(O, E, incl1, 1, 2), d1_ci=i1)
            if len(incl2):
                i2 = interval(O, E, incl2, 1, 0, np.random.default_rng(SEED + 1))
                row.update(d2=point(O, E, incl2, 1, 0), d2_ci=i2)
            row["call"] = verdict(row["testable"], incl1, incl2, i1, i2)
            row["cells"] = [[dict(n=int(N[b, k].sum()), o=float(O[b, k].sum()), e=float(E[b, k].sum()),
                                  oe=float(O[b, k].sum() / E[b, k].sum()) if E[b, k].sum() else None) for k in range(3)] for b in range(NB)]
            row["pooled"] = [dict(n=int(N[:, k].sum()), o=float(O[:, k].sum()), e=float(E[:, k].sum()),
                                  oe=float(O[:, k].sum() / E[:, k].sum()) if E[:, k].sum() else None) for k in range(3)]
            ca = encode(us, voc, split_aligned=True)
            Oa, Ea, Na = table(ca, ca["ulow"])
            inc3 = included(Na, 1, 0)
            row["aligned"] = dict(bins=[int(x) for x in inc3], n=[int(Na[:, 0].sum()), int(Na[:, 1].sum())],
                                  oe=[float(Oa[:, k].sum() / Ea[:, k].sum()) if Ea[:, k].sum() else None for k in (0, 1)],
                                  by_bin=[[dict(n=int(Na[b, k].sum()), oe=float(Oa[b, k].sum() / Ea[b, k].sum()) if Ea[b, k].sum() else None)
                                           for k in (0, 1)] for b in range(NB)])
            if len(inc3):
                row["aligned"].update(d3=point(Oa, Ea, inc3, 1, 0), d3_ci=interval(Oa, Ea, inc3, 1, 0, np.random.default_rng(SEED + 2)))
            res[section] = row
            print(name, section, row["call"], flush=True)
        (out / f"score_{name}{SUF}.json").write_text(json.dumps(res, indent=1))


def fmt(x, n=3):
    return "-" if x is None else f"{x:.{n}f}"


def ci(r, k):
    return f"[{r[k + '_ci'][0]:+.3f}, {r[k + '_ci'][1]:+.3f}]" if k + "_ci" in r else "-"


def run_report(out):
    bins = [f"{DLO + 2 * b}-{DLO + 2 * b + 1}" for b in range(NB)]
    md = []
    for suf, title in (("", "All candidates"), ("_inner", "Inner candidates only (not the first or last word of their line)")):
        if not (out / f"count{suf}.json").exists():
            continue
        cnt = json.loads((out / f"count{suf}.json").read_text())
        gates = {n: json.loads((out / f"gate_{n}{suf}.json").read_text()) for n in READINGS if (out / f"gate_{n}{suf}.json").exists()}
        scores = {n: json.loads((out / f"score_{n}{suf}.json").read_text()) for n in READINGS if (out / f"score_{n}{suf}.json").exists()}
        md += [f"# {title}", "", "## Pairs by D bin and class, with expected reuse hits under exchange (before any observed reuse)", ""]
        for n, v in cnt.items():
            for s, r in v.items():
                md += [f"**{n} {s}**: {r['units']} units, {r['pairs']} pairs, {r['pages']} pages, {r['aligned']} aligned pairs; "
                       f"bins in d1 {r['incl_d1']}, in d2 {r['incl_d2']}", "",
                       "| D | Same line pairs (E) | Line above pairs (E) | Two above pairs (E) |", "|---|---:|---:|---:|"]
                for b in range(NB):
                    md.append(f"| {bins[b]} | " + " | ".join(f"{r['n'][b][k]} ({r['e'][b][k]:.0f})" for k in range(3)) + " |")
                md.append("")
        if gates:
            md += ["## Gates: reuse O/E 1.30 planted, 20 copies each", "",
                   "| Cell | Line plant: line effect (need 16) | distance | mixed | All-class plant: line effect (limit 4) | distance (need 16) | mixed | Testable "
                   "| Unplanted line effect / distance / mixed | q line | q all |",
                   "|---|---:|---:|---:|---:|---:|---:|:---:|---|---:|---:|"]
            for n, g in gates.items():
                for s, r in g.items():
                    if "line" not in r:
                        md.append(f"| {n} {s} | - | - | - | - | - | - | no | - | - | - |")
                        continue
                    a, b, p = r["line"]["calls"], r["all"]["calls"], r["plain"]["calls"]
                    md.append(f"| {n} {s} | {a['line effect']} | {a['distance']} | {a['mixed']} | {b['line effect']} | {b['distance']} | {b['mixed']} | "
                              f"{'yes' if r['testable'] else 'no'} | {p['line effect']} / {p['distance']} / {p['mixed']} | {r['line']['q']:.3f} | {r['all']['q']:.3f} |")
            md += ["", "| Cell | Mean d1, line plant | Mean d2, line plant | Mean d1, all-class plant | Mean d2, all-class plant | Mean d1, unplanted | Mean d2, unplanted |",
                   "|---|---:|---:|---:|---:|---:|---:|"]
            for n, g in gates.items():
                for s, r in g.items():
                    if "line" in r:
                        md.append(f"| {n} {s} | {r['line']['mean_d1']:+.3f} | {r['line']['mean_d2']:+.3f} | {r['all']['mean_d1']:+.3f} | {r['all']['mean_d2']:+.3f} | "
                                  f"{r['plain']['mean_d1']:+.3f} | {r['plain']['mean_d2']:+.3f} |")
            md.append("")
        if scores:
            md += ["## Reuse by class: line above against line two above (d1) and against the same line (d2)", "",
                   "| Cell | O/E same line | O/E line above | O/E two above | d1 above - two | 95% interval | d2 above - same | 95% interval | Call |",
                   "|---|---:|---:|---:|---:|---|---:|---|---|"]
            for n, sc in scores.items():
                for s, r in sc.items():
                    p = r["pooled"]
                    md.append(f"| {n} {s} | {fmt(p[0]['oe'])} | {fmt(p[1]['oe'])} | {fmt(p[2]['oe'])} | {fmt(r.get('d1'))} | {ci(r, 'd1')} | "
                              f"{fmt(r.get('d2'))} | {ci(r, 'd2')} | {r['call']} |")
            md += ["", "## Reuse O/E by D bin and class (pairs in parentheses)", "", "| Cell | D | Same line | Line above | Two above |", "|---|---|---:|---:|---:|"]
            for n, sc in scores.items():
                for s, r in sc.items():
                    for b in range(NB):
                        md.append(f"| {n} {s} | {bins[b]} | " + " | ".join(f"{fmt(x['oe'])} ({x['n']})" for x in r["cells"][b]) + " |")
            md += ["", "## Beside: aligned (offset partner) against unaligned line-above pairs at matched D", "",
                   "| Cell | Pairs unaligned / aligned | O/E unaligned | O/E aligned | d3 aligned - unaligned | 95% interval |", "|---|---|---:|---:|---:|---|"]
            for n, sc in scores.items():
                for s, r in sc.items():
                    a = r["aligned"]
                    md.append(f"| {n} {s} | {a['n'][0]} / {a['n'][1]} | {fmt(a['oe'][0])} | {fmt(a['oe'][1])} | {fmt(a.get('d3'))} | {ci(a, 'd3')} |")
            md.append("")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def brute(L):
    """Independent pairing: lay the paragraph's words so far in reading order and look D words back."""
    out = []
    for i, b in enumerate(L):
        if not T.ok(b):
            continue
        first = i
        while first > 0 and T.same_para(L, first - 1, first) and T.ok(L[first - 1]):
            first -= 1
        flat = [(m, p) for m in range(first, i + 1) for p in range(len(L[m][2]))]
        ob, nb = R.G.offs(b[2])
        for k in range(1, len(b[2]) - 1):
            r = flat.index((i, k))
            ps = []
            for d in range(DLO, DHI + 1):
                if r - d < 0:
                    continue
                m, p = flat[r - d]
                if i - m > 2 or (INNER and not 1 <= p <= len(L[m][2]) - 2):
                    continue
                al = i - m == 1 and p == T.cover(L[m][2], R.G.offs(L[m][2])[0], ob[k])
                ps.append((tuple(L[m][2][p]), d, i - m, al))
            if ps:
                out.append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), tuple(b[2][k]), ps))
    return out


def fixture():
    L = [T.line("p1", ["qo", "k", "tol", "da", "s", "ko"], True), T.line("p1", ["o", "tol", "ka", "dal", "so", "y", "ch"]),
         T.line("p1", ["da", "ka", "qo", "tol", "o", "ko", "s", "t"]), T.line("p1", ["k", "o", "l", "dal", "ee", "q", "ol", "ok"]),
         T.line("p1", ["ar", "or", "al", "ol", "y", "dy"], False, True),
         T.line("p2", ["qo", "ka", "tol", "da", "ko", "s", "o"], True), T.line("p2", ["o", "tol", "ka", "dal", "so", "y", "ch", "k", "t"], False, True)]
    us = unit_pairs(L)
    want = brute(L)
    if us != want:
        raise ValueError(f"pairs differ from the brute-force walk: {len(us)} {len(want)}")
    if sorted({p[2] for u in us for p in u[2]}) != [0, 1, 2] or not any(p[3] for u in us for p in u[2]):
        raise ValueError("fixture lacks a class or an aligned pair")
    first = [u for u in us if u[0][0] == "p1" and u[0][2] == 0]
    if not first or any(p[2] != 0 for p in first[0][2]):
        raise ValueError("a paragraph's first line has only same-line pairs")
    p2b = [u for u in us if u[0][0] == "p2" and u[0][2] == 0]
    if any(p[2] == 2 for u in p2b for p in u[2]):
        raise ValueError("pairs crossed a paragraph break")
    if [dbin(d) for d in range(3, 13)] != [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]:
        raise ValueError("D bins differ")
    O = np.zeros((NB, 3, 2))
    E = np.ones((NB, 3, 2))
    N = np.full((NB, 3, 2), 60.0)
    N[0, 2], N[2, 0] = 1, 1
    O[:, 0], O[:, 1], O[:, 2] = 2.0, 6.0, 4.0
    O[1, 1], O[3, 1] = 8.0, 4.0
    i1, i2 = included(N, 1, 2), included(N, 1, 0)
    if i1.tolist() != [1, 2, 3, 4] or i2.tolist() != [0, 1, 3, 4]:
        raise ValueError(f"included bins differ: {i1} {i2}")
    d1, d2 = point(O, E, i1, 1, 2), point(O, E, i2, 1, 0)
    want1 = np.mean([8 - 4, 6 - 4, 4 - 4, 6 - 4])
    want2 = np.mean([6 - 2, 8 - 2, 4 - 2, 6 - 2])
    if abs(d1 - want1) > 1e-12 or abs(d2 - want2) > 1e-12:
        raise ValueError(f"d differs: {d1} {want1} {d2} {want2}")
    lo, hi = interval(O, E, i1, 1, 2, np.random.default_rng(1))
    if abs(lo - want1) > 1e-12 or abs(hi - want1) > 1e-12:
        raise ValueError("equal pages should give a point interval")
    if call((.1, .3), (.05, .2)) != "line effect" or call((-.1, .3), (-.2, .2)) != "distance" or call((.1, .3), (-.1, .2)) != "mixed" \
            or call((-.3, -.1), (-.3, -.1)) != "mixed":
        raise ValueError("call differs")
    if verdict(False, [1], [1], (.1, .3), (.1, .3)) != "untestable" or verdict(True, [], [1], None, None) != "untestable" \
            or verdict(True, [1], [1], (.1, .3), (.1, .3)) != "line effect":
        raise ValueError("verdict differs")
    if gate_a(15) or not gate_a(16) or not gate_b(4, 16) or gate_b(5, 20) or gate_b(4, 15):
        raise ValueError("gate thresholds differ")
    rng = np.random.default_rng(3)
    zipf = [tuple(w) for n in (3, 4) for w in itertools.product("abcd", repeat=n)]
    pr = 1 / np.arange(1, len(zipf) + 1) ** 0.8
    pr /= pr.sum()
    syn = []
    for i in range(3000):
        w = lambda: zipf[rng.choice(len(zipf), p=pr)]
        syn.append(((f"p{i % 20}", i % 5, i % 2), w(), [(w(), d, 0 if d < 6 else (1 if d < 10 else 2), False) for d in range(3, 13)]))
    c = encode(syn, R.Vocab(zipf))
    ex = exchange(c, np.random.default_rng(1))
    for s in range(c["nus"]):
        m = c["uS"] == s
        if sorted(ex[m]) != sorted(c["ulow"][m]):
            raise ValueError("exchange left its stratum")
    ok = {u: set(c["cand"][(c["unit"] == u) & (c["Cl"] == 1)]) for u in range(300)}
    full = plant(c, c["ulow"], 1.0, np.random.default_rng(1), "line")
    ch = [u for u in range(300) if full[u] != c["ulow"][u]]
    if len(ch) < 60 or any(full[u] not in ok[u] for u in ch):
        raise ValueError("line plant took a word outside the line above")
    allp = plant(c, c["ulow"], 1.0, np.random.default_rng(1), "all")
    if sum(allp[u] != c["ulow"][u] and allp[u] not in ok[u] for u in range(300)) < 60:
        raise ValueError("all-class plant skipped the other classes")
    vz = R.Vocab([("z",)] + zipf)
    dist = [(tuple(zipf[j]), d, 1, False) for u in range(2000) for d, j in zip(range(3, 13), np.random.default_rng(u).choice(len(zipf), 10, replace=False))]
    dc = encode([(("p", 0, 0), ("z",), dist[10 * u:10 * u + 10]) for u in range(2000)], vz)
    pw = plant(dc, dc["ulow"], 1.0, np.random.default_rng(2), "all")
    got_d = [3 + [p[0] for p in dist[10 * u:10 * u + 10]].index(vz.words[pw[u]]) for u in range(2000) if pw[u] != dc["ulow"][u]]
    if len(got_d) < 1950 or abs(np.mean(got_d) - 7.5) > .15 or sorted(set(got_d)) != list(range(3, 13)):
        raise ValueError(f"plant distances differ: {len(got_d)} {np.mean(got_d)}")
    for which in ("line", "all"):
        q, got = calibrate(c, which)
        if abs(got - GOAL) > .03 or not 0 < q < 1:
            raise ValueError(f"calibration differs ({which}): {q} {got}")
        ul = plant(c, exchange(c, np.random.default_rng(7)), q, np.random.default_rng(8), which)
        O, E, _ = table(c, ul)
        oe = [O[:, k].sum() / E[:, k].sum() for k in range(3)]
        if which == "line" and not (oe[1] > 1.2 and oe[0] < 1.1 and oe[2] < 1.1):
            raise ValueError(f"line plant shape differs: {oe}")
        if which == "all" and not (oe[0] > 1.1 and oe[2] > 1.1 and max(oe) - min(oe) < .12):
            raise ValueError(f"all-class plant shape differs: {oe}")
    v = R.Vocab([("a",), ("b",), ("c",)])
    h = encode([(("p", 0, 0), ("a",), [(("a",), 3, 0, False)]), (("p", 0, 0), ("b",), [(("c",), 3, 0, False)])], v)
    hit, e = tally(h, h["ulow"], "exact")
    if hit.tolist() != [1.0, 0.0] or e.tolist() != [0.5, 0.0]:
        raise ValueError(f"tally differs: {hit} {e}")


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "count":
        run_count(dl, out, names)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
