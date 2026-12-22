"""T553 report and graph from t553.json. Usage: t553_report.py REPO BIBLES WORK DL OUTDIR (results/t553)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]).resolve(); R = json.load(open(out / "t553.json")); V = R["voynich"]
OLD = json.load(open(out.parent / "t535" / "t535.json"))["runs"]
NEW, BASE = range(730, 735), range(610, 615)
new = lambda a, L: [R["runs"][f"{a}|{L}|{s}"] for s in NEW]
old = lambda L: [dict(OLD[f"full|{L}|{s}"], h2=R["t535_h2"][f"{L}|{s}"]) for s in BASE]
med = lambda xs, f: statistics.median(map(f, xs))

md = ["## T553: revise the tables without raising h2", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T535's scribe; each revised glyph is "
      "drawn in proportion to its left-hand pair count on the sheet he copies. Plan: `plan.md`; controls: `controls.md`."]


def row(name, reader, edits, xs, f, miss):
    return (f"| {name} | {reader} | {f(xs, lambda x: x['gates']['h2c']):.3f} / {f(xs, lambda x: x['gates']['h2g']):.3f} | "
            f"{f(xs, lambda x: x['t448']['drift'][0]):+.3f} | {f(xs, lambda x: x['t448']['drift'][1]):.3f} | {f(xs, lambda x: x['split']):.1%} | "
            f"{f(xs, lambda x: x['gates']['single']):.1%} | {f(xs, lambda x: x['t448']['types']):,.0f} | {f(xs, lambda x: x['gates']['edge']):+.3f} | "
            f"{edits} | {miss} |")


one = lambda x, k: k(x)
quires = lambda x: (x["tried"] - x["stuck"]) / len(x["per_quire"])
for L in "BA":
    md += ["", f"### Section {L}", "",
           "| Text | Reader | h2 chars / glyphs | Drift rho | p | Split share | Singletons | Types per 10k | Edge MI excess | Edits per quire | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
           row(f"Voynich {L}", "-", "-", V[L], one, "-")]
    for arm, name in (("full", "T553"), ("replace", "replace (descriptive)")):
        xs = new(arm, L)
        md += [row(f"{name} {s}", f"{x['recovered']:.2%}", f"{quires(x):.1f}", x, one, len(x["misses"])) for s, x in zip(NEW, xs)]
        md.append(row(f"**{name} median**", f"{med(xs, lambda x: x['recovered']):.2%}", f"{med(xs, quires):.1f}", xs, med,
                      f"{med(xs, lambda x: len(x['misses'])):g}"))
    xs = old(L)
    md.append(row("T535 median (610-614)", f"{med(xs, lambda x: x['recovered']):.2%}",
                  f"{med(xs, lambda x: (x['tried'] - x['stuck']) / (len(new('full', L)[0]['per_quire']))):.1f}", xs, med,
                  f"{med(xs, lambda x: len(x['misses'])):g}"))
md += ["", "### T535 h2 on its saved texts, same code", "", "| Section | Seed | h2 chars | h2 glyphs |", "|---|---:|---:|---:|",
       *(f"| {L} | {s} | {R['t535_h2'][f'{L}|{s}']['h2c']:.3f} | {R['t535_h2'][f'{L}|{s}']['h2g']:.3f} |" for L in "BA" for s in BASE)]
for L in "BA":
    for arm, name in (("full", "T553"), ("replace", "replace (descriptive)")):
        xs = new(arm, L)
        md += ["", f"### T448 traits, {name}, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, NEW)) + " | Seeds matching |",
               "|---|---:|" + "---:|" * 6]
        for k in T448.KEYS:
            md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | "
                      + " | ".join(SC.fmt(k, x["t448"][k]) + (" ✗" if k in x["misses"] else "") for x in xs)
                      + f" | {sum(k not in x['misses'] for x in xs)}/5 |")
S = R["summary"]
md += ["", "## Verdict", "",
       "| Criterion | Bar | B | A |", "|---|---|---:|---:|",
       f"| Median h2 chars | B <= 2.146 | {S['B']['h2c']:.3f} | {S['A']['h2c']:.3f} |",
       f"| Drift matched | 5/5 | {S['B']['drift_matched']}/5 | {S['A']['drift_matched']}/5 |",
       f"| Median split share | >= T535 ({S['B']['t535_split']:.1%} / {S['A']['t535_split']:.1%}) | {S['B']['split']:.1%} | {S['A']['split']:.1%} |",
       f"| Median T448 misses | <= 2 | {S['B']['misses']:g} | {S['A']['misses']:g} |",
       f"| Lowest reader accuracy | >= 99% | {min(x['recovered'] for x in new('full', 'B')):.2%} | {min(x['recovered'] for x in new('full', 'A')):.2%} |",
       "", f"Verdict: **{R['verdict']}**", "", "Graph: `t553.svg` (`scripts/t553_report.py`)."]
(out / "t553.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

W, H, TOP, GAP, BAR = 330, 190, 84, 92, 2.146
svg = dg.Svg(880)
dg.caption(svg, 16, 24, "h2 and vocabulary drift per seed: T535 against pair-weighted revisions (T553)",
           "Naibbe cipher of Latin in the Voynich layout. Seed pairs are by position only; the seeds differ.")
dg.legend(svg, 864, 58, [("T535, seeds 610-614", dg.SERIES[0]), ("T553, seeds 730-734", dg.SERIES[1])])
for row_, (key, label) in enumerate((("h2", "h2, characters (bits)"), ("rho", "vocabulary drift (rho)"))):
    for col, L in enumerate("BA"):
        x, y = 70 + col * (W + 100), TOP + row_ * (H + GAP)
        a = [v["h2"]["h2c"] if key == "h2" else v["t448"]["drift"][0] for v in old(L)]
        b = [v["gates"]["h2c"] if key == "h2" else v["t448"]["drift"][0] for v in new("full", L)]
        voy = V[L]["gates"]["h2c"] if key == "h2" else V[L]["t448"]["drift"][0]
        pts = a + b + [voy] + ([BAR] if key == "h2" and L == "B" else [])
        lo, hi = (min(pts) - .03, max(pts) + .03) if key == "h2" else (min(0, min(pts)) - .02, max(pts) + .05)
        svg.text(x, y - 10, f"Section {L}", size=11, fill=dg.INK)
        X, Y = dg.axes(svg, x, y, W, H, (.5, 5.5), (lo, hi), "seed position", label, xfmt=lambda v: f"{v:g}" if v == int(v) else "",
                       yfmt=lambda v: f"{v:.2f}")
        svg.line(x, Y(voy), x + W, Y(voy), dg.INK_SOFT, 1.5)
        svg.text(x + W - 4, Y(voy) - 4, f"Voynich {L} {voy:.3f}", size=10, anchor="end")
        if key == "h2" and L == "B":
            svg.line(x, Y(BAR), x + W, Y(BAR), dg.WARN, 1.5)
            svg.text(x + 4, Y(BAR) - 4, "bar 2.146", size=10)
            dg.callout(svg, X(3), Y(statistics.median(b)), f"T553 median {statistics.median(b):.3f}", dx=24, dy=48)
        for j, (vals, shape, name, seeds) in enumerate(((a, "circle", "T535", BASE), (b, "square", "T553", NEW))):
            for i, (v, s) in enumerate(zip(vals, seeds)):
                dg.marker(svg, shape, X(i + 1) + (j - .5) * 12, Y(v), dg.SERIES[j], f"{name} {L} seed {s}: {v:.3f}")
        if key == "h2": dg.better_hint(svg, x, y, W, H, "right", label="better", reverse=True)
height = dg.footnote(svg, ["scripts/t553_h2_revisions.py, t535_combined_edge.py, gates.py", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), [], TOP + 2 * H + GAP + 56, "github.com/nmoinvaz/voynich-log")
(out / "t553.svg").write_text(svg.finish(height))
