"""T591 tables and graph. Usage: t591_report.py results/t591 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
load = lambda p: json.loads(p.read_text())
T, runs = load(out / "t591.json"), load(out / "runs.json")
voy, A = T["voynich"], T["arms"]
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
T448.mx.setup(argv[2], argv[4])
sys.argv = argv

med, SEEDS = statistics.median, range(960, 965)
ARMS = {"asis": "T581 as is (beta3, r2)", "beta3_rgamma2": "keep beta3, r to gamma2",
        "gamma2_r2": "keep gamma2, r2", "registered": "keep gamma2, r to gamma2 (registered)"}
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
xs = lambda a, L: [runs[f"{a}_{L}_seed{s}"] for s in SEEDS if "undecodable" not in runs[f"{a}_{L}_seed{s}"]]

md = ["## T591: four tables, gamma2 kept in place of beta3 and named after r", "",
      "T581's scribe at x .5, p_h .025, no fitting. Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds 960-964; the reader is the lowest.", "",
      f"Verdict: **{T['verdict']}**.", "",
      "### Coupling and vocabulary", "",
      "| Text | Edge excess | Edge MI | R | Edge in band | R in band | Types per 10k | Singletons | Length CV | Split share | Misses |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for L in "BA":
    v = voy[L]
    md.append(f"| Voynich {L} | {v['gates']['edge']:+.3f} | {v['t448']['edge']:+.3f} | {v['t448']['R']:.3f} | - | - | "
              f"{v['t448']['types']:,.0f} | {v['gates']['single']:.1%} | {v['t448']['CV']:.3f} | {v['split']:.1%} | - |")
for L in "BA":
    for a, name in ARMS.items():
        c = A[f"{a}|{L}"]
        md.append(f"| {L}, {name} | {c['edge_excess']:+.3f} | {c['edge_mi']:+.3f} | {c['R']:.3f} | {c['edge_in']}/{c['n']} | "
                  f"{c['R_in']}/{c['n']} | {c['types']:,.0f} | {c['singletons']:.1%} | {c['CV']:.3f} | {c['split']:.1%} | {c['misses']:g} |")

md += ["", "### Other measures", "", "| Text | h2 chars | h2 glyphs | Near-repeat excess | Reader, lowest |", "|---|---:|---:|---:|---:|"]
for L in "BA":
    v = voy[L]
    md.append(f"| Voynich {L} | {v['gates']['h2c']:.3f} | {v['gates']['h2g']:.3f} | {v['near']:+.1%} | - |")
for L in "BA":
    for a, name in ARMS.items():
        c = A[f"{a}|{L}"]
        md.append(f"| {L}, {name} | {c['h2c']:.3f} | {c['h2g']:.3f} | {c['near']:+.1%} | {c['reader']:.2%} |")

md += ["", "### The 12 T448 traits", "", "| Text | " + " | ".join(t[1] for t in TRAITS) + " |", "|---|" + "---:|" * len(TRAITS)]
md += [f"| Voynich {L} | " + " | ".join(f.format(trait(k)(voy[L])) for k, _, f in TRAITS) + " |" for L in "BA"]
md += [f"| {L}, {name} | " + " | ".join(f.format(med(map(trait(k), xs(a, L)))) for k, _, f in TRAITS) + " |"
       for L in "BA" for a, name in ARMS.items()]

md += ["", "### Traits missed, per seed", "", "| Text | Seeds 960 to 964 |", "|---|---|"]
md += [f"| {L}, {name} | " + "; ".join(", ".join(T["misses"][f"{a}_{L}_seed{s}"] or ["none"]) for s in SEEDS) + " |"
       for L in "BA" for a, name in ARMS.items()]

md += ["", "### Verdict checks, registered arm", "",
       "| Section | Edge in band | R in band | Types | Singletons | Split share | Median misses | Held | Failed |",
       "|---|---:|---:|---:|---:|---:|---:|---|---|"]
for L in "BA":
    c, v, h = A[f"registered|{L}"], voy[L], T["holds"][L]
    md.append(f"| {L} | {c['edge_in']}/5 | {c['R_in']}/5 | {c['types']:,.0f} ({c['types'] / v['t448']['types'] - 1:+.1%}) | "
              f"{c['singletons']:.1%} ({c['singletons'] / v['gates']['single'] - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / v['split'] - 1:+.1%}) | {c['misses']:g} | "
              + ", ".join(k for k, ok in h.items() if ok and k != "all_seeds") + " | "
              + (", ".join(k for k, ok in h.items() if not ok) or "none") + " |")
md += ["", f"Refuting tests: A's edge trait missed on {T['a_edge_missed']}/5 seeds (limit: 4 or more refutes); "
       f"B median types off by {T['b_types_off']:.1%} (over 25% refutes)."]
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t591.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

COLOR = {"asis": dg.SERIES[-1], "beta3_rgamma2": dg.SERIES[1], "gamma2_r2": dg.SERIES[3], "registered": dg.SERIES[0]}
SHAPE, VOY = {"B": "circle", "A": "square"}, dg.SERIES[2]
pts = [(f"{ARMS[a]}, {L}", COLOR[a], SHAPE[L], A[f"{a}|{L}"]["edge_excess"], A[f"{a}|{L}"]["types"]) for a in ARMS for L in "BA"]
pts += [(f"Voynich {L}", VOY, SHAPE[L], voy[L]["gates"]["edge"], voy[L]["t448"]["types"]) for L in "BA"]
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Edge excess and word types per arm", "Medians over seeds 960-964. Closer to the Voynich of the same shape is better.")
dg.legend(svg, 844, 62, [("T581 as is", COLOR["asis"]), ("beta3, r to gamma2", COLOR["beta3_rgamma2"]),
                         ("gamma2, r2", COLOR["gamma2_r2"]), ("gamma2, r to gamma2", COLOR["registered"]), ("Voynich", VOY)])
svg.text(16, 82, "circle: section B; square: section A", size=11, fill=dg.INK_SOFT)
xl = (min(p[3] for p in pts) - .03, max(p[3] for p in pts) + .03)
yl = (min(p[4] for p in pts) - 150, max(p[4] for p in pts) + 150)
PX, PY = dg.axes(svg, 70, 100, 760, 380, xl, yl, "edge excess (bits)", "word types per 10k tokens",
                 xfmt=lambda v: f"{v:+.2f}", yfmt=lambda v: f"{v:,.0f}")
for n, c, shape, a, b in pts:
    dg.marker(svg, shape, PX(a), PY(b), c, f"{n}: edge {a:+.3f}, types {b:,.0f}")
for L, dx, dy in (("B", 26, 30), ("A", -30, 30)):
    dg.callout(svg, PX(voy[L]["gates"]["edge"]), PY(voy[L]["t448"]["types"]), f"Voynich {L}", dx=dx, dy=dy)
for L, dx, dy in (("B", 30, -30), ("A", -30, -30)):
    c = A[f"registered|{L}"]
    dg.callout(svg, PX(c["edge_excess"]), PY(c["types"]), f"registered {L}", dx=dx, dy=dy)
height = dg.footnote(svg, ["scripts/t591_keep_gamma2.py on T581", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["arms chosen after earlier runs"], 530, "github.com/nmoinvaz/voynich-log")
(out / "t591.svg").write_text(svg.finish(height))
