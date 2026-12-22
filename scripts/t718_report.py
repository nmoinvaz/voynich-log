"""T718 report: tables and the graph from calib_*, gate_*, score_*, explore_*. Usage: t718_report.py OUTDIR  (writes t718.md and t718.svg)"""
import json, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); T689 = HERE.parent / "results" / "t689"
NAME = {"1": "item 1, word parts (T219 gain)", "3": "item 3, first glyph first (z end to first glyph given rest)"}
LANGS = {"1": "A", "2": "B", "3": "B", "5": "B", "3A": "A"}
LABEL = {"1": "1/A", "2": "2/B", "3": "3/B", "5": "5/B", "3A": "3/A"}


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def jl(p):
    return json.loads(p.read_text()) if p.exists() else None


def binom_pass(p, n=20, k=16):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


md = ["# T718 · Items 1 and 3 by hand, with a plant and a bar scaled to it\n"]
for reading in ("ZL3b", "IT2a"):
    sc = jl(R / f"score_{reading}.json")
    if not sc: continue
    t689 = json.loads((T689 / f"score_{reading}.json").read_text())
    md.append(f"## {reading}: calibration of the half plant on the pooled text\n")
    rows = []
    for item in "13":
        for lang in "AB":
            c = jl(R / f"calib_{reading}_{item}_{lang}.json")
            if not c: continue
            last = c["checks"][-1]
            rows.append((item, lang, c["logged"], f"{last['base_mean']:+.3f}", f"{last['target']:+.3f}", f"{last['plant_mean']:+.3f}",
                         f"{last['ratio']:.3f}", f"{c['q']:.3f}", len(c["checks"]), "yes" if c["ok"] else "no"))
    md += tab(["Item", "Language", "Logged pooled", "Base mean", "Halfway", "Planted mean", "Planted / halfway", "q", "Checks", "Within 10%"], rows)
    md.append("")
    for item in "13":
        md.append(f"## {reading}: {NAME[item]}\n")
        rows = []
        for cell in ("1", "2", "3", "5", "3A"):
            s = sc["cells"][cell]; key = f"{s['hand']}/{s['lang']}"; desc = cell in ("5", "3A")
            v, bar = s["v" + item], s["bar" + item]
            extra = f"a{s['best'][0]}b{s['best'][1]} {s['best_v']:+.3f}" if item == "1" else f"{s['rf']:.2f}"
            old = t689[key]["items"][item]["positive"]
            rows.append((key, s["adjacent"], f"{v:+.2f}", f"{bar:+.2f}", "descriptive" if desc else "no calibrated plant" if s["detected" + item] is None else f"{s['detected' + item]}/20",
                         "—" if desc else "pass" if s["gate" + item] else "fail",
                         ("above" if v > bar else "below") + (" (no call)" if desc or not s["gate" + item] else ""), extra, "yes" if old else "no"))
        md += tab(["Cell", "Adjacent pairs", "Value", "Scaled bar (95th pct of 20 bases)", "Half plant above the bar", "Gate (16 of 20)",
                   "Value against the bar", "T225 best cell" if item == "1" else "Reverse z", "T689 pooled-bar call positive"], rows)
        md.append(f"\n**Call: {sc['calls'][item]}**\n")
    ex = jl(R / f"explore_{reading}.json")
    if ex:
        w, m = ex["without_M"], ex["M"]
        md.append(f"## {reading}: quire M (exploratory)\n")
        md += tab(["Reading of hand 2", "Words", "Item 1 gain", "Bar: hand 2's", "Bar: own 20 bases", "Item 3 z", "Bar: hand 2's", "Bar: own 20 bases"],
                  [("without quire M", w["words"], f"{w['v1']:+.2f}", f"{w['bar1_hand2']:+.2f}", f"{w['bar1_own']:+.2f}", f"{w['v3']:.2f}", f"{w['bar3_hand2']:.2f}", f"{w['bar3_own']:.2f}")])
        md.append("")
        md += tab(["Quire M (hand 2)", "Words", "Value", "Median of 20 size-matched draws of hand 3 B", "Draws at or above M"],
                  [("item 1 gain", m["words"], f"{m['v1']:+.2f}", f"{m['median1']:+.2f}", f"{round(m['frac_draws_ge1'] * 20)}/20"),
                   ("item 3 z", m["words"], f"{m['v3']:.2f}", f"{m['median3']:.2f}", f"{round(m['frac_draws_ge3'] * 20)}/20")])
        md.append("")
