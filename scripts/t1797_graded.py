"""Exploratory, after T1797's verdict: how often does each planted arm give a between-page gap and D at least as
large as T1797's observed ones? Arms and layout as scripts/alpha_page_forecast.py, keys seeded as T1797 seeds them.
Usage: uv run --no-project --with numpy --with pandas --python 3.14 python -B scripts/t1797_graded.py REPO [ARM...]"""
import gzip, itertools, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t889_order as T  # noqa: E402
import alpha_page_forecast as A  # noqa: E402

OBS = {"ZL3b": (.021901, .016924), "IT2a": (.021307, .017361)}  # results/t1797/result.csv
SEEDS = range(200, 400)


def main(repo):
    random.seed("1797")
    P = T.recipes(Path(repo), "ZL3b")
    pages = [sum(1 for _ in g) for _, g in itertools.groupby(p["page"] for p in P)]
    two = [len(p["lines"]) > 1 for p in P]
    hb, lp, i = A.blocks(pages), [], 0
    for k in pages:
        lp.append(sum(two[i:i + k])); i += k
    lb, n, m = A.blocks(lp), len(P), sum(two)
    pool, first = T.naibbe(Path(repo))
    keyof = {w: T.key(first(w)) for w in pool}
    words = np.array(pool)
    bykey = {}
    for w in pool: bykey.setdefault(keyof[w], []).append(w)
    common = [k for k in sorted(bykey) if len(bykey[k]) >= 5]
    texts = sorted(T.TEXTS.glob("seed*.txt.gz"))
    ident = [np.arange(len(hb))]

    def arm(name, seed):
        rng = np.random.default_rng(seed)
        lab = lambda ws: [keyof[w] for w in ws]
        l = lab(rng.choice(words, m))
        if name.endswith("sorted"):
            share = 1.0 if name == "sorted" else int(name.split("%")[0]) / 100
            h = lab(sorted(rng.choice(words, n, replace=False)))
            h = [keyof[rng.choice(words)] if rng.random() >= share else x for x in h]
        elif name.startswith("drifting habit"):
            keep, q = (float(x) for x in name.split()[2:4])
            h, fav = [], list(rng.choice(common, 3, replace=False))
            for k in pages:
                fav = [f if rng.random() < keep else rng.choice(common) for f in fav]
                h += [keyof[rng.choice(bykey[rng.choice(fav)])] if rng.random() < q else keyof[rng.choice(words)] for _ in range(k)]
        elif name.startswith("page habit"):
            h = []
            for k in pages:
                fav = rng.choice(common, 3, replace=False)
                h += [keyof[rng.choice(bykey[rng.choice(fav)])] if rng.random() < .5 else keyof[rng.choice(words)] for _ in range(k)]
        else:
            lines = [s.split() for s in gzip.open(texts[seed % 20], "rt").read().splitlines() if s.split()]
            i, h, l = (seed // 20 % 2) * sum(len(p["lines"]) for p in P), [], []
            for p in P:
                h.append(T.key(lines[i][0]))
                if len(p["lines"]) > 1: l.append(T.key(lines[i + 1][0]))
                i += len(p["lines"])
        c = T.codes(h + l)
        a, b = A.neighbor_gap(c[:n], hb, ident)[0], A.neighbor_gap(c[n:], lb, ident)[0]
        return a, a - b

    print("| arm | runs | gap >= ZL3b's (.0219) | D >= ZL3b's (.0169) | both >= IT2a's (.0213, .0174) |")
    print("|---|---:|---:|---:|---:|")
    for name in sys.argv[2:] or ("sorted", "75% sorted", "50% sorted", "25% sorted", "page habit .5", "drifting habit .67 .5", "drifting habit .8 .3", "drifting habit .9 .5", "generator"):
        seeds = range(40) if name == "generator" else SEEDS
        r = [arm(name, s) for s in seeds]
        g = sum(a >= OBS["ZL3b"][0] for a, _ in r); d = sum(x >= OBS["ZL3b"][1] for _, x in r)
        both = sum(a >= OBS["IT2a"][0] and x >= OBS["IT2a"][1] for a, x in r)
        print(f"| {name} | {len(r)} | {g / len(r):.0%} | {d / len(r):.0%} | {both / len(r):.0%} |", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
