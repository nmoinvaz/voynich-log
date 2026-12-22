"""Heat map of the T515 scan, Currier A layout. Usage: t515_graph.py results/t515/t515.json OUT.svg"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import SERIES, INK, INK_SOFT, Svg, caption, footnote, host_specs  # noqa: E402

d = json.load(open(sys.argv[1])); C, V, line, best = d["cells"], d["voynich"]["A"], d["line"], d["best"]
S = [i / 8 for i in range(17)]; FS = [round(.03 * i, 2) for i in range(9)]
CW, CH, X, Y, W = 62, 24, 96, 112, 700
at = lambda s, f: C[f"A|{s}|{f}"]
top = max(at(s, f)["split"] for s in S for f in FS)
svg = Svg(W)
svg.text(16, 24, "T515: split share of the fused cipher on Currier A's layout", size=15, fill=INK, weight="bold")
caption(svg, 16, 46, f"Voynich A {V['split']:.1%}; line at 75% of it, {line:.1%}. Readable cells at the line or above: {len(d['reach'])}",
        "one-off words that split into two common words, mean of seeds 520 and 521; darker = higher; orange outline = at the line; × = reader under 99%")
svg.text(X + CW * len(FS) / 2, Y - 22, "f, share of word pairs run together", size=11, fill=INK, anchor="middle")
for j, f in enumerate(FS):
    svg.text(X + (j + .5) * CW, Y - 6, f"{f:.2f}", size=10, anchor="middle", tabular=True)
svg.text(16, Y - 6, "s, deck exponent", size=11, fill=INK)
for i, s in enumerate(S):
    y = Y + i * CH
    svg.text(X - 10, y + CH / 2 + 4, f"{s:g}", size=10, anchor="end", tabular=True)
    for j, f in enumerate(FS):
        c = at(s, f); x = X + j * CW; ok = c["read"] >= .99
        mark = ([s, f] == best)
        edge = f'stroke="{INK}" stroke-width="2"' if mark else (f'stroke="{SERIES[1]}" stroke-width="1.5"' if c["split"] >= line else "")
        tip = (f"s {s:g}, f {f:.2f}: split share {c['split']:.1%} (seeds {c['seeds'][0]:.1%}, {c['seeds'][1]:.1%}), "
               f"reader {c['read']:.2%}, singletons {c['single']:.1%}")
        svg.add(f'<g><title>{tip}</title><rect x="{x + 1}" y="{y + 1}" width="{CW - 2}" height="{CH - 2}" rx="3" '
                f'fill="{SERIES[0]}" fill-opacity="{.05 + .5 * c["split"] / top:.2f}" {edge}/>')
        svg.text(x + CW / 2, y + CH / 2 + 4, f"{c['split']:.1%}" + ("" if ok else " ×"), size=10,
                 fill=INK if ok else INK_SOFT, anchor="middle", tabular=True, weight="bold" if mark else "normal")
        svg.add("</g>")
y = Y + len(S) * CH + 22
svg.text(16, y, f"Ringed: highest readable cell, s {best[0]:g}, f {best[1]:.2f}, {at(*best)['split']:.1%} "
         f"({(at(*best)['split'] - V['split']) / V['split']:+.1%} against Voynich A).", size=11, fill=INK)
h = footnote(svg, ["scripts/t515_split_scan.py", "r2, q .50, m .25", "plaintext: Latin Bible"], host_specs(), [], y + 4,
             "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[2]).write_text(svg.finish(h))
print("| s | " + " | ".join(f"f {f:.2f}" for f in FS) + " |")
for s in S:
    print(f"| {s:g} | " + " | ".join(f"{at(s, f)['split']:.1%}" for f in FS) + " |")
