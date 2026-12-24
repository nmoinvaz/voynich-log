"""Tables and graph from results/t1795. Writes tables.md and misses.svg.
Usage: python3.14 -B -s scripts/t1795_report.py gate|manuscript"""
import json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as G  # noqa: E402

OUT = HERE.parent / "results/t1795"
INT = json.loads((Path.home() / "Source/voynich-research/research/2026-12-19-fabrication/INTERVALLES2.json").read_text())
MODELS = ("copying", "combined")
NAMES = {"copying": "copying only", "combined": "copying + junction"}
SECTIONS = ("A", "B")


def num(v):
    if v is None: return "-"
    if isinstance(v, list): return f"{v[0]:+.3f}, p {v[1]:.3f}"
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:.4g}"


def median(values):
    if any(v is None for v in values): return None
    if isinstance(values[0], list): return [statistics.median(v[i] for v in values) for i in range(2)]
    return statistics.median(values)


def values(section, beta, model, k):
    cell = "0,1" if model == "copying" else f"{beta},1"
    return median([section["texts"][f"{cell},{s}"]["traits"][k] for s in range(11, 16)])


def tables(data):
    """Every trait's value and match for each model and section, against the manuscript."""
    md = ["# T1795: traits against the manuscript", "", "## Edge excess by beta", "",
          "Median of seeds 1 to 3, c 1. The picked beta is bold.", "",
          "| section | own | " + " | ".join(data["sections"]["A"]["targets"]["manuscript"]["edge_by_beta"]) + " |",
          "|---|" + "---:|" * 8]
    for name in SECTIONS:
        r = data["sections"][name]["targets"]["manuscript"]
        cells = [f"**{v:.3f}**" if float(b) == r["beta"] else f"{v:.3f}" for b, v in r["edge_by_beta"].items()]
        md.append(f"| {name} | {r['edge_target']:.3f} | " + " | ".join(cells) + " |")
    md += ["", "## Every trait", "",
           "Each cell is the median of seeds 11 to 15, then the seeds that missed. ✗ marks a missed trait (3 or more of 5).",
           "`sc:edge` sets beta and is not scored.", ""]
    for name in SECTIONS:
        sec = data["sections"][name]
        r = sec["targets"]["manuscript"]
        beta, first = r["beta"], r["by_hash_seed"]["0"]
        count = first["missed_seeds_of_5"]
        md += [f"### Currier {name}, beta {beta}", "", "| trait | target | " + " | ".join(NAMES[m] for m in MODELS) + " |",
               "|---|---|" + "---:|" * len(MODELS)]
        for k in count["copying"]:
            if k.startswith("s79:"): target = "{} to {}".format(*map(num, INT[name][k[4:]]))
            elif k == "S": target = "at least .25"
            else: target = num(r["target"][k])
            cells = [f"{num(values(sec, beta, m, k))} ({count[m][k]}/5{' ✗' if count[m][k] >= 3 else ''})" for m in MODELS]
            md.append(f"| `{k}` | {target} | " + " | ".join(cells) + " |")
        cells = [f"{num(values(sec, beta, m, 'sc:edge'))} (not scored)" for m in MODELS]
        md.append(f"| `sc:edge` | {num(r['edge_target'])} | " + " | ".join(cells) + " |")
        md += ["| **traits missed** | | " + " | ".join(f"**{r['M'][m]}**" for m in MODELS) + " |", "",
               "Fixed: " + (", ".join(f"`{k}`" for k in first["fixed"]) or "none") + ".",
               "Broken: " + (", ".join(f"`{k}`" for k in first["broken"]) or "none") + ".", ""]
    (OUT / "tables.md").write_text("\n".join(md))


def groups(step, data):
    """(label, {model: misses}, beta, reading) per bar group."""
    out = []
    for name in SECTIONS:
        for key, r in data["sections"][name]["targets"].items():
            label = f"Currier {name}" if step == "manuscript" else "{}: {} {}".format(name, *key.split(","))
            out.append((label, r["M"], r["beta"], r["reading"]))
    return out


