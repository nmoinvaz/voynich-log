"""T592: split share against the number of words measured. Plan: results/t592/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t592_split_size.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, math, os, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t588_section_habits as H  # noqa: E402
from t252_joins import joins  # noqa: E402
import data_graphs as dg  # noqa: E402

RES = HERE.parent / "results"
SIZES, DRAWS = (1000, 2000, 4000, 8000, "whole"), 20
SETS = {"T581": range(910, 915), "T590": range(950, 955)}
med = statistics.median


def pagewords(T): return [[w for para in pg for ln in para for w in ln] for pg in T]


def point(ws):
    c = Counter(ws)
    hap, share, _ = joins(ws)
    return {"words": len(ws), "split": share, "common": sum(n >= 5 for n in c.values()), "oneoff": hap,
            "splits": round(share * hap), "types": len(c)}


def curve(pages, order):
    out, ws, todo = {}, [], list(SIZES[:-1])
    for i in order:
        ws += pages[i]
        while todo and len(ws) >= todo[0]: out[str(todo.pop(0))] = point(ws)
    assert not todo
    out["whole"] = point(ws)
    return out


def curves(pages):
    rnd, draws = random.Random(592), []
    for _ in range(DRAWS):
        order = list(range(len(pages)))
        rnd.shuffle(order)
        draws.append(curve(pages, order))
    return {"page": curve(pages, range(len(pages))), "random": draws}


def shuffled(pages):
    rnd = random.Random("shuffle 592")
    return [rnd.sample(p, len(p)) for p in pages]


def same(a, b):
    return all(abs(x[str(n)]["split"] - y[str(n)]["split"]) < 1e-12
               for x, y in zip([a["page"], *a["random"]], [b["page"], *b["random"]]) for n in SIZES)


def load(n): return json.loads((RES / n).read_text())


def summary(runs, n, mode):
    """Median over texts of each text's median over its draws, with the lowest and highest single value."""
    per = [[c[str(n)] for c in (r["random"] if mode == "random" else [r["page"]])] for r in runs]
    every = [p["split"] for s in per for p in s]
    out = {k: med(med(p[k] for p in s) for s in per) for k in ("words", "split", "common", "oneoff", "splits")}
    return {**out, "low": min(every), "high": max(every)}


def slope(c, L, whole):
    xs = [math.log2(whole[L] if n == "whole" else n) for n in SIZES]
    return statistics.linear_regression(xs, [100 * c[str(n)]["split"] for n in SIZES]).slope


def crossings(a, b, L, whole):
    xs = [math.log2(whole[L] if n == "whole" else n) for n in SIZES]
    d = [a[str(n)]["split"] - b[str(n)]["split"] for n in SIZES]
    return [round(2 ** (x0 + (x1 - x0) * d0 / (d0 - d1))) for x0, x1, d0, d1 in zip(xs, xs[1:], d, d[1:]) if d0 * d1 < 0]


