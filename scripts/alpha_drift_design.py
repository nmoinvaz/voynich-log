"""Design search, planted keys only (exploratory): can any of three statistics separate an alphabetical recipe
list from a drifting head habit at T1797's between-page gap? No manuscript key is read; only the layout of T889's
ZL3b recipe paragraphs. Arms as scripts/t1797_graded.py, plus a drift over 3-unit openings and a scribe who copies
the previous head. Usage: uv run --no-project --with numpy --with pandas --python 3.14 python -B
scripts/alpha_drift_design.py REPO"""
import itertools, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t889_order as T  # noqa: E402
import alpha_page_forecast as A  # noqa: E402

ARMS = ("sorted", "75% sorted", "50% sorted", "drifting habit .67 .5", "drifting habit .9 .5", "drifting habit .8 .3",
        "3-unit drift .67 .5", "3-unit drift .8 .4", "3-unit drift .9 .3", "copy .1", "copy .2")
SEEDS, WSEEDS, DRAWS, OBS = range(200, 300), range(200, 230), 1000, .0219


def main(repo):
    P = T.recipes(Path(repo), "ZL3b")
    pages = [sum(1 for _ in g) for _, g in itertools.groupby(p["page"] for p in P)]
    hb, n = A.blocks(pages), len(P)
    pool, first = T.naibbe(Path(repo))
    enc = {w: first(w) for w in pool}
    k2of = {w: T.key(enc[w]) for w in pool}
    k3of = {w: T.key(enc[w], 3) for w in pool}
    words = np.array(pool)
    by2, by3 = {}, {}
    for w in pool:
        by2.setdefault(k2of[w], []).append(w); by3.setdefault(k3of[w], []).append(w)
    c2 = [k for k in sorted(by2) if len(by2[k]) >= 5]
    c3 = [k for k in sorted(by3) if len(by3[k]) >= 3]

    def arm(name, seed):
        rng = np.random.default_rng(seed)
        if name.endswith("sorted"):
            share = 1.0 if name == "sorted" else int(name.split("%")[0]) / 100
            ws = sorted(rng.choice(words, n, replace=False))
            return [rng.choice(words) if rng.random() >= share else x for x in ws]
        if name.startswith("copy"):
            c, ws = float(name.split()[1]), []
            for a, b in hb:
                ws += [None] * (b - a)
                for i in range(a, b):
                    ws[i] = ws[i - 1] if i > a and rng.random() < c else rng.choice(words)
            return ws
        three = name.startswith("3-unit")
        keep, q = (float(x) for x in name.split()[2:4])
        common, by = (c3, by3) if three else (c2, by2)
        ws, fav = [], list(rng.choice(common, 3, replace=False))
        for k in pages:
            fav = [f if rng.random() < keep else rng.choice(common) for f in fav]
            ws += [rng.choice(by[rng.choice(fav)]) if rng.random() < q else rng.choice(words) for _ in range(k)]
        return ws

    def between(ws):
        k2 = T.codes([k2of[w] for w in ws]); k3 = [k3of[w] for w in ws]
        gap = A.neighbor_gap(k2, hb, [np.arange(len(hb))])[0]
        X = np.stack([np.bincount(k2[a:b], minlength=int(k2.max()) + 1) for a, b in hb]) >= 2
        returns = sum(max(int(on[0]) + int((on[1:] & ~on[:-1]).sum()) - 1, 0) for on in X.T)
        adj = [k3[i] == k3[i + 1] for i in range(n - 1) if k2[i] == k2[i + 1]]
        far = [k3[i] == k3[j] for i in range(n) for j in range(i + 5, n) if k2[i] == k2[j]]
        return gap, returns, (np.mean(adj) if adj else np.nan) - np.mean(far)

    def within(ws, rng):
        k2 = [k2of[w] for w in ws]; k3 = np.array([k3of[w] for w in ws], dtype=object)
        pairs = [i for a, b in hb for i in range(a, b - 1) if k2[i] == k2[i + 1]]
        count = lambda q: sum(q[i] == q[i + 1] for i in pairs)
        groups = {}
        for pi, (a, b) in enumerate(hb):
            for i in range(a, b): groups.setdefault((pi, k2[i]), []).append(i)
        idx = [np.array(v) for v in groups.values() if len(v) > 1]
        S, null = count(k3), np.empty(DRAWS)
        for d in range(DRAWS):
            q = k3.copy()
            for v in idx: q[v] = q[rng.permutation(v)]
            null[d] = count(q)
        return (int((null >= S).sum()) + 1) / (DRAWS + 1)

    print("| arm | gap, mean | returns, mean (sd) | deeper order between, mean (sd) | runs within .006 of .0219: returns, deeper | within-page p <= .005 |")
    print("|---|---:|---:|---:|---|---:|")
    for name in ARMS:
        r = np.array([between(arm(name, s)) for s in SEEDS])
        near = np.abs(r[:, 0] - OBS) < .006
        nr = f"{near.sum()}: {r[near, 1].mean():.1f}, {np.nanmean(r[near, 2]):+.3f}" if near.any() else "0"
        w = np.mean([within(arm(name, s), np.random.default_rng(5000 + s)) <= .005 for s in WSEEDS])
        print(f"| {name} | {r[:, 0].mean():.4f} | {r[:, 1].mean():.1f} ({r[:, 1].std():.1f}) | "
              f"{np.nanmean(r[:, 2]):+.3f} ({np.nanstd(r[:, 2]):.3f}) | {nr} | {w:.0%} |", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