(R / "t718.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

sc = jl(R / "score_ZL3b.json")
if sc:
    W, X0, PW, PH = 720, 90, 270, 210
    svg = g.Svg(W)
    svg.text(16, 24, "Items 1 and 3 in each hand against a bar scaled to the plant", size=14, fill=g.INK, weight="bold")
    svg.text(16, 42, "ZL3b. Dot: hand value. Bar: 95th percentile of 20 unplanted bases of the hand. Diamond: the hand passes the gate (half plant above the bar in 16 of 20).", size=10)
    cells = ["1", "2", "3", "5", "3A"]
    for pi, item in enumerate("13"):
        vals = [sc["cells"][c]["v" + item] for c in cells]; bars = [sc["cells"][c]["bar" + item] for c in cells]
        pl = [sc["cells"][c].get("detected" + item) for c in cells]
        gp = json.loads
        lo, hi = min(vals + bars), max(vals + bars)
        for c in cells[:3]:
            gj = json.loads((R / f"gate_ZL3b_{c}_{item}.json").read_text())
            if gj.get("planted"): lo, hi = min(lo, min(gj["planted"])), max(hi, max(gj["planted"]))
        pad = (hi - lo) * .08; a, b = lo - pad, hi + pad
        x0 = X0 + pi * (PW + 90); y0 = 80
        xm, ym = g.axes(svg, x0, y0, PW, PH, (0.4, 5.6), (a, b), "cell (hand/language)", "T219 gain" if item == "1" else "z end to first glyph", xfmt=lambda v: "", yfmt=lambda v: f"{v:.3g}")
        for i, c in enumerate(cells, 1):
            s = sc["cells"][c]; svg.text(xm(i), y0 + PH + 16, LABEL[c], size=11, fill=g.INK, anchor="middle")
            svg.line(xm(i) - 22, ym(s["bar" + item]), xm(i) + 22, ym(s["bar" + item]), g.INK)
            gj = json.loads((R / f"gate_ZL3b_{c}_{item}.json").read_text())
            if gj.get("planted"):
                m = sorted(gj["planted"])[len(gj["planted"]) // 2]
                svg.line(xm(i) + 30, ym(min(gj["planted"])), xm(i) + 30, ym(max(gj["planted"])), g.INK_SOFT)
                g.marker(svg, "square", xm(i) + 30, ym(m), g.INK_SOFT, f"{LABEL[c]} half plant: median {m:.2f}, range {min(gj['planted']):.2f} to {max(gj['planted']):.2f}; above bar in {gj['detected']}/20")
            passed = s.get("gate" + item)
            v = s["v" + item]
            g.marker(svg, "diamond" if passed else "circle", xm(i), ym(v), g.SERIES[0 if v > s["bar" + item] else 1],
                     f"{LABEL[c]}: {v:.3f}, bar {s['bar' + item]:.3f}; " + ("gate passed" if passed else "gate failed" if passed is not None else "descriptive"))
    g.legend(svg, W - 16, 64, [("above its bar", g.SERIES[0]), ("below its bar", g.SERIES[1])])
    h = g.footnote(svg, ["ZL3b-n, hands from $H", "t389_panel item functions via t219_core.ratios and t335_left_to_right.sep; plants calibrated on the pooled text",
                         "grey square and line: median and range of the 20 half-planted bases of the hand; hands 5 and 3/A are descriptive"], g.host_specs(), [], 80 + PH + 60)
    (R / "t718.svg").write_text(svg.finish(h)); print("wrote", R / "t718.svg")
