"""T1330 draws: raw p of the seven horizontal pairs (shuffles) and page-bootstrap intervals.
usage: t1330_draws.py DATA_DIR OUT_DIR   (pass-2 reading; 4 workers, fixed seeds)"""
import json
import os
import sys
from multiprocessing import Pool
from random import Random

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1330_lib as L
import t1330_conv2

CONV = dict(L.PASS1)
CONV.update(t1330_conv2.CONV2)
PAIRS = [(a, b) for a in L.CLASSES for b in L.CLASSES if a != b]
P_SHARDS, P_PER = 4, 5000
B_REPS, B_DRAWS = 10, 2000
DATA = sys.argv[1]
G = {}


def prep(name):
    if name in G:
        return G[name]
    pages, order = L.load(os.path.join(DATA, name + ".txt"), CONV)
    pt = L.page_tables(pages, order, CONV)
    pgs = [p for p in order if pages[p]["lines"]]
    tot = {k: L.total(pt, k) for k in ("ve", "he", "je")}
    ev = [p for p in PAIRS if tot["ve"].get(p, 0) >= 5]
    eh = [p for p in PAIRS if tot["he"].get(p, 0) >= 5]
    ej = [p for p in PAIRS if tot["je"].get(p, 0) >= 5]
    vh = [p for p in ev if p in eh]
    vj = [p for p in ev if p in ej]
    # fixed pair sets come from ZL3b, as in the report
    G[name] = (pages, pgs, pt, vh, vj)
    return G[name]


def eligible_from_zl():
    pages, order = L.load(os.path.join(DATA, "ZL3b-n.txt"), CONV)
    pt = L.page_tables(pages, order, CONV)
    tot = {k: L.total(pt, k) for k in ("ve", "he", "je")}
    ev = [p for p in PAIRS if tot["ve"].get(p, 0) >= 5]
    eh = [p for p in PAIRS if tot["he"].get(p, 0) >= 5]
    ej = [p for p in PAIRS if tot["je"].get(p, 0) >= 5]
    return [p for p in ev if p in eh], [p for p in ev if p in ej]


def p_task(arg):
    name, shard = arg
    pages, pgs, pt, _, _ = prep(name)
    lines = [[L.first_class(w) for w in ln[1:]] for pg in pgs for ln in pages[pg]["lines"] if len(ln) >= 3]
    obs = L.total(pt, "ho")
    seven = L.SEVEN
    want = {p: i for i, p in enumerate(seven)}
    rnd = Random(133000 + shard + (0 if name.startswith("ZL") else 100))
    ge = [0] * 7
    o = [obs.get(p, 0) for p in seven]
    shuf = rnd.shuffle
    for _ in range(P_PER):
        c = [0] * 7
        for ws in lines:
            shuf(ws)
            prev = ws[0]
            for x in ws[1:]:
                i = want.get((prev, x))
                if i is not None:
                    c[i] += 1
                prev = x
        for i in range(7):
            if c[i] >= o[i]:
                ge[i] += 1
    return ge


def pct(xs, q):
    xs = sorted(xs)
    pos = (len(xs) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def b_task(arg):
    name, rep = arg
    pages, pgs, pt, _, _ = prep(name)
    vh, vj = eligible_from_zl()
    n = len(pgs)

    def rows(po, pe, pairs):
        return [[pt[pg][po].get(p, 0.0) for p in pairs] + [pt[pg][pe].get(p, 0.0) for p in pairs] for pg in pgs]

    vr_h, vr_j = rows("vo", "ve", vh), rows("vo", "ve", vj)
    hr, jr = rows("ho", "he", vh), rows("jo", "je", vj)
    rnd = Random(133500 + rep + (0 if name.startswith("ZL") else 100))
    out = {"h": [], "j": []}
    for _ in range(B_DRAWS):
        w = [0] * n
        for _ in range(n):
            w[int(rnd.random() * n)] += 1
        for key, v, h, pairs in (("h", vr_h, hr, vh), ("j", vr_j, jr, vj)):
            k = len(pairs)
            av = [0.0] * (2 * k)
            ah = [0.0] * (2 * k)
            for i, wi in enumerate(w):
                if wi:
                    av = [a + wi * x for a, x in zip(av, v[i])]
                    ah = [a + wi * x for a, x in zip(ah, h[i])]
            if min(av[k:]) > 0 and min(ah[k:]) > 0:
                out[key].append(L.spearman([av[i] / av[k + i] for i in range(k)], [ah[i] / ah[k + i] for i in range(k)]))
    return out


def run_task(t):
    return p_task((t[1], t[2])) if t[0] == "p" else b_task((t[1], t[2]))


if __name__ == "__main__":
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    names = ["ZL3b-n", "IT2a-n"]
    tasks = [("p", n, s) for n in names for s in range(P_SHARDS)] + [("b", n, r) for n in names for r in range(B_REPS)]

    with Pool(4) as pool:
        res = pool.map(run_task, tasks, chunksize=1)
    out = {}
    for t, r in zip(tasks, res):
        out.setdefault(t[1], {}).setdefault(t[0], []).append(r)
    final = {}
    for name in names:
        ge = [sum(s[i] for s in out[name]["p"]) for i in range(7)]
        N = P_SHARDS * P_PER
        entry = {"p_draws": N, "seven": {}, "boot": {}}
        for i, p in enumerate(L.SEVEN):
            pv = (1 + ge[i]) / (N + 1)
            entry["seven"]["%s>%s" % p] = dict(ge=ge[i], p=pv, se=(pv * (1 - pv) / N) ** .5)
        for key in ("h", "j"):
            reps = [r[key] for r in out[name]["b"]]
            los = [pct(r, .025) for r in reps]
            his = [pct(r, .975) for r in reps]
            allr = [x for r in reps for x in r]
            m = lambda xs: sum(xs) / len(xs)
            sd = lambda xs: (sum((x - m(xs)) ** 2 for x in xs) / (len(xs) - 1)) ** .5
            entry["boot"][key] = dict(lo=pct(allr, .025), hi=pct(allr, .975), draws=len(allr),
                                      lo_se=sd(los) / len(los) ** .5, hi_se=sd(his) / len(his) ** .5,
                                      lo_single_sd=sd(los), hi_single_sd=sd(his), above3=sum(x > .3 for x in allr) / len(allr),
                                      rep_los=los, rep_his=his)
        final[name] = entry
    json.dump(final, open(os.path.join(outdir, "draws.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps({n: {k: v for k, v in final[n].items()} for n in final}, indent=1, sort_keys=True)[:3000])
