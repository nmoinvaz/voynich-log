"""T549 tables and graph from t549.json. Usage: t549_report.py OUTDIR (results/t549)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t549.json"))
runs, V, a, v = R["runs"], R["voynich_four"], R["chosen"]["a"], R["chosen"]["v"]
med = statistics.median
SETS = {"old": ("T535 saved", range(610, 615), 0, 0), "base": ("T535", range(700, 705), 0, 0),
        "verdict": ("T549", range(700, 705), a, v)}
T535 = json.load(open(out.parent / "t535/t535.json"))["runs"]
for s in range(610, 615):
    for L in "AB": runs[f"old|{L}|{s}|0|0"]["recovered"] = T535[f"full|{L}|{s}"]["recovered"]  # T535's own reader run
get = lambda arm, L: [runs[f"{arm}|{L}|{s}|{SETS[arm][2]}|{SETS[arm][3]}"] for s in SETS[arm][1]]
FOUR = (("echo", "Echo O/E, d = 0", ".2f"), ("peak", "Echo peak", "+.3f"), ("open", "Same opening O/E", ".2f"),
        ("mi_z", "Opening MI z", ".1f"), ("word", "Same word O/E", ".2f"))
md = ["## T549: the best cipher scribe on traits that never chose it, then with two glance habits", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T535's settings. "
      f"Habits fitted on B seeds 480-482: a = {a}, v = {v}. Plan: `plan.md`; controls: `controls.md`.", "",
      "### Fit on B, medians of seeds 480-482", "",
      "| a | v | Echo peak | Same opening | Same word | T448 missed | Failed conditions |", "|---:|---:|---:|---:|---:|---:|---|"]
md += [f"| {k.split('|')[0]} | {k.split('|')[1]} | {c['peak']:+.3f} | {c['open']:.2f} | {c['word']:.2f} | {c['misses']:g} | {', '.join(c['fails']) or 'none'} |"
       for k, c in R["cells"].items() if c]


def table(title, head, cell, voy):
    md.extend(["", f"### {title}"])
    for L in "BA":
        md.extend(["", f"Section {L}", "", "| Text | Seed | " + " | ".join(n for n, *_ in head) + " |",
                   "|---|---:|" + "---:|" * len(head), f"| Voynich {L} | - | " + " | ".join(voy(L, h) for h in head) + " |"])
        for arm, (name, seeds, *_) in SETS.items():
            xs = get(arm, L)
            md.extend(f"| {name} | {s} | " + " | ".join(cell(x, h, L) for h in head) + " |" for s, x in zip(seeds, xs))
            md.append(f"| **{name}** | median | " + " | ".join(cell(xs, h, L) for h in head) + " |")


def of(x, f, fmt): return format(med(map(f, x)) if isinstance(x, list) else f(x), fmt)


table("The line-above traits", [(n, k, f) for k, n, f in FOUR], lambda x, h, L: of(x, lambda y: y["four"][h[1]], h[2]),
      lambda L, h: format(V[L][h[1]], h[2]))

GATES = (("Reader", lambda y: y.get("recovered"), ".2%"), ("Split share", lambda y: y["split"], ".1%"),
         ("Edge MI excess", lambda y: y["gates"]["edge"], "+.3f"), ("Singletons", lambda y: y["gates"]["single"], ".1%"),
         ("H1 chars", lambda y: y["gates"]["h1c"], ".3f"), ("H1 glyphs", lambda y: y["gates"]["h1g"], ".3f"),
         ("h2 chars", lambda y: y["gates"]["h2c"], ".3f"), ("h2 glyphs", lambda y: y["gates"]["h2g"], ".3f"),
         ("T448 missed", lambda y: len(y["misses"]), "g"))


def gate(x, h, L):
    first = x[0] if isinstance(x, list) else x
    return "-" if h[1](first) is None else of(x, h[1], h[2])


table("Reader, split share, gates.py and T448 misses", GATES, gate,
      lambda L, h: "-" if h[0] in ("Reader", "T448 missed") else format(h[1](R["voynich"][L]), h[2]))

keys = list(R["voynich"]["B"]["t448"])
val = lambda t, k: t[k][0] if k == "drift" else t[k]
FMT = {"near": "+.1%", "oneedit": ".1%", "types": ",.0f", "reset": ".2f", "R": ".2f"}
heads = [(k, k, FMT.get(k, "+.3f")) for k in keys]


def trait(x, h, L):
    k = h[1]
    if isinstance(x, list): return f"{sum(k not in y['misses'] for y in x)}/5"
    return format(val(x["t448"], k), h[2]) + (" ✗" if k in x["misses"] else "")


table("The 12 T448 traits (✗ = missed; median rows give seeds matching)", heads, trait,
      lambda L, h: format(val(R["voynich"][L]["t448"], h[1]), h[2]))

md += ["", "### Habit use, verdict seeds", "", "| Section | Seed | Line starts redirected | of lines | Mid-line echoes | of words |", "|---|---:|---:|---:|---:|---:|"]
md += [f"| {L} | {s} | {h.get('avoided', 0):,} | {h['lines']:,} | {h.get('echoed', 0):,} | {h['words']:,} |"
       for L in "BA" for s, x in zip(SETS["verdict"][1], get("verdict", L)) for h in [x["habits"]]]
md += ["", "## Verdict", ""]
for L in "BA":
    m = R["medians"][L]
    md.append(f"- {L}: echo peak {m['peak']:+.3f} (band +.028 to +.088), same opening {m['open']:.2f} against {V[L]['open']:.2f}, "
              f"same word {m['word']:.2f} against {V[L]['word']:.2f}, T448 misses {m['misses']:g}. Failed: {', '.join(m['fails']) or 'none'}.")
md += [f"- Lowest recovery over the verdict texts: {min(x['recovered'] for L in 'AB' for x in get('verdict', L)):.2%}.",
       f"- Verdict: **{R['verdict']}**"]
md += ["", "## Reading (exploratory, decides nothing)", "",
       "- T535 has no line-above behavior: same opening 0.94-1.11, opening MI z near 0, on all 20 saved and fresh texts.",
       "- Same word twice already fails in T535 (B 0.66, A 0.65 against 0.89 and 0.94), on every fit cell and verdict seed. Neither habit aims at it.",
       "- One a cannot serve both sections: 0.4 gives 0.80 in B and 0.75 in A, against 0.77 and 0.48. It is also the top of the grid.",
       "- The habit moves the same-opening rate but not the tie: MI z 2.5 and 1.8 against 11.6 and 15.3. Avoiding one glyph is only part of the Voynich's line-opening link.",
       "- The echo passes on weak evidence. T535 without habits reads +0.020 (B) and +0.002 (A) on the same seeds, seeds spread from -0.013 to +0.084, and O/E at d = 0 is 1.05 and 1.07 against 1.11 and 1.07.",
       "- T448 misses, reader accuracy, split share and gates.py are unchanged by the habits.",
       "- Saved texts' reader values are T535's own.", "",
       "The screen counts only the two scored cells and keeps every pairing before them, so the numbers are those of the full screen "
       "(checked bit for bit on saved T535 B seed 610). The run was stopped and resumed for this change.",
       "", "Graph: `t549.svg`."]
(out / "t549.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

SERIES = (("Voynich", dg.SERIES[0], "circle"), ("T535, seeds 700-704", dg.SERIES[-1], "square"),
          (f"T549 (a {a}, v {v}), seeds 700-704", dg.SERIES[1], "triangle"))
PANELS = (("peak", "Vertical echo: peak", "echo peak (O/E excess)", "rule band +.028 to +.088"),
          ("open", "Same opening glyph as the line above", "O/E", "rule band: Voynich ± .10"),
          ("mi_z", "Line opening tied to the opening above", "MI z", "reported, not in the rule"),
          ("word", "Same word twice in a row", "O/E", "rule band: Voynich ± .15"))
W, H = 330, 220
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Four line-above traits that never chose the model",
           "Circles are the Voynich, squares and triangles are seeds. Shaded: what the rule accepts.")
dg.legend(svg, 884, 24, [(n, c) for n, c, _ in SERIES])
for n, (k, title, ylab, sub) in enumerate(PANELS):
    x, y = 80 + (n % 2) * 440, 110 + (n // 2) * 320
    dg.caption(svg, x - 50, y - 36, title, sub)
    pts = [val_ for L in "AB" for val_ in [V[L][k]] + [r["four"][k] for arm in ("base", "verdict") for r in get(arm, L)]]
    if k == "peak": pts += [.028, .088]
    if k == "open": pts += [V[L]["open"] + s * .1 for L in "AB" for s in (-1, 1)]
    if k == "word": pts += [V[L]["word"] + s * .15 for L in "AB" for s in (-1, 1)]
    pad = (max(pts) - min(pts)) * .08
    X, Y = dg.axes(svg, x, y, W, H, (-.5, 1.5), (min(pts) - pad, max(pts) + pad), "Currier section", ylab,
                   xfmt=lambda t: {0: "A", 1: "B"}.get(t, ""), yfmt=lambda t: f"{t:g}")
    for i, L in enumerate("AB"):
        band = (.028, .088) if k == "peak" else (V[L]["open"] - .1, V[L]["open"] + .1) if k == "open" else \
               (V[L]["word"] - .15, V[L]["word"] + .15) if k == "word" else None
        if band:
            svg.add(f'<rect x="{X(i - .35):.1f}" y="{Y(band[1]):.1f}" width="{X(i + .35) - X(i - .35):.1f}" '
                    f'height="{Y(band[0]) - Y(band[1]):.1f}" fill="{dg.SERIES[0]}" opacity="0.12"/>')
        dg.marker(svg, "circle", X(i - .22), Y(V[L][k]), SERIES[0][1], f"Voynich {L}: {V[L][k]:.3f}")
        for j, arm in ((1, "base"), (2, "verdict")):
            for s, r in enumerate(get(arm, L)):
                dg.marker(svg, SERIES[j][2], X(i - .22 + .2 * j + (s - 2) * .025), Y(r["four"][k]), SERIES[j][1],
                          f"{SERIES[j][0]}, {L}: {r['four'][k]:.3f}")
    if k == "open": dg.callout(svg, X(-.22), Y(V["A"]["open"]), "A avoids far more than B", dx=60, dy=30)
height = dg.footnote(svg, ["scripts/t549_glance_habits.py, t549_report.py", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["a and v fitted on B seeds 480-482; A held out"], 110 + 320 + H + 50, "github.com/nmoinvaz/voynich-log")
(out / "t549.svg").write_text(svg.finish(height))
