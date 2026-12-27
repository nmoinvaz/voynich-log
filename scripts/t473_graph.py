"""T473 best non-Arabic share per merge configuration and layout, against T538's best. Usage: t473_graph.py RESULTS"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
load = lambda n: [json.loads(l) for l in (RES / n).read_text().splitlines()]
ctl, vo = load("control1.jsonl"), load("voynich1.jsonl")
CFGS, LAYOUTS = ["all4", "kt", "lr", "chsh", "ao"], [("A", D.SERIES[0], "circle"), ("B", D.SERIES[1], "square")]
NAMES = {"all4": "all four", "kt": "k/t", "lr": "l/r", "chsh": "ch/sh", "ao": "a/o"}
T538_BEST, BAR = .099, .5
W, H, X0, Y0 = 640, 300, 70, 96
svg = D.Svg(780)
D.caption(svg, 16, 24, "Best language share after merging free-variant glyph pairs",
          "Voynich gain over its control's gain, best non-Arabic language per layout. Candidate at .5 with a .2 lead; higher is closer to a reading.")
X, Y = D.axes(svg, X0, Y0, W, H, (-.5, len(CFGS) - .5), (0, .6), "merged pairs", "share of control gain",
              xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
for v, label in ((BAR, "candidate bar .5"), (T538_BEST, "T538 best, layout B: .099")):
    svg.line(X0, Y(v), X0 + W, Y(v), D.INK, 1.5); svg.text(X0 + W - 4, Y(v) - 7, label, size=10, anchor="end")
print("config | solvable | layout | best language | share")
for i, cfg in enumerate(CFGS):
    cc = {r["lang"]: r for r in ctl if r["cfg"] == cfg}; nsolv = sum(r["acc"] >= .6 for r in cc.values())
    for j, (lay, color, shape) in enumerate(LAYOUTS):
        rs = [(r["gain"] / max(cc[r["lang"]]["gain"], 1e-9), r["lang"]) for r in vo if r["cfg"] == cfg and r["layout"] == lay and r["lang"] != "Arabic"]
        share, lang = max(rs)
        D.marker(svg, shape, X(i) + (j - .5) * 22, Y(share), color, f"{NAMES[cfg]}, layout {lay}: {lang} {share:.3f}")
        print(cfg, nsolv, lay, lang, f"{share:.3f}", sep=" | ")
    svg.text(X(i), Y0 + H + 14, NAMES[cfg], size=11, fill=D.INK, anchor="middle")
    svg.text(X(i), Y0 + H + 50, f"{nsolv} of 16 solvable" + (", undecided" if nsolv < 8 else ""), size=10, anchor="middle")
D.legend(svg, X0 + W, 76, [(f"layout {lay}", color) for lay, color, _ in LAYOUTS])
D.better_hint(svg, X0, Y0, W, H, "right")
height = D.footnote(svg, ["scripts/t473_run.py, solver commit 73d38a1cb (rows in results/t473)", "128 restarts x 1,000,000 moves, order 5, mdl segmenter"],
                    D.host_specs(), [], Y0 + H + 80, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t473.svg").write_text(svg.finish(height))
