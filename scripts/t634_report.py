"""T634 tables, verdict and graph. Usage: t634_report.py results/t634"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
load = lambda p: json.loads(p.read_text())
S = {}
for f in sorted(out.glob("score*.json")): S.update(load(f))
P17 = load(out / "poured" / "poured.json")
PL = load(out / "poured_latin.json")
T609 = load(out.parent / "t609/score.json")
VOY = {L: load(out / f"voynich_{L}.json") for L in "AB"}
med, SEEDS = statistics.median, range(1060, 1065)
MS = (0, .5, .9, 1)
ARMS = {"latin": "(a) running Bible", "chapter": "(d) same chapter on both leaves"}
LO, HI, HALF, BAR = -16.59, -7.72, -5.12, .985
val = lambda v: v[0] if isinstance(v, list) else v
KEYS = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types", "MF", "CV", "Rlast"]
cn = lambda m: f"m{round(m * 100):03d}"
V = S["voynich"]
runs = {(m, a, L): load(out / cn(m) / f"runs_{a}_{L}.json") for m in MS for a in ARMS for L in "AB"}
partner = {(m, a): [S[f"{cn(m)}|{a}|{s}"]["partner"] for s in SEEDS] for m in MS for a in ARMS}
slope = {(m, a): [S[f"{cn(m)}|{a}|{s}"]["slope"] for s in SEEDS] for m in MS for a in ARMS}
pour = {a: [S[f"poured|{a}|{s}"]["partner"] for s in SEEDS] for a in ARMS}
pour_slope = {a: [S[f"poured|{a}|{s}"]["slope"] for s in SEEDS] for a in ARMS}
old = {a: [T609[f"{a}|{s}"]["partner"] for s in range(1030, 1035)] for a in ARMS}
pooled_med = lambda m, a: med(partner[m, a])
get = lambda m, a, L, f: med(f(x) for x in runs[m, a, L].values())
reader = {k: min(x["recovered"] for x in r.values()) for k, r in runs.items()}
ctl = {(m, L): load(out / cn(m) / f"control_{L}.json") for m in MS for L in "AB"}

# controls
c_wrap = all(c["pass"] for c in ctl.values())
c_a = min(old["latin"]) <= pooled_med(0, "latin") <= max(old["latin"])
c_d = min(old["chapter"]) <= pooled_med(0, "chapter") <= max(old["chapter"])
c_rd = min(reader.values()) >= BAR
c_voy = f"{V['partner']:+.2f}" == "-12.12"
controls_ok = c_wrap and c_a and c_d and c_rd and c_voy

# rule
rule = {}
for m in MS:
    ok = {}
    for L in "AB":
        v = VOY[L]
        ok[f"types {L}"] = abs(get(m, "latin", L, lambda x: x["t448"]["types"]) / v["t448"]["types"] - 1) <= .10
        ok[f"singletons {L}"] = abs(get(m, "latin", L, lambda x: x["gates"]["single"]) / v["gates"]["single"] - 1) <= .10
        ok[f"edge {L}"] = sum("edge" not in x["misses"] for x in runs[m, "latin", L].values()) >= 4
    rule[m] = {"count": sum(x <= HI for x in partner[m, "latin"]), "median": pooled_med(m, "latin"), **ok}
favored = [m for m in MS if rule[m]["count"] >= 3 and all(v for k, v in rule[m].items() if k not in ("count", "median"))]
refuted = all(rule[m]["median"] >= HALF for m in MS)
verdict = "control-failed" if not controls_ok else "favored" if favored else "refuted" if refuted else "undecided"

row = lambda xs, f="{:+.2f}": " | ".join(f.format(x) for x in xs)
heads = " | ".join(map(str, SEEDS))
inside = lambda xs: sum(LO <= x <= HI for x in xs)
md = ["# T634: he writes each word the same way every time", "",
      "T595's two scribes (T535's on A, T581's on B) write sheet by sheet in T554's shuffled stack, seeds 1060-1064. A codebook",
      "holds each Latin word's cipher; a word seen before is copied with chance m. Arms: T609 (a) running Bible, (d) the same",
      "chapter on both leaves. Plan and rule: `plan.md`. Numbers: `score*.json`, `m*/runs_<arm>_<A|B>.json`, `poured*`.", "",
      f"Verdict: **{verdict}**.", "",
      "## Controls", "", "| Control | Result | Held |", "|---|---|---|",
      f"| Wrapper reproduces T535 A seed 610 and T581 B seed 910 byte for byte, every cell | {sum(c['pass'] for c in ctl.values())} of {len(ctl)} | {'yes' if c_wrap else 'NO'} |",
      f"| m 0, (a): median inside T609's {min(old['latin']):+.2f} to {max(old['latin']):+.2f} | {pooled_med(0, 'latin'):+.2f} | {'yes' if c_a else 'NO'} |",
      f"| m 0, (d): median inside T609's {min(old['chapter']):+.2f} to {max(old['chapter']):+.2f} | {pooled_med(0, 'chapter'):+.2f} | {'yes' if c_d else 'NO'} |",
      f"| Reader at least 98.5% on every text | lowest {min(reader.values()):.2%} | {'yes' if c_rd else 'NO'} |",
      f"| T554's code on the Voynich gives -12.12 | {V['partner']:+.2f} | {'yes' if c_voy else 'NO'} |", ""]
md += ["## Partner excess, A and B pooled", "",
       f"Voynich {V['partner']:+.2f} (95% {V['boot'][1]:+.2f} to {V['boot'][2]:+.2f}); the rule's band is {LO} to {HI}; the refuting line is {HALF}.", "",
       f"| Text | {heads} | Median | Inside band | At or below {HI} |", "|---|" + "---:|" * 8]
for a, name in ARMS.items():
    md.append(f"| Poured Latin, {name} | {row(pour[a])} | {med(pour[a]):+.2f} | {inside(pour[a])}/5 | {sum(x <= HI for x in pour[a])}/5 |")
    for m in MS:
        xs = partner[m, a]
        md.append(f"| {name}, m {m:g} | {row(xs)} | {med(xs):+.2f} | {inside(xs)}/5 | {sum(x <= HI for x in xs)}/5 |")
md += ["", "Poured Latin has no random draw; its seeds differ only in which sheet gets which stretch (running Bible) or not at all (same chapter).", "",
       "## Nesting slope, pooled", "", f"Voynich {V['slope']:+.3f}.", "", f"| Text | {heads} | Median |", "|---|" + "---:|" * 6]
for a, name in ARMS.items():
    md.append(f"| Poured Latin, {name} | {row(pour_slope[a])} | {med(pour_slope[a]):+.2f} |")
    md += [f"| {name}, m {m:g} | {row(slope[m, a])} | {med(slope[m, a]):+.2f} |" for m in MS]

cb = lambda m, a, L, k: sum(x.get("codebook", {}).get(k, 0) for x in runs[m, a, L].values())
md += ["", "## Measures, medians of five seeds (reader: lowest)", "",
       "| Text | Section | Types per 10k | Types off | Singletons | Singletons off | Edge excess | Edge trait kept | Reader | Words seen before | Words copied | Pieces copied | Pieces refreshed |",
       "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    v = VOY[L]
    md.append(f"| Voynich | {L} | {v['t448']['types']:,.0f} | - | {v['gates']['single']:.1%} | - | {v['gates']['edge']:+.3f} | - | - | - | - | - | - |")
    for a in ARMS:
        for m in MS:
            t, sg = get(m, a, L, lambda x: x["t448"]["types"]), get(m, a, L, lambda x: x["gates"]["single"])
            kept = sum("edge" not in x["misses"] for x in runs[m, a, L].values())
            w, n = cb(m, a, L, "words"), cb(m, a, L, "pieces")
            md.append(f"| {ARMS[a]}, m {m:g} | {L} | {t:,.0f} | {t / v['t448']['types'] - 1:+.1%} | {sg:.1%} | {sg / v['gates']['single'] - 1:+.1%} | "
                      f"{get(m, a, L, lambda x: x['gates']['edge']):+.3f} | {kept}/5 | {reader[m, a, L]:.2%} | {cb(m, a, L, 'seen') / w:.1%} | "
                      f"{cb(m, a, L, 'copied words') / w:.1%} | {cb(m, a, L, 'copied pieces') / n:.1%} | {cb(m, a, L, 'refreshed pieces') / n:.2%} |")
for a in ARMS:
    for L in "AB":
        md += ["", f"## The 12 T448 traits, {ARMS[a]}, section {L}", "",
               "Median value over five seeds, with the seeds that miss the Voynich band in brackets. Voynich value in the first column.", "",
               "| Trait | Voynich | " + " | ".join(f"m {m:g}" for m in MS) + " |", "|---|---:|" + "---:|" * len(MS)]
        for k in KEYS:
            cells = []
            for m in MS:
                xs = list(runs[m, a, L].values())
                cells.append(f"{med(val(x['t448'][k]) for x in xs):.3g} ({sum(k in x['misses'] for x in xs)})")
            md.append(f"| {k} | {val(VOY[L]['t448'][k]):.3g} | " + " | ".join(cells) + " |")
        md.append("| traits missed, median | - | " + " | ".join(f"{med(len(x['misses']) for x in runs[m, a, L].values()):g}" for m in MS) + " |")

md += ["", "## Verdict rule, arm (a)", "",
       "| m | Median | Seeds at or below -7.72 | Types in 10% (A, B) | Singletons in 10% (A, B) | Edge in band (A, B) |", "|---:|---:|---:|---|---|---|"]
yn = lambda b: "yes" if b else "no"
for m in MS:
    r = rule[m]
    md.append(f"| {m:g} | {r['median']:+.2f} | {r['count']}/5 | {yn(r['types A'])}, {yn(r['types B'])} | {yn(r['singletons A'])}, {yn(r['singletons B'])} | {yn(r['edge A'])}, {yn(r['edge B'])} |")
md += ["", f"- Poured Latin for arm (a) reaches {med(pour['latin']):+.2f}; the favored bar is {HI}. "
       + ("The bar is out of reach for arm (a) even with every word identical." if med(pour["latin"]) > HI else "The bar is reachable."),
       f"- Arm (d) at m 1 reaches {pooled_med(1, 'chapter'):+.2f} against poured Latin's {med(pour['chapter']):+.2f}.",
       f"- Arm (a) medians run from {min(rule[m]['median'] for m in MS):+.2f} to {max(rule[m]['median'] for m in MS):+.2f}; the refuting line is {HALF}.",
       f"- **{verdict}**."]
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t634.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Partner-leaf excess against the chance of copying a word from the codebook",
           "More negative means the two leaves of a sheet are more alike. Small marks are seeds, lines join medians. A and B pooled.")
dg.legend(svg, 844, 66, [(name, dg.SERIES[i]) for i, name in enumerate(ARMS.values())])
x0, y0, w, h = 70, 84, 560, 420
X, Y = dg.axes(svg, x0, y0, w, h, (-.05, 1.05), (-20, 2.5), "chance m of copying a word seen before", "partner excess (lower is closer)",
               xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.add(f'<rect x="{x0}" y="{Y(HI):.1f}" width="{w}" height="{Y(LO) - Y(HI):.1f}" fill="{dg.SERIES[3]}" fill-opacity="0.12"/>')


def line(v, label, color=dg.INK_SOFT, dash="5 4", dy=4):
    svg.add(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x0 + w}" y2="{Y(v):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
    svg.text(x0 + w + 8, Y(v) + dy, f"{label} {v:+.2f}", size=11, fill=dg.INK)


line(med(pour["chapter"]), "poured Latin, (d)", dy=-4)
line(V["partner"], "Voynich", dash="2 3", dy=10)
line(med(pour["latin"]), "poured Latin, (a)", dy=4)
line(HALF, "refuting line", dash="1 3", dy=-3)
svg.text(x0 + 8, Y(LO) - 6, f"band: Voynich interval {LO} to {HI}", size=11, fill=dg.INK_SOFT)
for i, a in enumerate(ARMS):
    color, shape, off = dg.SERIES[i], dg.SHAPES[i], (i - .5) * .025
    pts = [(X(m + off), Y(pooled_med(m, a))) for m in MS]
    for p, q in zip(pts, pts[1:]): svg.line(*p, *q, color, 2)
    for m, (px, py) in zip(MS, pts):
        for s, v in zip(SEEDS, partner[m, a]):
            svg.add(f'<circle cx="{X(m + off):.1f}" cy="{Y(v):.1f}" r="2.5" fill="{color}"><title>{ARMS[a]}, m {m:g}, seed {s}: {v:+.2f}</title></circle>')
        dg.marker(svg, shape, px, py, color, f"{ARMS[a]}, m {m:g}: median {pooled_med(m, a):+.2f}")
height = dg.footnote(svg, ["scripts/t634_codebook.py on T609, T617, T595, T554", "Latin Bible, seeds 1060-1064"],
                     dg.host_specs(), ["poured Latin has no random draw: its seeds are not independent"], y0 + h + 48,
                     "https://github.com/nmoinvaz/voynich-log")
(out / "t634.svg").write_text(svg.finish(height))
