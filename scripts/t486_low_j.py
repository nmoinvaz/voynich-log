"""T486 exploratory arm: the same charts at lower j (after the verdict). Usage: t486_low_j.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t467_walk_junction as W  # noqa: E402
import t486_walk_unfitted as U  # noqa: E402

J_VALUES = (.05, .1, .15)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5])
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
        U.CHARTS[L] = {n: U.unfitted(W.TAB[L], n) for n in U.NAMES}
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(2)
    close = lambda e, L: abs(e - E[L]) / E[L]
    keys = [(n, j, s, m) for n in U.NAMES for j in J_VALUES for s in U.S_VALUES for m in U.MOVES]
    grid = {}
    for key, x in zip(keys, pool.imap(U.run, [(n, "A", j, s, m, U.SEEDS[0]) for n, j, s, m in keys], chunksize=1)):
        grid[key] = dict(miss=len(x["miss"]), edge=x["edge"], legal=x["legal"])
        print(U.stem(*key), grid[key]["miss"], f"{x['edge']:+.3f}", file=sys.stderr, flush=True)
    within = [k for k in grid if close(grid[k]["edge"], "A") <= .25]
    best = min(grid, key=lambda k: (grid[k]["miss"], close(grid[k]["edge"], "A")))
    md = ["## T486 exploratory: the same charts at j = 0.05, 0.1, 0.15 (after the verdict)", "",
          f"Scan on A, seed 455: {len(within)} of {len(grid)} settings have edge excess within 25% of Voynich; "
          f"misses range {min(g['miss'] for g in grid.values())}-{max(g['miss'] for g in grid.values())}.",
          f"Chosen on A by the plan's rule: {U.stem(*best)}.", "",
          "| Layout | Misses per seed | Median | Edge excess, median | Off Voynich | Near-repeat excess, mean | Singleton share | h2 |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    res = {}
    for L in "AB":
        runs = pool.map(U.run, [(best[0], L, *best[1:], seed) for seed in U.SEEDS], chunksize=1)
        for seed, x in zip(U.SEEDS, runs):
            (out / U.filename(*best, L, seed)).write_text(U.dumps(x["T"]))
        c = TW.flat(runs[0]["T"])
        r = res[L] = dict(seeds=[len(x["miss"]) for x in runs], edge=[x["edge"] for x in runs], near=[x["r"]["near"] for x in runs],
                          missed=[x["miss"] for x in runs], singles=G.singleton_share(c), h2=G.h2(c),
                          legal=all(x["legal"] for x in runs))
        md.append(f"| {L} | {' '.join(map(str, r['seeds']))} | {statistics.median(r['seeds'])} | {statistics.median(r['edge']):+.3f} | "
                  f"{(statistics.median(r['edge']) - E[L]) / E[L]:+.1%} | {statistics.mean(r['near']):+.1%} | {r['singles']:.3f} | {r['h2']:.3f} |")
    md += ["", "Traits missed in B (of 5 seeds): " + ", ".join(
        f"{SC.LABEL[k]} {sum(k in m for m in res['B']['missed'])}" for k in T4.KEYS if any(k in m for m in res["B"]["missed"])) + ".",
        "", f"Legality: {all(g['legal'] for g in grid.values()) and res['A']['legal'] and res['B']['legal']}."]
    (out / "low_j.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    json.dump(dict(grid={U.stem(*k): v for k, v in grid.items()}, chosen=U.stem(*best), results=res),
              open(out / "low_j.json", "w"), indent=1)
