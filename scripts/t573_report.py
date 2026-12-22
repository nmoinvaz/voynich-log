"""T573 report and graph from t573.json. Usage: t573_report.py REPO BIBLES WORK DL OUTDIR (results/t573)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t573.json"))
assert R["controls_ok"], "controls failed: not scoring"
med = statistics.median; GL = "ynrlm"; LENS = [str(i) for i in range(2, 9)]
T = {k: v for k, v in R["texts"].items() if k.startswith("T535")}; V = R["texts"]["Voynich B"]


pc = lambda x: "n/a" if x != x else f"{x:.1%}"


def share(t, g, L):
    f, n = t["glyphs"][g]["by_length"][L] if L != "all" else (t["glyphs"][g]["final"], t["glyphs"][g]["nonfinal"])
    return f / (f + n) if f + n else float("nan"), f + n


md = ["## T573: where the cipher puts y, n and r inside words", "",
      "T535 B verdict texts (seeds 610-614) against Voynich B. Words are space-separated tokens, length in characters. "
      "Descriptive, no verdict. Plan: `plan.md`; controls: `controls.md` (all passed).", "",
      "### Share of each glyph's occurrences that are word-final, by word length", "",
      "Final occurrences over all occurrences in words of that length. T535: median of five, with the range. n is the occurrence count "
      "(T535 median; Voynich).", ""]
for g in GL:
    md += [f"**{g}**", "", "| Length | T535 median | T535 range | Voynich B | Difference (points) | T535 n | Voynich n |", "|---|---:|---|---:|---:|---:|---:|"]
    for L in LENS + ["all"]:
        s = [share(t, g, L) for t in T.values()]; m = med(x[0] for x in s); v, vn = share(V, g, L)
        md.append(f"| {L} | {pc(m)} | {pc(min(x[0] for x in s))} to {pc(max(x[0] for x in s))} | {pc(v)} | {100 * (m - v):+.1f} | {med(x[1] for x in s):,.0f} | {vn:,} |")
    md.append("")
md += ["### Non-final y: where it sits (exploratory)", "", "Occurrences of y by position in words of 2 or more characters; interior = neither first nor last.", "",
       "| Text | Final | Word-initial | Interior | Non-final share of y |", "|---|---:|---:|---:|---:|"]
for k, t in list(T.items()) + [("Voynich B", V)]:
    p = t["y_position"]; md.append(f"| {k} | {p['final']:,} | {p['initial']:,} | {p['interior']:,} | {(p['initial'] + p['interior']) / sum(p.values()):.1%} |")
md += ["", "What follows a non-final y (character after y inside the word, top 8; share of non-final y):", "",
       "| Text | Next characters |", "|---|---|"]
for k, t in list(T.items()) + [("Voynich B", V)]:
    n = t["after_nonfinal_y"]; tot = t["y_position"]["initial"] + t["y_position"]["interior"]
    md.append(f"| {k} | " + ", ".join(f"{c} {v / tot:.0%}" for c, v in n.items()) + " |")
md += ["", "### Run-together joins among forms with a non-final y", "",
       "Classifier: the predicate of `t252_joins.joins`, which T544 calls as `C.joins` (`t531_combined` imports it): a form splits if some cut has both "
       "parts as word types seen 5 or more times in the same text. `joins` itself counts only forms seen once; the hapax rows below are that. "
       "Common forms that decompose also count as splits (flagged in the plan).", "",
       "| Text | Forms (types) | Tokens | Split, types | Split, tokens | Hapax forms | Split, hapax forms | `joins()` over all hapaxes |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for k, t in list(T.items()) + [("Voynich B", V)]:
    j = t["js"]; md.append(f"| {k} | {j['types']:,} | {j['tokens']:,} | {j['type_share']:.1%} | {j['token_share']:.1%} | {j['hapax_forms']:,} | {j['hapax_share']:.1%} | {j['joins_all_hapax']:.1%} |")
md += ["", "Single spellings are the remainder (100% minus the split share).", "",
       "Caveat: the bare word `y` is itself a common type, so every form that starts with `y` splits at the first cut (`y` + the rest) whenever the rest is common. "
       "The unchanged predicate therefore counts a word-initial y as a join. Exploratory variant, fixed after seeing this: both parts at least two glyphs.", "",
       "| Text | Split, types (parts 2+) | Split, tokens (parts 2+) | Split, hapax forms (parts 2+) |", "|---|---:|---:|---:|"]
for k, t in list(T.items()) + [("Voynich B", V)]:
    j = t["js"]; md.append(f"| {k} | {j['type_share2']:.1%} | {j['token_share2']:.1%} | {j['hapax_share2']:.1%} |")
md += ["", "### The 20 commonest word forms with a non-final y", "",
       "J = run-together by the unchanged predicate, S = single spelling; J2 = split with both parts at least two glyphs (exploratory).", ""]
def tab(title, top):
    return [f"**{title}**", "", "| Rank | Form | Count | J/S | J2 |", "|---:|---|---:|---|---|"] + [f"| {i} | {f} | {n} | {'J' if j else 'S'} | {'J' if j2 else 'S'} |" for i, (f, n, j, j2) in enumerate(top, 1)] + [""]
md += tab("Voynich B", V["top"]) + tab("T535 pooled over five texts", R["pooled"]["top"])
for k, t in T.items(): md += tab(k, t["top"])
md += ["### The 20 commonest word forms with an interior y (exploratory, added after seeing that most non-final y are word-initial)", "",
       "Interior = y neither first nor last. Same columns as above.", ""]
md += tab("Voynich B", V["top_interior"]) + tab("T535 pooled over five texts", R["pooled"]["top_interior"])
md += ["Forms with an interior y, types and tokens: " + "; ".join(f"{k} {t['interior_forms'][0]:,} and {t['interior_forms'][1]:,}" for k, t in list(T.items()) + [("Voynich B", V)]) + ".", ""]
pj = R["pooled"]["js"]
md += ["Pooled T535: " + f"{pj['types']:,} forms, {pj['tokens']:,} tokens; split share {pj['type_share']:.1%} of types, {pj['token_share']:.1%} of tokens (parts 2+: {pj['type_share2']:.1%}, {pj['token_share2']:.1%}). The pooled text is five times longer, so its 5-or-more bar admits more common words: not comparable with the per-text rows.", "",
       "## Result (rule in `plan.md`)", "", "Descriptive, no verdict.", "", "Graph: `t573.svg` (`scripts/t573_report.py`)."]
reading = out / "reading.md"
if reading.exists(): md += ["", reading.read_text().rstrip()]
(out / "t573.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

PW, PH, GX, GY, TOP = 240, 170, 80, 70, 110
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Word-final share of y, n, r, l and m by word length: T535 against the Voynich",
           "Circles: the five T535 B texts (line: median). Squares: Voynich B. Share of the glyph's occurrences, in words of that length, at the last position.")
dg.legend(svg, 880, 62, [("T535 B", dg.SERIES[0]), ("Voynich B", dg.SERIES[1])])
for i, g in enumerate(GL):
    px, top = 60 + (i % 3) * (PW + GX), TOP + (i // 3) * (PH + GY)
    svg.text(px, top - 8, g, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, px, top, PW, PH, (1.5, 8.5), (0, 1.0), "word length", "word-final share", xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=lambda v: f"{v:.0%}")
    ln = [(int(L), med(share(t, g, L)[0] for t in T.values())) for L in LENS]; ln = [x for x in ln if x[1] == x[1]]
    for (a, ya), (b, yb) in zip(ln, ln[1:]): svg.line(X(a), Y(ya), X(b), Y(yb), dg.SERIES[0], 1.5)
    vl = [(int(L), share(V, g, L)[0]) for L in LENS]
    for (a, ya), (b, yb) in zip(vl, vl[1:]): svg.line(X(a), Y(ya), X(b), Y(yb), dg.SERIES[1], 1.5)
    for L in LENS:
        for k, t in T.items():
            s = share(t, g, L)[0]
            if s != s: continue
            dg.marker(svg, "circle", X(int(L) - .1), Y(s), dg.SERIES[0], f"{k} {g}, length {L}: {s:.1%}")
        s = share(V, g, L)[0]; dg.marker(svg, "square", X(int(L) + .1), Y(s), dg.SERIES[1], f"Voynich B {g}, length {L}: {s:.1%}")
height = dg.footnote(svg, ["scripts/t573_yn_r_inside.py, scripts/t573_report.py", "T535 B verdict texts, seeds 610-614", "Voynich B: ZL, Currier B"],
                     dg.host_specs(), [], TOP + 2 * (PH + GY) + 20, "github.com/nmoinvaz/voynich-log")
(out / "t573.svg").write_text(svg.finish(height))
