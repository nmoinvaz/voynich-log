"""Exploratory, after the T514 verdict: A at slip rates past the grid, and where slips land.
Usage: PYTHONHASHSEED=0 t514_beyond.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t487_sheet_revision as T9  # noqa: E402
import t498_sheet_mutate as T8  # noqa: E402
import t514_pen_slips as P  # noqa: E402

V_BEYOND = (.25, .3)

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5])
    P.V["A"] = SC.structure("A"); P.TV["A"] = T4.measures(P.V["A"], T4.SEED); P.TAB["A"] = TW.table(SC.words(P.V["A"]))
    P.SUITS["A"] = T9.suits("A"); P.BOUNDS["A"] = T9.bounds("A")
    P.GRAMMAR["A"] = [set().union(*map(T8.pairs, col)) for col in P.TAB["A"]]
    P.build("A", P.SEEDS)
    real = G.singleton_share(TW.flat(P.V["A"])); md = ["## T514 exploratory: past the grid, A", "",
        "| v | Singletons | Gap | Types per 10k | Gap | Traits missed | Median | Legal |", "|---:|---:|---:|---:|---:|---|---:|---|"]
    res = {}
    for v in V_BEYOND:
        with P.pool() as p: runs = p.map(P.run, [("A", v, s) for s in P.SEEDS], chunksize=1)
        g = res[str(v)] = P.summary(runs); s, t = P.med(g["singles"]), P.med(g["types"])
        md.append(f"| {v} | {s:.3f} | {(s - real) / real:+.1%} | {t:,.0f} | {t / P.TV['A']['types'] - 1:+.1%} | "
                  f"{' '.join(map(str, g['seeds']))} | {g['median']} | {g['legal']} |")

    md += ["", "Slipped words by how often the written form stands in the whole text (seed 455):", "",
           "| v | Slips | Once only | 2-5 times | More |", "|---:|---:|---:|---:|---:|"]
    for v in (.03, .2):
        T, made = P.slipped(P.BASE["A", P.SEEDS[0]], v, P.SEEDS[0], P.GRAMMAR["A"])
        count = collections.Counter(tuple(w) for w in SC.words(T)); n = [count[b] for _, b in made]
        shares = [sum(map(f, n)) / len(n) for f in (lambda c: c == 1, lambda c: 1 < c <= 5, lambda c: c > 5)]
        res[f"landing_{v}"] = shares
        md.append(f"| {v} | {len(n):,} | " + " | ".join(f"{x:.1%}" for x in shares) + " |")
    print("\n".join(md)); (out / "beyond.md").write_text("\n".join(md) + "\n")
    json.dump(res, open(out / "beyond.json", "w"), indent=1)
