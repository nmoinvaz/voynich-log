"""T300: T299 with a size-free page distance d2 = (D - 1)(1/n1 + 1/n2) and five scribe seeds.
Usage: t300_nest2.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import defaultdict
from itertools import permutations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t282_sheets import load, Dist, fill, MINW, FIRST, SECOND  # noqa: E402
from t295_common import Scribe  # noqa: E402

SEEDS, PERMS = (21, 22, 23, 24, 25), 10000
LD = {"Table 14": (77, 78, 75, 76, 79), "Table 15": (76, 77, 79, 75, 78)}

def layout(words, info, order):
    lay = {}
    for k in order:
        h = info[k]; L = h.get("L", "?")
        if L not in ("A", "B") or len(words[k]) < MINW or "B" not in h: continue
        half = 0 if h["F"] in FIRST else 1 if h["F"] in SECOND else None
        if half is not None: lay[k] = (h["Q"], L, int(h["B"]), half)
    return lay

def strata(lay):
    leaves = defaultdict(list)
    for k, (q, L, s, h) in lay.items(): leaves[(q, L, s, h)].append(k)
    st = defaultdict(list)
    for (q, L, s, h), A in leaves.items():
        if h: continue
        for (q2, L2, t, h2), B in leaves.items():
            if (q2, L2, h2) == (q, L, 1) and s != t: st[(q, L, s + t)].append((abs(s - t), [(a, b) for a in A for b in B]))
    return {k: v for k, v in st.items() if len({n for n, _ in v}) > 1}

def slope(groups):
    num = den = 0.0
    for g in groups:
        mn = statistics.mean(n for n, _ in g); md = statistics.mean(d for _, d in g)
        num += sum((n - mn) * (d - md) for n, d in g); den += sum((n - mn) ** 2 for n, _ in g)
    return num / den

def perm_p(groups, seed=5):
    obs = slope(groups); rnd = random.Random(seed); ge = le = 0
    for _ in range(PERMS):
        gs = []
        for g in groups:
            ds = [d for _, d in g]; rnd.shuffle(ds); gs.append([(n, d) for (n, _), d in zip(g, ds)])
        s = slope(gs); ge += s >= obs - 1e-12; le += s <= obs + 1e-12
    return obs, (ge + 1) / (PERMS + 1), (le + 1) / (PERMS + 1)

def groups_for(W, lay, st):
    dist = Dist({L: [W[k] for k in lay if lay[k][1] == L] for L in "AB"}); cache = {}
    def D(a, b):
        if (a, b) not in cache: cache[(a, b)] = 1000 * (dist(lay[a][1], W[a], W[b]) - 1) * (1 / len(W[a]) + 1 / len(W[b]))
        return cache[(a, b)]
    return {key: [(n, statistics.mean(D(a, b) for a, b in prs)) for n, prs in v] for key, v in st.items()}, D

def seriation(D, lay, q="M"):
    sh = defaultdict(list)
    for k, (qq, L, s, h) in lay.items():
        if qq == q: sh[s].append(k)
    S = sorted(sh); sd = {(i, j): statistics.mean(D(*sorted((a, b), key=lambda k: (lay[k][3], k))) for a in sh[i] for b in sh[j]) for i in S for j in S if i != j}
    paths = {}
    for p in permutations(S):
        if p[0] < p[-1]: paths[p] = sum(sd[(p[i], p[i + 1])] for i in range(len(p) - 1))
    ranked = sorted(paths, key=paths.get)
    def rank(p): p = tuple(p); p = p if p[0] < p[-1] else p[::-1]; return ranked.index(p) + 1
    first = {k[0]: s for k, (qq, L, s, h) in lay.items() if qq == q and h == 0}
    out = {"nesting order": rank(S)}
    for name, leaves in LD.items(): out[name] = rank([first[x] for x in leaves])
    return out, len(paths), ranked[0]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); lay = layout(words, info, order); st = strata(lay)
    keep = [k for k in order if len(words[k]) >= MINW and info[k].get("L") in ("A", "B")]; sizes = {k: len(words[k]) for k in keep}
    lang = {k: info[k]["L"] for k in keep}; need = {L: sum(sizes[k] for k in keep if lang[k] == L) for L in "AB"}
    def j_of(k):
        q, L, s, h = lay[k]; return 2 * h + (k[1] == "v")
    def writing(kind, seed):
        if kind == "binding order": key = lambda k: (pos[k][0], pos[k][1])
        elif kind == "nesting order": key = lambda k: (pos[k][0], 0, pos[k][1]) if k not in lay else (pos[k][0], lay[k][2], j_of(k))
        else:
            rnd = random.Random(seed); rk = {}
            for q in sorted({v[0] for v in lay.values()}):
                ss = sorted({v[2] for v in lay.values() if v[0] == q}); rnd.shuffle(ss); rk.update({(q, s): i + 1 for i, s in enumerate(ss)})
            key = lambda k: (pos[k][0], 0, pos[k][1]) if k not in lay else (pos[k][0], rk[(lay[k][0], lay[k][2])], j_of(k))
        return sorted(keep, key=key)
    sc = Scribe(repo); streams = {}
    for seed in SEEDS:
        for L, off in (("A", 0), ("B", 100)):
            s, x = [], seed + off
            while len(s) < need[L]:
                s += [tuple(vx.glyphs(w)) for pg in sc.eva(x) for ln in pg for w in ln if w]; x += 1000
            streams[(seed, L)] = s[:need[L]]
        print(f"scribe seed {seed} ready", file=sys.stderr, flush=True)
    npairs = sum(len(prs) for v in st.values() for _, prs in v)
    print(f"## T300: nesting order with a size-free distance (d2 x 1000) ({len(st)} strata, {sum(len(v) for v in st.values())} leaf pairs, {npairs} page pairs across the center fold)\n")
    print("Strata (quire, language, s+t: nesting distances present):", "; ".join(f"{q}{L}{c}: {sorted(n for n, _ in v)}" for (q, L, c), v in sorted(st.items())), "\n")
    print("| Text | Writing order | Slope of d2 x 1000 per sheet of nesting distance | p (nest effect) | p (reverse) |\n|---|---|---:|---:|---:|")
    res, pooled = {}, defaultdict(list)
    gv, Dv = groups_for(words, lay, st); v = perm_p(list(gv.values())); res["Voynich"] = v
    print(f"| Voynich | unknown | {v[0]:+.3f} | {v[1]:.4f} | {v[2]:.4f} |", flush=True)
    for L in "AB":
        sub = [g for (q, LL, c), g in gv.items() if LL == L]
        if sub: x = perm_p(sub); print(f"| Voynich {L} only | unknown | {x[0]:+.3f} | {x[1]:.4f} | {x[2]:.4f} |", flush=True)
    for q in sorted({k[0] for k in gv}):
        sub = [g for k, g in gv.items() if k[0] == q]; x = perm_p(sub); print(f"| Voynich quire {q} | unknown | {x[0]:+.3f} | {x[1]:.4f} | {x[2]:.4f} |", flush=True)
    ser = {}
    for seed in SEEDS:
        for kind in ("nesting order", "binding order", "sheets as units, shuffled"):
            Wo = writing(kind, seed); W = {}
            for L in "AB": W.update(fill([k for k in Wo if lang[k] == L], sizes, streams[(seed, L)]))
            g, Dc = groups_for(W, lay, st); x = perm_p(list(g.values())); res[(kind, seed)] = x; pooled[kind] += list(g.values())
            if kind == "nesting order": ser[seed] = seriation(Dc, lay)
            print(f"| Scribe seed {seed} | {kind} | {x[0]:+.3f} | {x[1]:.4f} | {x[2]:.4f} |", flush=True)
    pp = {kind: perm_p(gs) for kind, gs in pooled.items()}
    for kind, x in pp.items(): print(f"| Scribe, 3 seeds pooled | {kind} | {x[0]:+.3f} | {x[1]:.4f} | {x[2]:.4f} |")
    pc = sum(res[("nesting order", s)][1] < .05 for s in SEEDS) >= 4; nc = all(2 * min(pp[k][1], pp[k][2]) >= .05 for k in ("binding order", "sheets as units, shuffled"))
    ok = pc and nc
    print(f"\n- Controls (nest-order writing p < .05 in >= 4 of 5 seeds: {pc}; binding-order and shuffled-sheet writing two-sided pooled p >= .05: {nc}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich slope {v[0]:+.3f}, p {v[1]:.4f} -> " + (("supported" if v[1] < .05 else "reversed" if v[2] < .05 else "not supported") if ok else "no verdict") + " (exploratory: measure chosen after the T299 Voynich slope was seen)")
    print("\n### Exploratory: quire M (5 sheets) seriation by sheet style distance, rank among 60 paths (1 = smoothest)\n")
    print("| Text | Nesting order 1-2-3-4-5 | Layfield-Davis table 14 | Layfield-Davis table 15 | Smoothest path (sheets) |\n|---|---:|---:|---:|---|")
    r, n, best = seriation(Dv, lay); print(f"| Voynich | {r['nesting order']} | {r['Table 14']} | {r['Table 15']} | {'-'.join(map(str, best))} |")
    for seed, (r, n, best) in ser.items(): print(f"| Scribe seed {seed}, nesting order written | {r['nesting order']} | {r['Table 14']} | {r['Table 15']} | {'-'.join(map(str, best))} |")
