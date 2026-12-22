"""T564 report and graph from t564.json. Usage: t564_report.py REPO BIBLES WORK DL OUTDIR (results/t564)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t564.json")); V = R["voynich"]
SEEDS = range(790, 795)
ARMS = {"base": "T535 as is", "h0": "h 0 (no card habit)", "f0": "f 0 (no run-together)", "s0": "deck s 0",
        "s3": "deck s 3", "q1": "q 1.0 (chart always)", "r0": "r 0 (no revisions)"}
FACTORS = {"card habit h": ("h0",), "run-together f": ("f0",), "deck s": ("s0", "s3"), "chart q": ("q1",), "revisions r": ("r0",)}
run = lambda a, L, s: R["runs"][f"{a}|{L}|{s}"]
ok = lambda a, L, s: "gates" in run(a, L, s)
h2 = lambda a, L, s, k="h2c": run(a, L, s)["gates"][k]
change = lambda a, L, s, k="h2c": h2(a, L, s, k) - h2("base", L, s, k)
closed = lambda a, L, s: -change(a, L, s) / (h2("base", L, s) - V[L]["gates"]["h2c"])
med = lambda xs: statistics.median(xs)
have = {(a, L): [s for s in SEEDS if ok(a, L, s)] for a in ARMS for L in "BA"}
passes = {L: {a: sum(closed(a, L, s) >= .5 for s in have[a, L]) for a in ARMS if a != "base"} for L in "BA"}
named = {L: [f for f, arms in FACTORS.items() if any(passes[L][a] >= 4 for a in arms)] for L in "BA"}
says = lambda L: f"main source: {named[L][0]}" if len(named[L]) == 1 else "no single source" + (f" ({', '.join(named[L])} each pass)" if named[L] else "")
under = [f"{a} {L} {s} ({run(a, L, s).get('recovered', 0):.2%})" for a in ARMS for L in "BA" for s in SEEDS if run(a, L, s).get("recovered", 0) < .99]

md = ["## T564: which of the scribe's habits sets h2", "",
      "T535's cipher scribe with one setting changed at a time, seeds 790-794. Latin Bible, `vx.bible`, the first 60,000 words "
      "(Genesis on); 56,000 letters used. Plan: `plan.md`; controls: `controls.md`.",
      "", f"Texts under 99% reader recovery (kept, marked †): {', '.join(under) or 'none'}."]
for L in "BA":
    md += ["", f"### Section {L}: h2 by arm, median of five seeds", "",
           f"Voynich {L}: h2 {V[L]['gates']['h2c']:.3f} characters, {V[L]['gates']['h2g']:.3f} glyphs.", "",
           "| Arm | h2 chars | h2 glyphs | Change, chars | Change, glyphs | Gap closed | Range of gap closed | Seeds closing ≥ 50% | Lowest reader | T448 missed | Singletons | Split share | Types per 10k |",
           "|---|" + "---:|" * 12]
    for a, n in ARMS.items():
        S = have[a, L]; x = [run(a, L, s) for s in S]
        md.append(f"| {n} | {med([h2(a, L, s) for s in S]):.3f} | {med([h2(a, L, s, 'h2g') for s in S]):.3f} | "
                  + ("- | - | - | - | - | " if a == "base" else
                     f"{med([change(a, L, s) for s in S]):+.3f} | {med([change(a, L, s, 'h2g') for s in S]):+.3f} | "
                     f"{med([closed(a, L, s) for s in S]):+.0%} | {min(closed(a, L, s) for s in S):+.0%} to {max(closed(a, L, s) for s in S):+.0%} | {passes[L][a]}/5 | ")
                  + f"{min(y['recovered'] for y in x):.2%} | {med([len(y['misses']) for y in x]):g} | {med([y['gates']['single'] for y in x]):.1%} | "
                    f"{med([y['split'] for y in x]):.1%} | {med([y['t448']['types'] for y in x]):,.0f} |")
    v = V[L]
    md.append(f"| Voynich {L} | {v['gates']['h2c']:.3f} | {v['gates']['h2g']:.3f} | - | - | - | - | - | - | - | {v['gates']['single']:.1%} | {v['split']:.1%} | {v['t448']['types']:,.0f} |")
for L in "BA":
    md += ["", f"### Section {L}: each seed", "",
           "| Arm | Seed | Reader | h2 chars | h2 glyphs | Change, chars | Change, glyphs | Gap closed | Singletons | Split share | Types per 10k | T448 missed |",
           "|---|---:|" + "---:|" * 10]
    for a, n in ARMS.items():
        for s in SEEDS:
            if not ok(a, L, s): md.append(f"| {n} | {s} | undecodable |" + " - |" * 9); continue
            x = run(a, L, s); flag = " †" if x["recovered"] < .99 else ""
            over = " (overshoot)" if h2(a, L, s) < V[L]["gates"]["h2c"] else ""
            md.append(f"| {n} | {s} | {x['recovered']:.2%}{flag} | {h2(a, L, s):.3f} | {h2(a, L, s, 'h2g'):.3f} | "
                      + ("- | - | - | " if a == "base" else f"{change(a, L, s):+.3f} | {change(a, L, s, 'h2g'):+.3f} | {closed(a, L, s):+.0%}{over} | ")
                      + f"{x['gates']['single']:.1%} | {x['split']:.1%} | {x['t448']['types']:,.0f} | {len(x['misses'])} |")
for L in "BA":
    md += ["", f"### Section {L}: the 12 T448 traits (✗ = missed)", "",
           "| Arm | Seed | " + " | ".join(SC.LABEL[k] for k in T448.KEYS) + " |", "|---|---:|" + "---:|" * 12,
           f"| Voynich {L} | - | " + " | ".join(SC.fmt(k, V[L]["t448"][k]) for k in T448.KEYS) + " |"]
    for a, n in ARMS.items():
        for s in have[a, L]:
            x = run(a, L, s)
            md.append(f"| {n} | {s}{' †' if x['recovered'] < .99 else ''} | " + " | ".join(SC.fmt(k, x["t448"][k]) + (" ✗" if k in x["misses"] else "") for k in T448.KEYS) + " |")
md += ["", "## Result (rule in `plan.md`)", "", f"- B (decides): **{says('B')}**.", f"- A (reported only): {says('A')}."]
reading = out / "reading.md"
if reading.exists(): md += ["", reading.read_text().rstrip()]
(out / "t564.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:md.index("### Section B: each seed")]))
print(*md[-4:], sep="\n")

others = [a for a in ARMS if a != "base"]
every = [change(a, L, s) for a in others for L in "BA" for s in have[a, L]] + [V[L]["gates"]["h2c"] - h2("base", L, s) for L in "BA" for s in have["base", L]]
lo, hi = min(every) - .03, max(every) + .03
ROW, TOP, W = 62, 118, 330
H = ROW * len(others)
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Change in h2 when one habit of the T535 scribe changes (characters, seeds 790-794)",
           "One mark per seed, against T535 on the same seed. A mark on or left of the dotted line closes at least half the gap.")
items = [(f"seed {s}", shape) for s, shape in zip(SEEDS, dg.SHAPES)]
for k, (name, shape) in enumerate(items):
    dg.marker(svg, shape, 24 + 90 * k, 60, dg.SERIES[0], name); svg.text(36 + 90 * k, 64, name, size=11, fill=dg.INK)
for x, L in ((160, "B"), (522, "A")):
    gap = {s: V[L]["gates"]["h2c"] - h2("base", L, s) for s in have["base", L]}
    svg.text(x, TOP - 18, f"Section {L}" + (" (decides)" if L == "B" else ""), size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, TOP, W, H, (lo, hi), (len(others) - .5, -.5), f"change in h2 (bits), section {L}", "arm",
                   xfmt=lambda v: f"{v:+.1f}" if v else "0", yfmt=lambda v: "")
    for n in range(1, len(others)): svg.line(x, Y(n - .5), x + W, Y(n - .5), dg.GRID, 1)
    svg.line(X(0), TOP, X(0), TOP + H, dg.INK_SOFT, 1.5)
    g = med(gap.values())
    svg.line(X(g), TOP, X(g), TOP + H, dg.WARN, 2)
    for y in range(TOP, TOP + H, 8): svg.line(X(g / 2), y, X(g / 2), y + 3, dg.WARN, 2)
    svg.text(X(g) - 4, TOP - 4, f"Voynich {g:+.3f}", size=10, fill=dg.INK, anchor="end")
    svg.text(X(0) + 4, TOP - 4, "T535", size=10, fill=dg.INK)
    for n, a in enumerate(others):
        for j, (s, shape) in enumerate(zip(SEEDS, dg.SHAPES)):
            if s not in have[a, L]: continue
            dg.marker(svg, shape, X(change(a, L, s)), Y(n) + (j - 2) * 9, dg.SERIES[0],
                      f"{ARMS[a]}, {L} seed {s}: {change(a, L, s):+.3f} bits, {closed(a, L, s):+.0%} of the gap")
    trio = [med([closed(a, L, s) for s in have[a, L]]) for a in ("h0", "f0", "r0")]
    dg.callout(svg, X(med([change("h0", L, s) for s in have["h0", L]])), Y(others.index("h0")),
               f"h, f, r: {min(trio):.0%} to {max(trio):.0%} each", dx=38, dy=30)
for n, a in enumerate(others):
    svg.text(130, TOP + (n + .5) * ROW + 4, ARMS[a], size=11, fill=dg.INK, anchor="end")
dg.better_arrow(svg, 620, 60, 540, 60, "closer to Voynich")
height = dg.footnote(svg, ["scripts/t564_h2_sources.py (T535 code)", "Latin Bible, first 56,000 letters", "seeds 790-794"], dg.host_specs(),
                     [f"{len(under)} texts under 99% reader recovery"] if under else [], TOP + H + 46, "github.com/nmoinvaz/voynich-log")
(out / "t564.svg").write_text(svg.finish(height))
