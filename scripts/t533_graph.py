"""Seeds missing each T448 trait, by section: T509's setting, T530, T525 card and T533.
Usage: t533_graph.py REPO BIBLES WORK DL OUTDIR (results/t533)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); RES = out.parent
load = lambda p: json.loads((RES / p).read_text())
res, t530, t525 = load("t533/t533.json"), load("t530/t530.json"), load("t525/t525.json")
unmatched = lambda x: [k for k in T448.KEYS if not x["match"][k]]
h = res["chosen"]
ARMS = [("T533: edge-keeping revisions + card habit", D.SERIES[0], lambda L: [res["verdict_runs"][f"{L}|{h}|{s}"]["misses"] for s in range(600, 605)]),
        ("T530: edge-keeping revisions", D.SERIES[1], lambda L: [unmatched(t530["runs"][f"t530|{L}|{s}"]) for s in range(590, 595)]),
        ("T525: card habit, h .5", D.SERIES[2], lambda L: [t525["verdict_runs"][f"card|{L}|0.5|{s}"]["misses"] for s in range(560, 565)]),
        ("T509 (B) / T489 (A) setting alone", D.SERIES[-1], lambda L: [unmatched(t530["runs"][f"r0|{L}|{s}"]) for s in range(590, 595)])]
ROW, BAR, W, Y0 = 46, 9, 330, 132
H = ROW * len(T448.KEYS)
svg = D.Svg(980)
D.caption(svg, 16, 24, "Which T448 traits each cipher model misses, of five seeds",
          "Bar = seeds that miss the trait; none drawn = all five match. Shorter is better.")
for i, (label, color, _) in enumerate(ARMS):
    x, y = 16 + 320 * (i % 2), 62 + 20 * (i // 2)
    D.segment(svg, x, x + 14, y - 9, 10, color, label); svg.text(x + 20, y, label, size=11, fill=D.INK)
print("section | trait | " + " | ".join(a[0] for a in ARMS))
for p, L in enumerate("BA"):
    x0 = 205 + p * (W + 80)
    X, _ = D.axes(svg, x0, Y0, W, H, (0, 5), (0, 1), f"section {L}: seeds missing the trait (of 5)", "\u200b",
                  xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    runs = [get(L) for _, _, get in ARMS]
    for j, k in enumerate(T448.KEYS):
        top = Y0 + ROW * j
        if j: svg.line(x0, top, x0 + W, top, D.GRID)
        if not p: svg.text(x0 - 8, top + ROW / 2 + 4, SC.LABEL[k], size=11, fill=D.INK, anchor="end")
        counts = [sum(k in m for m in r) for r in runs]
        for i, ((label, color, _), n) in enumerate(zip(ARMS, counts)):
            if n: D.segment(svg, x0, X(n), top + 5 + i * BAR, BAR - 1, color, f"{label}, section {L}, {SC.LABEL[k]}: {n} of 5 seeds miss")
        print(L, SC.LABEL[k], *counts, sep=" | ")
    D.better_arrow(svg, x0 + W, Y0 - 10, x0 + W - 70, Y0 - 10, "better")
    if not p: svg.text(x0 - 8, Y0 - 8, "T448 trait", size=11, fill=D.INK, anchor="end")
height = D.footnote(svg, ["scripts/t533_edge_card.py; results/t530, t525", "Latin Bible, first 60,000 words; seeds differ between models"],
                    D.host_specs(), [], Y0 + H + 75, repo_url="github.com/nmoinvaz/voynich-log")
(out / "t533.svg").write_text(svg.finish(height))
