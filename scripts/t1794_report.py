"""Tables and graph from results/t1794. Writes tables.md and misses.svg.
Usage: python3.14 -B -s scripts/t1794_report.py gate|manuscript"""
import json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as G  # noqa: E402

OUT = HERE.parent / "results/t1794"
INT = json.loads((Path.home() / "Source/voynich-research/research/2026-12-19-fabrication/INTERVALLES2.json").read_text())
MODELS = ("copying", "combined", "junction")
NAMES = {"copying": "copying only", "combined": "copying + junction", "junction": "junction only"}
CELLS = {"copying": "0,1", "combined": "2,1", "junction": "2,0"}
SECTIONS = ("A", "B")


def num(v):
    if v is None: return "-"
    if isinstance(v, list): return f"{v[0]:+.3f}, p {v[1]:.3f}"
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:.4g}"


def median(values):
    if any(v is None for v in values): return None
    if isinstance(values[0], list): return [statistics.median(v[i] for v in values) for i in range(2)]
    return statistics.median(values)


def values(section, model, k):
    return median([section["texts"][f"{CELLS[model]},{s}"]["traits"][k] for s in range(11, 16)])


def tables(data):
    """Every trait's value and match for each model and section, against the manuscript."""
    md = ["# T1794: traits against the manuscript", "",
          "Each cell is the median of seeds 11 to 15, then the seeds that missed. ✗ marks a missed trait (3 or more of 5).", ""]
    for name in SECTIONS:
        sec = data["sections"][name]
        r = sec["targets"]["manuscript"]
        count = r["by_hash_seed"]["0"]["missed_seeds_of_5"]
        md += [f"## Currier {name}", "", "| trait | target | " + " | ".join(NAMES[m] for m in MODELS) + " |",
               "|---|---|" + "---:|" * len(MODELS)]
        for k in count["copying"]:
            if k.startswith("s79:"): target = "{} to {}".format(*map(num, INT[name][k[4:]]))
            elif k == "S": target = "at least .25"
            else: target = num(r["target"][k])
            cells = [f"{num(values(sec, m, k))} ({count[m][k]}/5{' ✗' if count[m][k] >= 3 else ''})" for m in MODELS]
            md.append(f"| `{k}` | {target} | " + " | ".join(cells) + " |")
        md += ["| **traits missed** | | " + " | ".join(f"**{r['M'][m]}**" for m in MODELS) + " |", ""]
    (OUT / "tables.md").write_text("\n".join(md))


def groups(step, data):
    """(label, {model: misses}, reading) per bar group."""
    out = []
    for name in SECTIONS:
        for key, r in data["sections"][name]["targets"].items():
            label = f"Currier {name}" if step == "manuscript" else "{}: {} {}".format(name, *key.split(","))
            out.append((label, r["M"], r["reading"]))
    return out


def graph(step, data):
    bars = groups(step, data)
    span, bar = (220, 46) if step == "manuscript" else (118, 30)
    top = 25
    x, y, w, h = 70, 100, max(span * len(bars), 700), 260
    span = w / len(bars)
    svg = G.Svg(x + w + 50)
    what = "the manuscript" if step == "manuscript" else "planted targets"
    svg.text(16, 22, f"Traits missed against {what}", size=14, fill=G.INK, weight="bold")
    svg.text(16, 40, "Of 26 traits, those missed in 3 or more of seeds 11 to 15; fewer is better.", size=11)
    svg.text(16, 56, "Supported needs copying + junction at least 2 below copying only.", size=11)
    G.legend(svg, x + w, 78, [(NAMES[m], G.SERIES[i]) for i, m in enumerate(MODELS)])
    _, ymap = G.axes(svg, x, y, w, h, (0, 0), (0, top),
                     "Currier section" if step == "manuscript" else "section, target and seed",
                     "traits missed (of 26)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    print("| group | " + " | ".join(NAMES[m] for m in MODELS) + " | reading |\n|---|---:|---:|---:|---|")
    for i, (label, misses, reading) in enumerate(bars):
        left = x + span * i + (span - 3 * bar - 4) / 2
        for j, m in enumerate(MODELS):
            t = ymap(misses[m])
            svg.add(f'<rect x="{left + (bar + 2) * j:.1f}" y="{t:.1f}" width="{bar}" height="{y + h - t:.1f}" '
                    f'fill="{G.SERIES[j]}"><title>{G.esc(f"{label}, {NAMES[m]}: {misses[m]} of 26")}</title></rect>')
            svg.text(left + (bar + 2) * j + bar / 2, t - 4, str(misses[m]), size=11, fill=G.INK, anchor="middle",
                     tabular=True)
        mid = x + span * (i + .5)
        svg.text(mid, y + h + 15, label, size=10, anchor="middle")
        svg.text(mid, y + 14, reading, size=11, fill=G.INK, anchor="middle", weight="bold")
        print(f"| {label} | " + " | ".join(str(misses[m]) for m in MODELS) + f" | {reading} |")
    G.better_hint(svg, x, y, w, h, "right", "better", reverse=True)
    height = G.footnote(svg, ["copyjunction.py faf679ab", "ZL3b-n.txt"], G.host_specs(),
                        [], y + h + 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "misses.svg").write_text(svg.finish(height))


def main():
    step = sys.argv[1]
    data = json.loads((OUT / f"{step}.json").read_text())
    if step == "manuscript": tables(data)
    graph(step, data)


if __name__ == "__main__":
    main()
