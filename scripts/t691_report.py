"""T691 report: reads gate_*/score_*/repro_* JSON in OUT, writes t691.md and t691.svg.
Usage: t691_report.py OUTDIR"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
GROUPS = ["1", "2", "3", "4", "5", "A-1"]
NAME = {"A-1": "A minus hand 1"}
ITEMS = {"4": "Item 4, junction stops at breaks", "5": "Item 5, no key at openings"}


def load(kind, reading, item, grp):
    if kind == "gate":
        parts = [json.loads(p.read_text()) for p in sorted(R.glob(f"gate_{reading}_{item}_{grp}_*.json"))]
        if not parts: return None
        rec = dict(parts[0]); rec["rows"] = [r for q in parts for r in q.get("rows", [])]
        if rec.get("skipped") or any(q.get("skipped") for q in parts):
            rec = next(q for q in parts if q.get("skipped")); return rec
        rec["found"] = sum(r["found"] for r in rec["rows"]); rec["false"] = sum(r["false"] for r in rec["rows"])
        rec["plants"] = len(rec["rows"]); rec["testable"] = rec["found"] >= 16 and rec["plants"] == 20
        return rec
    p = R / f"{kind}_{reading}_{item}_{grp}.json"
    return json.loads(p.read_text()) if p.exists() else None


def val(item, s):
    if not s or s.get("positive") is None and not s.get("res"): return None
    return s["res"]["brk"]["z"] if item == "4" else s["res"]["combined"]


def verdict(rows):
    ok = {k: r for k, r in rows.items() if r["testable"] and r["positive"] is not None}
    if len(ok) < 2: return "untestable"
    pos = [k for k, r in ok.items() if r["positive"]]
    if len(pos) == len(ok): return "shared"
    if len(pos) == 1: return "one hand's"
    return "mixed"


def table(head, rows): return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def collect(reading, item, hands):
    rows = {}
    for grp in hands:
        gt, sc = load("gate", reading, item, grp), load("score", reading, item, grp)
        r = dict(gate=gt, score=sc, testable=bool(gt and gt.get("testable")), positive=(sc or {}).get("positive") if gt and gt.get("testable") else None)
        rows[grp] = r
    return rows


md = ["# T691 results\n"]
verd = {}
for item in "45":
    for reading in ("ZL3b", "IT2a"):
        rp = json.loads((R / f"repro_{reading}_{item}.json").read_text()) if (R / f"repro_{reading}_{item}.json").exists() else None
        md.append(f"## {ITEMS[item]}, {reading}\n")
        if rp: md.append("Pooled reproduction: `" + json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rp.items() if k not in ("A", "B")}) + "`\n")
        hands = [h for h in GROUPS if h != "A-1"]
        rows = collect(reading, item, GROUPS)
        main = {k: v for k, v in rows.items() if k != "A-1"}
        verd[(reading, item)] = verdict(main)
        md.append(f"Verdict over hands: **{verd[(reading, item)]}**.\n")
        tab = []
        for grp in GROUPS:
            r = rows[grp]; gt, sc = r["gate"], r["score"]
            if not gt: tab.append((NAME.get(grp, grp), "—", "—", "—", "—", "—", "—", "—", "—")); continue
            if gt.get("skipped"): tab.append((NAME.get(grp, grp), gt["lines"], "—", "—", "—", "untestable", gt["skipped"], "—", "—")); continue
            found, false = gt["found"], gt["false"]
            planted = sorted(round(x["plant_z"], 1) for x in gt["rows"]); nullz = sorted(round(x["null_z"], 1) for x in gt["rows"])
            pz = f"{planted[0]}..{planted[-1]} (median {planted[len(planted) // 2]})"
            if sc and sc.get("res"):
                v = val(item, sc)
                extra = ""
                if item == "4":
                    b, gp = sc["res"]["brk"], sc["res"]["gap"]
                    extra = f"in-line s5/s50 {b['s5']:.1f}/{b['s50']:.1f}; break call {b['call']}; gap {('%s z %.2f n %d' % (gp['verdict'], gp['z'], gp['n'])) if gp else 'none'}"
                else:
                    extra = f"lines {sc['res']['X']['lines']}"
                obs = (f"{v:.2f}", sc["positive"], extra)
            else:
                obs = ("—", "—", (sc or {}).get("note") or "not scored (untestable)")
            tab.append((NAME.get(grp, grp), gt["lines"], f"{found}/{gt['plants']}", pz, f"{false}/{gt['plants']}", "testable" if gt["testable"] else "untestable", *obs))
        md += table(["Hand", "Lines", "Plants found", "Planted z", "False", "Gate", "Observed z", "Positive", "Detail"], tab)
        md.append("")
    md.append("")
md.append("## Verdicts\n")
md += table(["Item", "ZL3b", "IT2a"], [(ITEMS[i], verd[("ZL3b", i)], verd[("IT2a", i)]) for i in "45"])
(R / "t691.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

# graph: per-hand value against threshold, two panels
W = 760
svg = g.Svg(W)
svg.text(16, 24, "Items 4 and 5 in each hand", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "ZL3b. Round marker: gate passed (plant found in 16 of 20). Cross: gate failed, value shown for reference.", size=10)
panels = [("4", "item 4: junction z across line breaks", 2.0, "stops below 2"), ("5", "item 5: opening-key combined z", 3.0, "no key below 3")]
hands = ["1", "2", "3", "5", "A-1"]
vals = {}
for item, *_ in panels:
    for h in hands:
        s = load("score", "ZL3b", item, h); gt = load("gate", "ZL3b", item, h)
        v = val(item, s) if s and s.get("res") else None
        vals[(item, h)] = (v, bool(gt and gt.get("testable")))
allv = [v for v, _ in vals.values() if v is not None] + [0, 4]
lo, hi = min(-3, min(allv) - 1), max(allv) + 1
X0, Y0, PW, PH = 80, 80, 270, 240
for pi, (item, title, thr, note) in enumerate(panels):
    x0 = X0 + pi * (PW + 80)
    xm, ym = g.axes(svg, x0, Y0, PW, PH, (0.4, len(hands) + .6), (lo, hi), title, "z", xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for i, h in enumerate(hands, 1):
        svg.text(xm(i), Y0 + PH + 14 + 0, "", size=10)
        svg.text(xm(i), Y0 + PH + 15, NAME.get(h, h).replace("A minus hand 1", "A-1"), size=11, fill=g.INK, anchor="middle")
    svg.line(x0, ym(thr), x0 + PW, ym(thr), g.WARN, 2)
    svg.text(x0 + PW - 4, ym(thr) - 5, f"threshold {thr:g} ({note})", size=10, fill=g.INK_SOFT, anchor="end")
    for i, h in enumerate(hands, 1):
        v, ok = vals[(item, h)]
        if v is None: svg.text(xm(i), ym(0) - 8, "no value", size=9, anchor="middle"); continue
        g.marker(svg, "circle" if ok else "cross", xm(i), ym(v), g.SERIES[0] if ok else g.SERIES[9], f"hand {h}: z {v:.2f}, gate {'passed' if ok else 'failed'}")
h = g.footnote(svg, ["ZL3b-n, hands from $H", "scripts/t691_hands.py, t389_panel item4 and item5 unchanged"], g.host_specs(), [], Y0 + PH + 60)
(R / "t691.svg").write_text(svg.finish(h)); print("wrote", R / "t691.svg")
