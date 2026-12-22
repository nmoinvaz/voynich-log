"""T555 exploratory null: the two-way chart with the ending ignored (first glyph alone names the core), k = 1 and .75.
Tests whether the word-pair MI lift needs the word-to-word link. Not in the plan's rule.
Usage: t555_null.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t467_walk_junction as W  # noqa: E402
import t510_suffix_chart as F  # noqa: E402
import t555_two_way as T  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
    rows_a, shown = T.U.unfitted(W.TAB["A"], T.CHART)
    on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
    W.LINK["A"] = rows_a, shown
    W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
    NAMED = F.core_chart(W.TAB); real = T.bare_chart(W.TAB)
    cores = W.TAB["A"][1]; heads = sorted({c[0] for c in cores if c})
    pick = {h: cores[random.Random("t555-null|" + h).choice([r for r, c in enumerate(cores) if c and c[0] == h])] for h in heads}
    ends = sorted({e for t in W.TAB.values() for e in t[2] if e})
    null = {(e, h): pick[h] for e in ends for h in heads}
    for L in "AB":
        for dest, chart in ((T.PREFIXED, NAMED), (T.BARE, null)):
            dest[id(W.TAB[L])] = {e: W.TAB[L][1].index(c) for e, c in chart.items() if c in W.TAB[L][1]}
    pool = multiprocessing.get_context("fork").Pool(3)
    V = {L: dict(wordmi=W.TV[L]["wordmi"], edge=G.edge_excess(TW.flat(W.V[L]))) for L in "AB"}
    lines = ["## T555 exploratory null: first glyph alone names the core (ending ignored)", "",
             "| Layout | k | Word-pair MI excess | Voynich | Edge excess | Voynich | Median misses | Singletons |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        for k in (.75, 1):
            runs = pool.map(T.run, [(L, k, seed, True) for seed in T.SEEDS[L]], chunksize=1)
            m = lambda f: statistics.median(f(x) for x in runs)
            lines.append(f"| {L} | {k} | {m(lambda x: x['r']['wordmi']):+.3f} | {V[L]['wordmi']:+.3f} | {m(lambda x: x['edge']):+.3f} | {V[L]['edge']:+.3f} | "
                         f"{m(lambda x: len(x['miss']))} | {m(lambda x: x['gate']['single']):.1%} |")
            print(lines[-1], flush=True)
    (out / "t555_null.md").write_text("\n".join(lines) + "\n")
