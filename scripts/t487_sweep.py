"""T487, exploratory, after control 4 failed: drift rho of the generator text against r, A layout only, no trait scoring.
Usage: t487_sweep.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t487_sheet_revision as T  # noqa: E402
from data_graphs import (SERIES, INK, INK_SOFT, Svg, axes, better_hint, callout, caption,  # noqa: E402,F401
                         footnote, marker)

R = (0, *T.R_VALUES)


def rho(job):
    r, seed = job
    V, sh, at = T.V["A"], T.sheets("A", r, seed), T.BOUNDS["A"]
    sk = SC.skeleton(V); n = sum(c for pg in sk for c, _ in pg)
    scale = SC.mean_len(T.compose(sh, at, n, seed)[0][:20000]) / SC.mean_len(SC.words(V))
    ws, starts = T.compose(sh, at, n, seed, sk, scale)
    return SC.drift(SC.equal_pages(T.T7.lay(ws, sk, starts)))


def plot(res, voynich, path):
    W, H, X, Y = 720, 300, 60, 70
    svg = Svg(W)
    svg.text(16, 24, "T487: page-order drift from a sheet revised at each quire", size=15, fill=INK, weight="bold")
    svg.text(16, 44, "exploratory (control 4 failed): generator text, A layout; line = median of 5 seeds, dots = seeds", size=11)
    xm, ym = axes(svg, X, Y, 620, H, (-.05, 1.05), (-.05, .3), "r, share of sheet rows rewritten at each new quire",
                  "drift rho (vocabulary distance vs page distance)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:+.2f}")
    for v, label in ((voynich["A"], f"Voynich A {voynich['A']:+.3f}"), (voynich["B"], f"Voynich B {voynich['B']:+.3f}"),
                     (.1, "drift trait needs rho of at least 0.10 (and p < 0.01)")):
        svg.add(f'<line x1="{X}" x2="{X + 620}" y1="{ym(v):.1f}" y2="{ym(v):.1f}" stroke="{INK_SOFT}" '
                f'stroke-width="1" stroke-dasharray="4 3"/>')
        up = v != voynich["B"]
        svg.text(X + 150 if v > .2 else xm(.45), ym(v) + (-4 if up else 12), label, size=10)
    med = [(xm(r), ym(statistics.median(a for a, _ in res[r]))) for r in R]
    svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in med)}" fill="none" stroke="{SERIES[0]}" stroke-width="2"/>')
    for r in R:
        for seed, (a, p) in zip(TW.SEEDS, res[r]):
            marker(svg, "circle", xm(r), ym(a), SERIES[0], f"r {r}, seed {seed}: rho {a:+.3f}, p {p:.3f}")
    top = max(R, key=lambda r: statistics.median(a for a, _ in res[r])); m = statistics.median(a for a, _ in res[top])
    callout(svg, xm(top), ym(m), f"highest median {m:+.3f} at r = {top:g}", dx=60, dy=-75)
    better_hint(svg, X, Y, 620, H, "right", label="more drift")
    h = footnote(svg, ["scripts/t487_sweep.py", "drift as in scripts/t177_183.py"], "", [], Y + H + 44,
                 "https://github.com/nmoinvaz/voynich-log")
    path.write_text(svg.finish(h))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5])
    for L in "AB":
        T.V[L] = SC.structure(L)
    T.TAB["A"] = TW.table(SC.words(T.V["A"])); T.SUITS["A"] = T.suits("A"); T.BOUNDS["A"] = T.bounds("A")
    voynich = {L: SC.drift(SC.equal_pages(T.V[L])) for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(2)
    res = {r: pool.map(rho, [(r, seed) for seed in TW.SEEDS], chunksize=1) for r in R}
    md = ["", "### Exploratory, outside the rule: drift rho against r (generator text, A layout)", "",
          "| r | Drift rho, seeds 455-459 | Median | Seeds with rho >= 0.1 and p < 0.01 |", "|---:|---|---:|---:|"]
    for r, v in res.items():
        md.append(f"| {r} | {' '.join(f'{a:+.3f}' for a, _ in v)} | {statistics.median(a for a, _ in v):+.3f} | "
                  f"{sum(SC.drifts(x) for x in v)} of 5 |")
    print("\n".join(md))
    with open(out / "t487.md", "a") as f: f.write("\n".join(md) + "\n")
    json.dump(dict(voynich=voynich, sweep={str(r): v for r, v in res.items()}), open(out / "sweep.json", "w"), indent=1)
    plot(res, {L: v[0] for L, v in voynich.items()}, out / "drift_r.svg")
