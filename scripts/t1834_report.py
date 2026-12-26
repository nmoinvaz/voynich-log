"""T1834: tables and graph from results/t1834/fit.json and heldout.json.
Prints them, and writes the tables between the marks in the README.
Usage: python3 t1834_report.py"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402

RES = HERE.parent / "results"
OUT = RES / "t1834"
TRAITS = {"edge": "Edge coupling (T448)", "R": "R", "reset": "Line reset", "wordmi": "Word-pair MI", "near": "Near repeats",
          "oneedit": "One-edit neighbors", "halves": "Halves MI", "drift": "Vocabulary drift rho", "types": "Types per 10k",
          "MF": "MF", "CV": "Word length CV", "Rlast": "R on last words"}
MORE = {"Singletons": (lambda x: x["gates"]["single"], ".1%"), "Split share, whole section": (lambda x: x.get("split_full", x["split"]), ".1%"),
        "h2 (chars)": (lambda x: x["gates"]["h2c"], ".3f"), "Edge coupling (gates)": (lambda x: x["gates"]["edge"], ".3f"),
        "Reader, lowest": (lambda x: x.get("recovered"), ".2%")}

med = statistics.median


def trait(x, k): return x["t448"][k][0] if k == "drift" else x["t448"][k]


def fmt(k, v):
    if k == "types": return f"{v:,.0f}"
    if k in ("near", "oneedit"): return f"{v:.1%}"
    return f"{v:.3f}"


def held(d, t535):
    out = []
    for L in "BA":
        voy = d["voynich"][L]
        new = [d["texts"][f"{L}_n6_f08_seed{s}"] for s in range(700, 705)]
        old = [t535["runs"][f"full|{L}|{s}"] for s in range(610, 615)]
        out += ["", f"### Section {L}", "", f"| Measure | Voynich {L} | Seeds 700-704 | Seeds missing | T535 committed, 610-614 |",
                "|---|---:|---:|---:|---:|"]
        for k, label in TRAITS.items():
            out.append(f"| {label} | {fmt(k, trait(voy, k))} | {fmt(k, med(trait(x, k) for x in new))} | "
                       f"{sum(k in x['misses'] for x in new)}/5 | {fmt(k, med(trait(x, k) for x in old))} |")
        out.append(f"| **Traits missed, median** | | **{med(len(x['misses']) for x in new):g}** | | "
                   f"**{med(len(x['misses']) for x in old):g}** |")
        for label, (get, f) in MORE.items():
            pick = min if label.startswith("Reader") else med
            v = "" if get(voy) is None else format(get(voy), f)
            out.append(f"| {label} | {v} | {format(pick(map(get, new)), f)} | | {format(pick(map(get, old)), f)} |")
        out += ["", "Missed per seed: " + "; ".join(f"{700 + i} {', '.join(x['misses'])}" for i, x in enumerate(new)) + "."]
    return out


def grid(d):
    out = ["| n | f | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | R | Word-pair MI | Reader, lowest | Outside band |",
           "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, c in d["cells"].items():
        missed = ", ".join(f"{k} {n}" for k, n in c["missed"])
        out.append(f"| {c['n']} | {c['f']:.2f}{' ◀' if name == d['chosen'] else ''} | {c['misses']:g} | {missed} | {c['types']:,.0f} | "
                   f"{c['split']:.1%} | {c['singletons']:.1%} | {c['h2']:.3f} | {c['edge']:.3f} | {c['R']:.3f} | {c['wordmi']:.3f} | "
                   f"{c['reader']:.2%} | {c['outside']:.3f} |")
    return out


def graph(d):
    voy = d["voynich"]["B"]
    W, H, TOP, LEFT = 900, 300, 92, (76, 516)
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, "Voynich B's word types and split share over the cipher scribe's tables and run-together rate",
               "Medians of fit seeds 690-692. Line and shading: Voynich B and the band the choice rule uses.")
    panels = (("types", "word types per 10,000 words", voy["t448"]["types"], max(.25 * voy["t448"]["types"], 300),
               (1500, 4000), lambda v: f"{v:,.0f}", 1),
              ("split", "one-off words that split in two (%)", voy["split"] * 100, voy["split"] * 25, (10, 55), lambda v: f"{v:g}", 100))
    for x0, (key, label, target, band, (lo, hi), yfmt, scale) in zip(LEFT, panels):
        w = 356
        ymap_ = dg.Axis(lo, hi, TOP + H, TOP)
        svg.add(f'<rect x="{x0}" y="{ymap_(target + band):.1f}" width="{w}" height="{ymap_(target - band) - ymap_(target + band):.1f}" '
                f'fill="{dg.INK_SOFT}" opacity="0.10"/>')
        X, Y = dg.axes(svg, x0, TOP, w, H, (.03, .17), (lo, hi), "run-together rate f", label,
                       xfmt=lambda v: f"{v:.2f}".lstrip("0"), yfmt=yfmt)
        svg.line(x0, Y(target), x0 + w, Y(target), dg.INK, 1.5)
        svg.text(x0 + w - 4, Y(target) - 5, f"Voynich B {target:,.0f}" if key == "types" else f"Voynich B {target:.1f}%",
                 size=11, fill=dg.INK, anchor="end")
        for i, n in enumerate((4, 5, 6)):
            cells = [c for c in d["cells"].values() if c["n"] == n]
            pts = [(X(c["f"]), Y(c[key] * scale)) for c in cells]
            for a, b in zip(pts, pts[1:]): svg.line(*a, *b, dg.SERIES[i], 2)
            for c, (px, py) in zip(cells, pts):
                dg.marker(svg, dg.SHAPES[i], px, py, dg.SERIES[i], f"{n} tables, f {c['f']:.2f}: {c[key] * scale:,.1f}")
        c = d["cells"][d["chosen"]]
        dg.callout(svg, X(c["f"]), Y(c[key] * scale), "chosen (T535)", dx=-6 if key == "types" else 30,
                   dy=-58 if key == "types" else 52)
        both = d["cells"]["n4_f08"]
        dg.callout(svg, X(both["f"]), Y(both[key] * scale), "both in band, 3 misses", dx=44 if key == "types" else -10,
                   dy=100 if key == "types" else -62)
    for i, n in enumerate((4, 5, 6)):
        px = 560 + 100 * i
        dg.marker(svg, dg.SHAPES[i], px, 66, dg.SERIES[i], f"{n} tables")
        svg.text(px + 11, 70, f"{n} tables", size=11, fill=dg.INK)
    height = dg.footnote(svg, ["scripts/t1834_scribe.py over t535_combined_edge.py, t565_fewer_tables.py",
                               "Latin Bible, first 56,000 letters", "fit seeds 690-692"], dg.host_specs(), [], TOP + H + 46,
                         "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1834.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    fit = json.loads((OUT / "fit.json").read_text())
    heldout = json.loads((OUT / "heldout.json").read_text())
    text = (OUT / "README.md").read_text()
    for mark, lines in (("held", held(heldout, json.loads((RES / "t535/t535.json").read_text()))), ("grid", grid(fit))):
        body = "\n".join(lines).strip()
        print(body, end="\n\n")
        head, rest = text.split(f"<!-- {mark} -->")
        text = f"{head}<!-- {mark} -->\n{body}\n<!-- end {mark} -->{rest.split(f'<!-- end {mark} -->')[1]}"
    (OUT / "README.md").write_text(text)
    graph(fit)
