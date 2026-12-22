"""T458: classifier table, exploratory separation and the graph from the saved scores.
Usage: t458_report.py RESULTSDIR"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); load = lambda n: json.loads((out / n).read_text())
C, S, V, G = load("classifier_controls.json"), load("classifier_selfcite.json"), load("classifier_voynich.json"), load("signatures.json")
part = lambda d, n, k: [p for a, p in d.items() if a.startswith(f"{n}|{k}")]
auc = lambda a, b: float(np.mean([[(x < y) + .5 * (x == y) for y in b] for x in a]))
seeds, voy = [n for n in S["P"] if "|" not in n], [n for n in V["P"] if "|" not in n]

T = ["| Text | P, whole text | P blocks of 2,000 words: n, median [range] | Blocks called gibberish | W runs of 200 words: n, median | Runs called gibberish |",
     "|---|---:|---|---:|---|---:|"]


def row(label, whole, b, w):
    share = lambda x: f"{np.mean(np.array(x) < .5):.0%}"
    T.append(f"| {label} | {whole} | {len(b)}, {np.median(b):.3f} [{min(b):.3f}, {max(b):.3f}] | {share(b)} | {len(w)}, {np.median(w):.3f} | {share(w)} |")


p = [S["P"][n] for n in seeds]
sb, sw = [x for n in seeds for x in part(S["P"], n, "block")], [x for n in seeds for x in part(S["W"], n, "run")]
row("Self-citation, 10 seeds, median [range]", f"{np.median(p):.3f} [{min(p):.3f}, {max(p):.3f}]", sb, sw)
for n in sorted(voy): row(n, f"{V['P'][n]:.3f}", part(V["P"], n, "block"), part(V["W"], n, "run"))
T += ["", "Chance that a manuscript block scores closer to gibberish than a self-citation block (.5 = no separation), exploratory:", "",
      "| | P blocks | W runs |", "|---|---:|---:|"]
for n in ("Voynich A", "Voynich B"): T.append(f"| {n} | {auc(part(V['P'], n, 'block'), sb):.2f} | {auc(part(V['W'], n, 'run'), sw):.2f} |")
by = defaultdict(list)
for k, x in C["C4"]["cuts"].items(): by[min(int(k.split(" of ")[1].split()[0]) // 100, 4)].append(x >= .5)
T += ["", "C4 by length of the cut, meaningful texts still called meaningful:", "", "| Words in the document | Cuts | Called meaningful |", "|---|---:|---:|"]
for k, v in sorted(by.items()): T.append(f"| {'under 100' if k == 0 else f'{k}00-{k}99' if k < 4 else '400 or more'} | {len(v)} | {np.mean(v):.0%} |")
(out / "classifier.md").write_text("\n".join(T) + "\n"); print("\n".join(T))

svg = D.Svg(900); x, w = 250, 600
D.caption(svg, 16, 24, "Classifier: share of 10,000 trees that vote \"meaningful\", 200-word measures",
          "Left of the line = called gibberish. Training texts are scored with their language or writer held out.")
rows = [("volunteers' gibberish (38)", [q for n, q in C["heldout_mine"].items() if n.startswith("Gib")], D.SERIES[3]),
        ("meaningful texts (58)", [q for n, q in C["heldout_mine"].items() if not n.startswith("Gib")], D.SERIES[2]),
        ("the same, cut to gibberish length", list(C["C4"]["cuts"].values()), D.SERIES[2]),
        ("self-citation, 2,000-word blocks", sb, D.SERIES[1]),
        ("Voynich A, 2,000-word blocks", part(V["P"], "Voynich A", "block"), D.SERIES[0]),
        ("Voynich B, 2,000-word blocks", part(V["P"], "Voynich B", "block"), D.SERIES[0])]
y, h = 62, 34 * len(rows)
X, _ = D.axes(svg, x, y, w, h, (0, 1), (0, 0), "share of votes for \"meaningful\"", "text", xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
svg.line(X(.5), y, X(.5), y + h, D.INK, 1.5); rnd = np.random.default_rng(458)
for i, (name, vals, color) in enumerate(rows):
    cy = y + 34 * (i + .5); svg.text(x - 32, cy + 4, name, size=11, fill=D.INK, anchor="end")
    for v in vals: svg.add(f'<circle cx="{X(v):.1f}" cy="{cy + rnd.uniform(-8, 8):.1f}" r="3" fill="{color}" opacity="0.55"/>')
    m = float(np.median(vals)); svg.add(f'<rect x="{X(m) - 1.5:.1f}" y="{cy - 13:.1f}" width="3" height="26" fill="{D.INK}"><title>median {m:.3f}</title></rect>')
    print(f"{name}: median {m:.3f}, called gibberish {np.mean(np.array(vals) < .5):.0%}")

y2, h2, pw = y + h + 104, 220, 330
D.caption(svg, 16, y2 - 40, "Signatures 1 and 3 at 1,000 words, against each dialect",
          "Shaded box = passes both checks. Self-citation shows its 10 seeds, the Voynich shows each half of the leaves.")
for k, L in enumerate("AB"):
    px = 80 + k * (pw + 110); X, Y = D.axes(svg, px, y2 + 18, pw, h2, (10, 90), (0, 1.4), "end-type to start-type boundaries (%)", "information (bits)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.1f}")
    svg.text(px, y2 + 10, f"Currier {L} reference", size=11, fill=D.INK); r = G["refs"][L]["1000"]
    a, b, c, d = max(r["es"] - 15, 50), min(r["es"] + 15, 98), max(.1, r["mi"] / 2), r["mi"] * 2
    svg.add(f'<rect x="{X(a):.1f}" y="{Y(d):.1f}" width="{X(b) - X(a):.1f}" height="{Y(c) - Y(d):.1f}" fill="{D.INK_SOFT}" opacity="0.14"/>')
    for key, v in G["languages"].items():
        if key.endswith("|" + L): m = v["1000"]; D.marker(svg, "square", X(m["es"]), Y(m["mi"]), D.SERIES[2], f"{key}: {m['es']:.1f}%, {m['mi']:.3f} bits")
    for key, v in G["selfcite"].items():
        if key.endswith("|" + L): m = v["1000"]; D.marker(svg, "circle", X(m["es"]), Y(m["mi"]), D.SERIES[1], f"seed {key}: {m['es']:.1f}%, {m['mi']:.3f} bits")
    m = G["shuffled"][L]["1000"]; D.marker(svg, "triangle", X(m["es"]), Y(m["mi"]), D.SERIES[3], f"words shuffled in lines: {m['es']:.1f}%, {m['mi']:.3f} bits")
    for key, m in G["voynich"].items():
        if key.startswith(f"{L}|1000|"): D.marker(svg, "diamond", X(m["es"]), Y(m["mi"]), D.SERIES[0], f"{key}: {m['es']:.1f}%, {m['mi']:.3f} bits")
D.legend(svg, 880, y2 - 38, [("Voynich", D.SERIES[0]), ("self-citation", D.SERIES[1]), ("language", D.SERIES[2]), ("Voynich, shuffled", D.SERIES[3])])
height = D.footnote(svg, ["scripts/t458_classifier.py, t458_signatures.py", "ZL3b, RF1b-e", "Gaskell & Bowern 2022 samples", "Bibles"], "", [], y2 + 18 + h2 + 44)
(out / "t458.svg").write_text(svg.finish(height))
