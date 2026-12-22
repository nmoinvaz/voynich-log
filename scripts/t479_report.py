"""T479 table and chart from results/t479/*.jsonl. Usage: t479_report.py OUTDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

od = Path(sys.argv[1])
rows = {(r["kind"], r["lang"], r["layout"]): r for f in ("control", "negative", "voynich") for p in [od / f"{f}.jsonl"] if p.exists()
        for r in map(json.loads, p.read_text().splitlines())}
langs = list(dict.fromkeys(k[1] for k in rows if k[0] == "control"))
solvable = {L: [l for l in langs if rows.get(("control", l, L), {}).get("acc", 0) >= .6] for L in "AB"}


def share(kind, lang, L):
    r, c = rows.get((kind, lang, L)), rows.get(("control", lang, L))
    return r["gain"] / c["gain"] if r and c and lang in solvable[L] and c["gain"] > 0 else None


def fit_gain(r): return (r["real"][r["real"]["best"]]["fit"] - r["shuffled"][r["shuffled"]["best"]]["fit"]) / r["real"]["words"]


md = ["# T479: each word as the sum of its sign values", "",
      "Gain is the mean trigram log-probability per word, real order minus words shuffled within page. Share is gain over the control's gain. "
      "Fitness gain is the same difference for the solver's own objective.", "", "## Controls", "",
      "| Language | N | Recovered A | Recovered B | Control gain A | Control gain B |", "|---|---:|---:|---:|---:|---:|"]
for l in langs:
    a, b = rows.get(("control", l, "A")), rows.get(("control", l, "B"))
    cell = lambda r, k, f: format(r[k], f) if r else ""
    md.append(f"| {l} | {(a or b)['N']} | {cell(a, 'acc', '.0%')} | {cell(b, 'acc', '.0%')} | {cell(a, 'gain', '+.3f')} | {cell(b, 'gain', '+.3f')} |")
for kind, title in (("negative", "Negative control: Timm"), ("voynich", "Voynich")):
    md += ["", f"## {title}", "", "| Text | Language | Gain | Share | Fitness gain |", "|---|---|---:|---:|---:|"]
    for (k, l, L), r in sorted(rows.items(), key=lambda kv: -(share(kv[0][0], kv[0][1], kv[0][2]) or -9)):
        if k == kind:
            s = share(k, l, L)
            md.append(f"| {'Timm' if k == 'negative' else 'Voynich ' + L} | {l} | {r['gain']:+.3f} | {'' if s is None else f'{s:+.2f}'} | {fit_gain(r):+.3f} |")
md += ["", "## Rule", ""]
verdicts = {}
for L in "AB":
    base = [l for l in solvable[L] if not l.endswith("26")]
    sc = sorted(((share("voynich", l, L), l) for l in solvable[L] if share("voynich", l, L) is not None), reverse=True)
    if not sc: verdicts[L] = "not scored"; continue
    cand = sc[0][0] >= .5 and (len(sc) < 2 or sc[0][0] - sc[1][0] >= .2)
    half = [l for s, l in sc if s >= .5]
    verdicts[L] = "candidate " + sc[0][1] if cand else "undecided" if half or len(base) < 8 else "refuted"
    md.append(f"- Voynich {L}: {len(base)} solvable languages (N = 26 variants not counted), {len(sc)} scored; best {sc[0][1]} {sc[0][0]:+.2f}"
              + (f", next {sc[1][1]} {sc[1][0]:+.2f}" if len(sc) > 1 else "") + f". {verdicts[L].capitalize()}.")
chk = od / "check.json"
if chk.exists():
    c = json.loads(chk.read_text()); other = c["voynich_gain_other_seeds"]
    md += ["", "## Exploratory check of the Czech A share (chosen after seeing it)", "",
           f"- The Czech A control only just passed, so its gain is {c['control_gain_found_key']:+.3f}. Under its true key the gain is {c['control_gain_true_key']:+.3f}, "
           f"which puts the Voynich share at {c['voynich_gain_first'] / c['control_gain_true_key']:+.2f}.",
           f"- Voynich A gain under Czech: {c['voynich_gain_first']:+.3f} with the first shuffle, {', '.join(f'{x:+.3f}' for x in other)} with three others.",
           "- The decoded stream is not Czech. The share is not evidence of a decode."]
(od / "t479.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, left, top, step = 760, 110, 92, 22
pts = {(k, l): share("negative" if k == "Timm" else "voynich", l, "B" if k == "Timm" else k[-1]) for k in ("A", "B", "Timm") for l in langs}
vals = [v for v in pts.values() if v is not None]
lo, hi = min([-.2] + vals) - .05, max([1.0] + vals) + .05
svg = G.Svg(W); h = step * len(langs); pw = W - left - 100
X = lambda v: left + (v - lo) / (hi - lo) * pw
svg.text(16, 24, "Word = sum of sign values: share of the control's word-order gain", size=13, fill=G.INK, weight="bold")
svg.text(16, 42, "A candidate needs a share of 0.5 or more. Each language's own control is 1.0. Controls below 60% recovered are not scored.", size=10)
items = [("Voynich A", G.SERIES[0]), ("Voynich B", G.SERIES[1]), ("Timm (negative control)", G.SERIES[-1])]
G.legend(svg, W - 16, 66, items)
for t in G.nice_ticks(lo, hi, 7):
    if lo <= t <= hi:
        svg.line(X(t), top, X(t), top + h, G.GRID); svg.text(X(t), top + h + 15, f"{t:.1f}", size=11, anchor="middle", tabular=True)
for t, name in ((.5, "candidate bar"), (1.0, "control")):
    svg.line(X(t), top - 6, X(t), top + h, G.INK_SOFT); svg.text(X(t), top - 10, name, size=10, anchor="middle")
for i, l in enumerate(langs):
    y = top + step * (i + .5)
    svg.text(left - 8, y + 4, l, size=11, fill=G.INK, anchor="end")
    for k, shape, color, dy in (("A", "circle", G.SERIES[0], -4), ("B", "square", G.SERIES[1], 4), ("Timm", "diamond", G.SERIES[-1], 0)):
        if pts[(k, l)] is not None: G.marker(svg, shape, X(pts[(k, l)]), y + dy, color, f"{k} {l}: {pts[(k, l)]:+.2f}")
    if l not in solvable["A"] and l not in solvable["B"]: svg.text(left + 8, y + 4, "control failed, not scored", size=10)
best = max(((v, k, l) for (k, l), v in pts.items() if v is not None and k != "Timm"), default=None)
if best:
    i = langs.index(best[2]); G.callout(svg, X(best[0]), top + step * (i + .5) + (-4 if best[1] == "A" else 4),
                                        f"{best[2]} {best[1]}, {best[0]:.2f}: weak control, not upheld", dx=60, dy=14 if i < 2 else -14)
svg.text(left + pw / 2, top + h + 34, "share of the control's gain (higher means more like real text)", size=11, fill=G.INK, anchor="middle")
G.better_hint(svg, left, top, pw, h, "axis", label="closer")
height = G.footnote(svg, ["scripts/t479_word_sum.py + t479_sum.rs", "ZL3b paragraph text", "Bible trigram models"], "", [], top + h + 40)
(od / "t479.svg").write_text(svg.finish(height))