def graph(step, data):
    bars = groups(step, data)
    top = 25
    x, y, w, h = 70, 106, 760, 230
    span = w / len(bars)
    bar = 46 if step == "manuscript" else 30
    svg = G.Svg(x + w + 50)
    what = "the manuscript" if step == "manuscript" else "planted targets"
    svg.text(16, 22, f"Traits missed against {what}", size=14, fill=G.INK, weight="bold")
    svg.text(16, 40, "Of 25 traits, those missed in 3 or more of seeds 11 to 15; fewer is better.", size=11)
    svg.text(16, 56, "Supported needs copying + junction at least 2 below copying only.", size=11)
    G.legend(svg, x + w, 78, [(NAMES[m], G.SERIES[i]) for i, m in enumerate(MODELS)])
    _, ymap = G.axes(svg, x, y, w, h, (0, 0), (0, top),
                     "Currier section" if step == "manuscript" else "section, target and seed",
                     "traits missed (of 25)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    print("| group | " + " | ".join(NAMES[m] for m in MODELS) + " | beta | reading |\n|---|---:|---:|---:|---|")
    for i, (label, misses, beta, reading) in enumerate(bars):
        left = x + span * i + (span - 2 * bar - 2) / 2
        for j, m in enumerate(MODELS):
            t = ymap(misses[m])
            svg.add(f'<rect x="{left + (bar + 2) * j:.1f}" y="{t:.1f}" width="{bar}" height="{y + h - t:.1f}" '
                    f'fill="{G.SERIES[j]}"><title>{G.esc(f"{label}, {NAMES[m]}: {misses[m]} of 25")}</title></rect>')
            svg.text(left + (bar + 2) * j + bar / 2, t - 4, str(misses[m]), size=11, fill=G.INK, anchor="middle",
                     tabular=True)
        mid = x + span * (i + .5)
        svg.text(mid, y + h + 15, label, size=10, anchor="middle")
        svg.text(mid, y + 14, f"{reading}, beta {beta}", size=10, fill=G.INK, anchor="middle", weight="bold")
        print(f"| {label} | " + " | ".join(str(misses[m]) for m in MODELS) + f" | {beta} | {reading} |")
    G.better_hint(svg, x, y, w, h, "right", "better", reverse=True)

    y2 = y + h + 110
    colors = {"A": G.SERIES[2], "B": G.SERIES[3]}
    shapes = {"A": "circle", "B": "square"}
    own = step == "manuscript"
    svg.text(16, y2 - 46, "Edge excess by junction strength", size=12, fill=G.INK, weight="bold")
    svg.text(16, y2 - 30, "Median of seeds 1 to 3, c 1." +
             (" Dashed: the manuscript section's own value. Ringed: the beta picked." if own else ""), size=11)
    G.legend(svg, x + w, y2 - 12, [(f"Currier {n}", colors[n]) for n in SECTIONS])
    hi = .1 * int(max(max(r["edge_by_beta"].values()) for n in SECTIONS
                      for r in data["sections"][n]["targets"].values()) * 10 + 1)
    xmap, ymap = G.axes(svg, x, y2, w, h, (0, 2.1), (0, hi), "junction step strength beta", "edge excess (bits)",
                        xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.2f}")
    print("\n| section | beta | edge excess |\n|---|---:|---:|")
    for name in SECTIONS:
        r = next(iter(data["sections"][name]["targets"].values()))
        pts = [(float(b), v) for b, v in r["edge_by_beta"].items()]
        if own: svg.add(f'<line x1="{x}" y1="{ymap(r["edge_target"]):.1f}" x2="{x + w}" y2="{ymap(r["edge_target"]):.1f}" '
                        f'stroke="{colors[name]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        for (a, va), (b, vb) in zip(pts, pts[1:]): svg.line(xmap(a), ymap(va), xmap(b), ymap(vb), colors[name], 2)
        for b, v in pts:
            G.marker(svg, shapes[name], xmap(b), ymap(v), colors[name], f"Currier {name}, beta {b:g}: {v:.3f}")
            print(f"| {name} | {b:g} | {v:.3f} |")
        if own:
            v = dict(pts)[r["beta"]]
            G.callout(svg, xmap(r["beta"]), ymap(v), f"{name}: beta {r['beta']:g}, {v:.3f} against {r['edge_target']:.3f}",
                      dx=30 if name == "A" else -40, dy=34 if name == "A" else -34)
    height = G.footnote(svg, ["copyjunction.py faf679ab", "ZL3b-n.txt"], G.host_specs(),
                        [], y2 + h + 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "misses.svg").write_text(svg.finish(height))


def main():
    step = sys.argv[1]
    data = json.loads((OUT / f"{step}.json").read_text())
    if step == "manuscript": tables(data)
    graph(step, data)


if __name__ == "__main__":
    main()