def graph(res, out):
    ph = 300
    svg = dg.Svg(1000)
    dg.caption(svg, 16, 24, "Split share against words measured",
               "Random page draws; each point is the median, bars run from the lowest to the highest value. Higher means more one-off words split in two.")
    look = (("Voynich", dg.SERIES[0], "circle", 0), ("T581", dg.SERIES[1], "square", -4), ("T590", dg.SERIES[2], "diamond", 4))
    dg.legend(svg, 984, 58, [(n if n == "Voynich" else f"{n} scribe (squares)" if n == "T581" else f"{n} scribe (diamonds)", c)
                              for n, c, _, _ in look])
    top = max(v["high"] for s in res["curves"].values() for v in s["random"].values())
    for i, L in enumerate("AB"):
        y0 = 90 + i * (ph + 80)
        svg.text(70, y0 - 8, f"section {L} (whole: {res['whole'][L]:,} words)", 12, dg.INK, weight="bold")
        X, Y = dg.axes(svg, 70, y0, 900, ph, (900, 26000, "log"), (0, 10 * int(10 * top + 1)), "words measured (log scale)",
                       "split share (%)", xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.0f}")
        for name, color, shape, off in look:
            c = res["curves"][f"{name} {L}"]["random"]
            pts = [(X(res["whole"][L] if n == "whole" else n) + off, n, c[str(n)]) for n in SIZES]
            for (x0, _, a), (x1, _, b) in zip(pts, pts[1:]): svg.line(x0, Y(100 * a["split"]), x1, Y(100 * b["split"]), color, 2)
            for x, n, v in pts:
                svg.line(x, Y(100 * v["low"]), x, Y(100 * v["high"]), color)
                for end in ("low", "high"): svg.line(x - 3, Y(100 * v[end]), x + 3, Y(100 * v[end]), color)
                dg.marker(svg, shape, x, Y(100 * v["split"]), color,
                          f"{name} {L}, {n} words: {v['split']:.1%} ({v['low']:.1%} to {v['high']:.1%})")
        v = res["curves"][f"Voynich {L}"]["random"]["4000"]["split"]
        dg.callout(svg, X(4000), Y(100 * v), f"Voynich {v:.1%} at 4,000", dx=-30, dy=-60)
    height = dg.footnote(svg, ["scripts/t592_split_size.py on T581 and T590 verdict texts", "ZL3b"], dg.host_specs(), [],
                         90 + 2 * ph + 80 + 40, "github.com/nmoinvaz/voynich-log")
    (out / "t592.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve()
    H.R.setup(out)
    V = H.V
    texts = {f"Voynich {L}": V.U.V[L] for L in "AB"}
    recorded = {f"Voynich {L}": [load("t581/t581.json")["voynich"][L]["split"], load("t590/voynich.json")[L]["0"]["split"]] for L in "AB"}
    for t, seeds in SETS.items():
        ver = load(f"{t.lower()}/verdict.json")
        for L in "AB":
            for s in seeds:
                stem = RES / t.lower() / f"{L}_seed{s}"
                texts[f"{t} {L} {s}"] = H.rebuild(stem)
                assert len(texts[f"{t} {L} {s}"]) == len(V.U.V[L])
                name, = [n for n in ver if n.endswith(f"_{L}_seed{s}")]
                recorded[f"{t} {L} {s}"] = [ver[name]["split"]]
    pages = {n: pagewords(T) for n, T in texts.items()}
    runs, bad1, bad2, md = {}, [], [], ["## T592 controls", ""]
    for n, p in pages.items():
        runs[n] = curves(p)
        if any(abs(runs[n]["page"]["whole"]["split"] - r) >= 1e-12 for r in recorded[n]): bad1.append(n)
        if not same(runs[n], curves(shuffled(p))): bad2.append(n)
        print(n, round(runs[n]["page"]["whole"]["split"], 4), flush=True)
    md += [f"1. Whole-section split share against the recorded values, {len(pages)} texts: "
           f"{'all equal (pass)' if not bad1 else 'FAIL: ' + ', '.join(bad1)}.",
           f"2. Words shuffled within pages, {len(pages)} texts, page order and {DRAWS} draws at {len(SIZES)} sizes: "
           f"{'identical (pass)' if not bad2 else 'FAIL: ' + ', '.join(bad2)}.", "",
           "| Text | Whole, recorded | Whole, here |", "|---|---:|---:|",
           *(f"| {n} | {recorded[n][0]:.2%} | {runs[n]['page']['whole']['split']:.2%} |" for n in pages)]
    (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:4]))
    if bad1 or bad2: sys.exit("control-failed")

    groups = {f"Voynich {L}": [runs[f"Voynich {L}"]] for L in "AB"}
    for t, seeds in SETS.items():
        for L in "AB": groups[f"{t} {L}"] = [runs[f"{t} {L} {s}"] for s in seeds]
    whole = {L: len([w for p in pages[f"Voynich {L}"] for w in p]) for L in "AB"}
    res = {"whole": whole, "curves": {g: {m: {str(n): summary(r, n, m) for n in SIZES} for m in ("random", "page")}
                                      for g, r in groups.items()}, "rule": {}, "texts": runs}
    for g, c in res["curves"].items():
        L = g.split()[1]
        res["rule"][g] = {}
        for m in ("random", "page"):
            at, full = c[m]["4000"]["split"], c[m]["whole"]["split"]
            x = {"off": (at - full) / full, "dependent": abs(at - full) > .25 * full, "slope": slope(c[m], L, whole)}
            if not g.startswith("Voynich"):
                v = res["curves"][f"Voynich {L}"][m]
                x.update(ratio=x["slope"] / slope(v, L, whole), crossings=crossings(c[m], v, L, whole))
            res["rule"][g][m] = x
    (out / "t592.json").write_text(json.dumps(res, indent=1) + "\n")
    graph(res, out)
    head = "| Text set | " + " | ".join(f"{n:,}" if n != "whole" else "whole" for n in SIZES) + " |\n|---|" + "---:|" * len(SIZES)
    for m in ("random", "page"):
        print(f"\n{m}\n{head}")
        for g, c in res["curves"].items():
            print(f"| {g} | " + " | ".join(f"{v['split']:.1%} ({100 * v['low']:.1f}-{100 * v['high']:.1f})" for v in c[m].values()) + " |")
        print()
        for g, x in res["rule"].items(): print(g, m, x[m])
    print()
    for g, c in res["curves"].items():
        print(g, "common/one-off/split/words", [(v["common"], v["oneoff"], v["splits"], v["words"]) for v in c["random"].values()])
