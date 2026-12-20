"""T306: T305 with a scribe who writes the exact herbal A pages: continuous across sheets vs one session per sheet, and a sweep of the previous-page share.
Usage: t306_aligned.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t282_sheets import load, MINW  # noqa: E402
from t295_common import Scribe  # noqa: E402
from t300_nest2 import layout  # noqa: E402
from t305_seriate import line_lengths, cos_matrix, best_path, spectral, rho, adjacency, chance  # noqa: E402

SEEDS, NEG_RUNS, VS = (21, 22, 23, 24, 25), 20, (0.8, 0.6, 0.4, 0.2)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); lay = layout(words, info, order); LL = line_lengths(repo)
    keep = [k for k in order if len(words[k]) >= MINW and info[k].get("L") in ("A", "B") and k in lay]
    units = defaultdict(list)
    for k in keep: units[(info[k]["Q"], lay[k][2])].append(k)
    for u in units: units[u].sort(key=lambda k: (lay[k][3], k[1] == "v"))
    bind = sorted(units, key=lambda u: order.index(units[u][0]))
    herbal = [u for u in bind if all(info[k]["L"] == "A" and info[k].get("H") == "1" and info[k].get("I") == "H" for k in units[u])]
    n = len(herbal); ch = chance(n); sc = Scribe(repo)

    def write(pages, seed, v):
        out = sc.fab(sc.F1, [LL[k] for k in pages], sc.res, sc.best, seed, v, 60); W, G = {}, {}
        for k, pg in zip(pages, out):
            lines = [[tuple(vx.glyphs(w)) for w in ln if w] for ln in pg]; W[k] = [w for ln in lines for w in ln]; G[k] = [len(ln) for ln in lines]
        return W, G

    def text(W, G, u, half):
        out = []
        for k in units[u]:
            i = 0
            for li, m in enumerate(G[k]):
                if half is None or li % 2 == half: out += W[k][i:i + m]
                i += m
        return out

    def measure(W, G, truth=None):
        r = {}
        for h in (None, 0, 1):
            M = cos_matrix([text(W, G, u, h) for u in herbal]); r[("path", h)] = [herbal[i] for i in best_path(M)]; r[("spectral", h)] = [herbal[i] for i in spectral(M)]
            if h is None: S = [[1 - x for x in row] for row in M]
        pages = [k for u in herbal for k in units[u]]; owner = {k: u for u in herbal for k in units[u]}
        P = cos_matrix([W[k] for k in pages]); same, other = [], []
        for i in range(len(pages)):
            for j in range(i + 1, len(pages)): (same if owner[pages[i]] == owner[pages[j]] else other).append(1 - P[i][j])
        near = statistics.mean(max(S[i][j] for j in range(n) if j != i) - statistics.median(S[i][j] for j in range(n) if j != i) for i in range(n))
        out = dict(Rp=abs(rho(r[("path", 0)], r[("path", 1)])), Rs=abs(rho(r[("spectral", 0)], r[("spectral", 1)])), same=statistics.mean(same), other=statistics.mean(other), near=near)
        if truth: out.update(rec=abs(rho(r[("path", None)], truth)), nb=adjacency(r[("path", None)], truth))
        return out

    res = defaultdict(list)
    for v in VS:
        for seed in SEEDS:
            rnd = random.Random(seed); truth = herbal[:]; rnd.shuffle(truth)
            W, G = write([k for u in truth for k in units[u]], seed, v); res[("continuous", v)].append(measure(W, G, truth))
        print(f"continuous v {v} done", file=sys.stderr, flush=True)
    for r in range(NEG_RUNS):
        W, G = {}, {}
        for i, u in enumerate(herbal):
            w, g = write(units[u], 5000 + 100 * r + i, 0.8); W.update(w); G.update(g)
        res[("one session per sheet", 0.8)].append(measure(W, G))
    print("sessions done", file=sys.stderr, flush=True)
    vo = measure(words, LL)

    f = lambda xs, key: f"{statistics.mean(x[key] for x in xs):.3f}" if key in xs[0] else "-"
    print(f"## T306: page-aligned scribe on the {n} herbal Currier A sheets (cos distance; chance |rho| {ch:.3f})\n")
    print("Recovery and neighbors use the full text and the true writing order; R = |rho| between orders rebuilt from odd and from even lines. "
          "Page similarity = cosine over word counts without the 30 commonest words. Nearest-sheet excess = each sheet's highest similarity to another sheet minus its median, averaged.\n")
    print("| Text | Previous-page share v | Runs | Recovery | Neighbors | R path | R spectral | Same-sheet page similarity | Other-sheet page similarity | Nearest-sheet excess |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    print(f"| Voynich | - | 1 | - | - | {vo['Rp']:.3f} | {vo['Rs']:.3f} | {vo['same']:.3f} | {vo['other']:.3f} | {vo['near']:.3f} |")
    for (kind, v), xs in res.items():
        print(f"| Scribe, {kind} | {v} | {len(xs)} | {f(xs, 'rec')} | {f(xs, 'nb')} | {f(xs, 'Rp')} | {f(xs, 'Rs')} | {f(xs, 'same')} | {f(xs, 'other')} | {f(xs, 'near')} |")
    c8 = res[("continuous", 0.8)]; neg = res[("one session per sheet", 0.8)]
    above = sum(x["Rp"] > vo["Rp"] for x in c8); cm = statistics.mean(x["Rp"] for x in c8); nm = statistics.mean(x["Rp"] for x in neg)
    stands = above >= 4 and cm >= .5 and nm <= ch + .1
    print(f"\n- Continuous v .8: R above the Voynich's {vo['Rp']:.3f} in {above}/5 seeds, mean {cm:.3f}; sessions mean R {nm:.3f} (chance + .1 = {ch + .1:.3f})")
    print(f"- T305 refutation {'stands' if stands else 'becomes undecided'}")
    print(f"- Sessions at or above the Voynich R (path): {sum(x['Rp'] >= vo['Rp'] - 1e-12 for x in neg)}/{NEG_RUNS}; (spectral): {sum(x['Rs'] >= vo['Rs'] - 1e-12 for x in neg)}/{NEG_RUNS}")
    for v in VS:
        xs = res[("continuous", v)]; print(f"- Continuous v {v}: seeds with R path at or below the Voynich {sum(x['Rp'] <= vo['Rp'] + 1e-12 for x in xs)}/5, R spectral at or below {sum(x['Rs'] <= vo['Rs'] + 1e-12 for x in xs)}/5")
