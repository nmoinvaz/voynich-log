"""Power forecast for a within-page order test of the recipe paragraph heads (exploratory).
Only the layout (paragraphs per page, line counts) of T889's ZL3b recipe paragraphs is read; every key
comes from generated text. Usage: uv run --no-project --with numpy --with pandas --python 3.14 python -B scripts/alpha_page_forecast.py REPO [ARM...]"""
import gzip, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t889_order as T  # noqa: E402

DRAWS, SEEDS = 5000, range(20)


def blocks(pages):
    out, i = [], 0
    for k in pages:
        out.append((i, i + k)); i += k
    return out


def within(c, bl):
    return sum(int((c[a + 1:b] == c[a:b - 1]).sum()) for a, b in bl)


def null(c, bl, g):
    q = np.tile(c, (DRAWS, 1))
    for a, b in bl:
        q[:, a:b] = g.permuted(q[:, a:b], axis=1)
    return sum((q[:, a + 1:b] == q[:, a:b - 1]).sum(1) for a, b in bl)


def test(h, hb, l, lb, g):
    nh, nl = null(h, hb, g), null(l, lb, g)
    S, L = within(h, hb), within(l, lb)
    pairs = lambda bl: sum(b - a - 1 for a, b in bl)
    scale = pairs(hb) / pairs(lb)
    d = (nh - nh.mean()) - (nl - nl.mean()) * scale
    D = (S - nh.mean()) - (L - nl.mean()) * scale
    return dict(S=S, ES=round(float(nh.mean()), 2), L=L, EL=round(float(nl.mean()), 2),
                p=(int((nh >= S).sum()) + 1) / (DRAWS + 1), pD=(int((d >= D - 1e-9).sum()) + 1) / (DRAWS + 1))


def neighbor_gap(c, bl, orders):
    """Mean chance that heads of two neighboring pages match, less its mean over all page pairs,
    for each page order in orders."""
    K = int(c.max()) + 1
    V = np.stack([np.bincount(c[a:b], minlength=K) / (b - a) for a, b in bl])
    M = V @ V.T
    np.fill_diagonal(M, np.nan)
    allm = np.nanmean(M)
    return np.array([np.mean([M[o[i], o[i + 1]] for i in range(len(o) - 1)]) - allm for o in orders])


def between(h, hb, l, lb, g):
    orders = [np.arange(len(hb))] + [g.permutation(len(hb)) for _ in range(2000)]
    a, b = neighbor_gap(h, hb, orders), neighbor_gap(l, lb, orders)
    d = a - b
    pa = (int((a[1:] >= a[0]).sum()) + 1) / len(a)
    pd = (int((d[1:] >= d[0] - 1e-12).sum()) + 1) / len(d)
    return dict(gap=round(float(a[0]), 4), gapL=round(float(b[0]), 4), pB=pa, pBD=pd)


def readB(r):
    if r["pB"] <= .005 and r["pBD"] <= .01: return "supported"
    if r["pB"] > .05 and r["pBD"] > .05: return "refuted"
    return "undecided"


def read(r):
    if r["p"] <= .005 and r["pD"] <= .01: return "supported"
    if r["p"] > .05 and r["pD"] > .05: return "refuted"
    return "undecided"


def main(repo):
    P = T.recipes(Path(repo), "ZL3b")
    pages = [sum(1 for _ in g) for _, g in __import__("itertools").groupby(p["page"] for p in P)]
    two = [len(p["lines"]) > 1 for p in P]
    hb = blocks(pages)
    lpages, i = [], 0
    for k in pages:
        lpages.append(sum(two[i:i + k])); i += k
    lb = blocks(lpages)
    n, m = len(P), sum(two)
    pool, first = T.naibbe(Path(repo))
    keyof = {w: T.key(first(w)) for w in pool}
    words = np.array(pool)
    texts = sorted(T.TEXTS.glob("seed*.txt.gz"))
    print(f"heads {n} on {len(pages)} pages, line-2 openers {m}")

    def arm(name, seed):
        rng = np.random.default_rng(seed)
        lab = lambda ws: [keyof[w] for w in ws]
        l = lab(rng.choice(words, m))
        if name == "sorted":
            h = lab(sorted(rng.choice(words, n, replace=False)))
        elif name.endswith("% sorted"):
            h = lab(sorted(rng.choice(words, n, replace=False)))
            swap = rng.random(n) >= int(name.split("%")[0]) / 100
            h = [keyof[rng.choice(words)] if s else x for x, s in zip(h, swap)]
        elif name in ("page habit .3", "page habit .5"):
            q = float(name.split()[-1]); keys = sorted(set(keyof.values())); h = []
            bykey = {}
            for w in pool: bykey.setdefault(keyof[w], []).append(w)
            common = [k for k in keys if len(bykey[k]) >= 5]
            for k in pages:
                fav = rng.choice(common, 3, replace=False)
                for _ in range(k):
                    h.append(keyof[rng.choice(bykey[rng.choice(fav)])] if rng.random() < q else keyof[rng.choice(words)])
        else:
            path = texts[seed % len(texts)]
            lines = [s.split() for s in gzip.open(path, "rt").read().splitlines() if s.split()]
            start = (seed // len(texts)) * sum(len(p["lines"]) for p in P)
            i, h, l = start, [], []
            for p in P:
                h.append(T.key(lines[i][0]))
                if len(p["lines"]) > 1: l.append(T.key(lines[i + 1][0]))
                i += len(p["lines"])
        both = T.codes(h + l)
        r = test(both[:n], hb, both[n:], lb, np.random.default_rng(10_000 + seed))
        r |= between(both[:n], hb, both[n:], lb, np.random.default_rng(20_000 + seed))
        h = T.codes(h)
        return r | dict(Sall=T.matches(h), Eall=T.expected(h))

    for name in sys.argv[2:] or ("sorted", "75% sorted", "50% sorted", "page habit .3", "page habit .5", "generator"):
        rs = [arm(name, s) for s in SEEDS]
        tally = {v: sum(read(r) == v for r in rs) for v in ("supported", "undecided", "refuted")}
        ex = rs[0]
        print(f"{name}: {tally} of {len(rs)}; seed 0 S {ex['S']} vs {ex['ES']}, L {ex['L']} vs {ex['EL']}, p {ex['p']:.4f}, pD {ex['pD']:.4f}", flush=True)
        tB = {v: sum(readB(r) == v for r in rs) for v in ("supported", "undecided", "refuted")}
        print(f"  between pages: {tB}; seed 0 gap {ex['gap']} placebo {ex['gapL']} p {ex['pB']:.4f} pD {ex['pBD']:.4f}")
        print(f"  whole-section adjacent matches against T889's exchange expectation, mean of seeds: "
              f"{np.mean([r['Sall'] for r in rs]):.1f} vs {np.mean([r['Eall'] for r in rs]):.1f}")


if __name__ == "__main__":
    main(sys.argv[1])
