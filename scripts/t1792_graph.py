"""Graph of held-out test traits missed by model and section, from results/t1792.
Usage: python3.14 -B -s scripts/t1792_graph.py gate|manuscript"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t1792"
MODELS = ("combined", "copying", "junction")
NAMES = {"combined": "copying + junction", "copying": "copying only", "junction": "junction only"}
SOURCES = ["scripts/copyjunction.py faf679ab", "ZL3b-n.txt"]
TARGETS = {"combined": "combined target", "copying": "copying-only target", "junction": "junction-only target"}


def groups(step):
    """(group label, {model: misses}, verdict) per bar group."""
    d = json.loads((OUT / f"{step}.json").read_text())
    out = []
    for sec in ("B", "A"):
        for label, r in d["sections"][sec]["targets"].items():
            name = f"Currier {sec}" if step == "manuscript" else f"{sec}, {TARGETS[label]}"
            out.append((name, r["M"], r["verdict"]))
    return out


def main():
    step = sys.argv[1]
    data = groups(step)
    x, y, w, h = 70, 80, 150 * len(data), 260
    svg = G.Svg(x + w + 50)
    title = ("Held-out Voynich traits missed" if step == "manuscript" else "Planted targets: held-out traits missed")
    svg.text(16, 22, title, size=14, fill=G.INK, weight="bold")
    sub = "13 test traits, missed in 3 or more of seeds 11 to 15; fewer is better"
    if step == "gate": sub += ". Gate (B): the combined target must read supported, the other two must not."
    svg.text(16, 40, sub, size=11)
    G.legend(svg, x + w, 62, [(NAMES[m], G.SERIES[i]) for i, m in enumerate(MODELS)])
    _, ymap = G.axes(svg, x, y, w, h, (0, 0), (0, 13), "Currier section" if step == "manuscript" else "section and target",
                     "test traits missed (of 13)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    print("| group | " + " | ".join(NAMES[m] for m in MODELS) + " | verdict |\n|---|---:|---:|---:|---|")
    for g, (name, misses, verdict) in enumerate(data):
        left = x + 150 * g + 24
        for i, m in enumerate(MODELS):
            top = ymap(misses[m])
            svg.add(f'<rect x="{left + 34 * i:.1f}" y="{top:.1f}" width="32" height="{y + h - top:.1f}" '
                    f'fill="{G.SERIES[i]}"><title>{G.esc(f"{name}, {NAMES[m]}: {misses[m]} of 13")}</title></rect>')
            svg.text(left + 34 * i + 16, top - 4, str(misses[m]), size=11, fill=G.INK, anchor="middle", tabular=True)
        svg.text(left + 50, y + h + 15, name, size=10, anchor="middle")
        svg.text(left + 50, y + 12, verdict, size=11, fill=G.INK, anchor="middle", weight="bold")
        print(f"| {name} | " + " | ".join(str(misses[m]) for m in MODELS) + f" | {verdict} |")
    G.better_hint(svg, x, y, w, h, "right", "better", reverse=True)
    height = G.footnote(svg, SOURCES, G.host_specs(), [], y + h + 24, "https://github.com/nmoinvaz/voynich-log")
    (OUT / f"{step}.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
