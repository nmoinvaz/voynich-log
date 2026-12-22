"""T820: controls, table, CSV and graph. Plan: results/t820/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t820_report.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|report"""
import csv, json, os, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402
import t666_report as R666  # noqa: E402
from t820_jobs import GENS, RATES, SECTIONS, SEEDS, plant_seeds  # noqa: E402

RES = HERE.parent / "results"
BAR, FRAC, TIE7 = 5, .8, 1.41
NAME = {"g1": "T666 w 0", "g2": "T666 w 2", "g3": "T683 before w 2 v 2"}
med = statistics.median


def load(out, L, name, s): return json.loads((out / "runs" / f"{L}_{name}_seed{s}.json").read_text())
def beside(out, L, name, s): return json.loads((out / "beside" / f"{L}_{name}_seed{s}.json").read_text())
def tag(g, r, bare=False): return f"{g}_p{r:g}" + ("_bare" if bare else "")


def t683_mi():
    """MI z per (section, seed) in T683's per-seed table for before, w 2, v 2."""
    rows = re.findall(r"^\| ([AB]) \| before \| 2 \| 2 \| (\d+) \| [\d.]+% \| [\d.]+% \| [\d.]+% \| (-?[\d.]+) \|", (RES / "t683/t683.md").read_text(), re.M)
    return {(L, int(s)): float(z) for L, s, z in rows}


def controls(out):
    md = ["# T820 controls (stage 1)", "", "Rate 0. Wrapped = the wrapper with no planting; bare = the generator's own class. Original = the run records in results/t666 and results/t683.", "",
          "| Generator | Section | Seed | Wrapped = original record | MI z beside equal | Wrapped = bare texts and beside | Eligible share |", "|---|---|---:|---|---|---|---:|"]
    ok, elig, orig = True, {}, t683_mi()
    for g in GENS:
        for L in SECTIONS:
            es = []
            for s in SEEDS:
                w, b = load(out, L, tag(g, 0), s), load(out, L, tag(g, 0, True), s)
                if g == "g3":
                    o = json.loads((RES / f"t683/runs/{L}_before_w2_v2_seed{s}.json").read_text()); keys = ("later", "all", "lines", "later_lines", "log", "pairs", "same", "recovered")
                    mi = round(beside(out, L, tag(g, 0), s)["mi_z"], 1) == orig[L, s]
                else:
                    wt = "w0" if g == "g1" else "w2"
                    o = json.loads((RES / f"t666/runs/{L}_{wt}_seed{s}.json").read_text()); keys = ("later", "all", "lines", "later_lines", "log", "pairs", "recovered")
                    ob, nb = beside(RES / "t666", L, wt, s), beside(out, L, tag(g, 0), s)
                    mi = all(abs(ob[k] - nb[k]) < 1e-9 for k in ("mi_z", "q above ch", "expected"))
                same_rec = all(w[k] == o[k] for k in keys)
                ft = lambda n: [(out / n / f"{L}_seed{s}{x}").read_text() for x in (".lines.jsonl", ".layout.json")]
                bare = ft(tag(g, 0)) == ft(tag(g, 0, True)) and beside(out, L, tag(g, 0), s) == beside(out, L, tag(g, 0, True), s) and all(w[k] == b[k] for k in keys)
                e = w["plant"]["eligible"] / w["plant"]["later"]; es.append(e)
                ok &= same_rec and mi and bare and w["plant"]["planted"] == 0
                md.append(f"| {g} | {L} | {s} | {'yes' if same_rec else 'NO'} | {'yes' if mi else 'NO'} | {'yes' if bare else 'NO'} | {e:.3f} |")
            elig[g + L] = med(es)
    md += ["", f"Controls 1 and 3 pass: {ok}"]
    (out / "controls.md").write_text("\n".join(md) + "\n")
    (out / "controls.json").write_text(json.dumps({"pass": ok}) + "\n"); (out / "eligible.json").write_text(json.dumps(elig, indent=1) + "\n")
    print("\n".join(md), elig)
    if not ok: sys.exit("control-failed")


def rows(out):
    ps, R = plant_seeds(), []
    for g in GENS:
        for L in SECTIONS:
            for r in RATES:
                for s in SEEDS:
                    x, b = load(out, L, tag(g, r), s), beside(out, L, tag(g, r), s)
                    p, (o7, e7) = x["plant"], x["seven"]["all seven"]
                    R.append(dict(generator=g, section=L, rate_pct=r, seed=s, plant_seed=ps[g, L, r, s], later_lines=p["later"], eligible=p["eligible"], planted=p["planted"],
                                  changed=p["changed"], realized_pct=round(100 * p["planted"] / p["later"], 3), mi_z=round(b["mi_z"], 3), same_open=round(b["open"], 3),
                                  q_above_ch=b["q above ch"], q_expected=round(b["expected"], 3), q_ratio=round(b["q above ch"] / b["expected"], 3) if b["expected"] else "",
                                  seven_obs=o7, seven_exp=round(e7, 2), seven_oe=round(o7 / e7, 3), pairs=x["pairs"]))
    return R


def report(out):
    assert json.loads((out / "controls.json").read_text())["pass"], "control-failed"
    v, _ = R666.voynich()
    R = rows(out)
    with open(out / "t820.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(R[0])); w.writeheader(); w.writerows(R)
    M = {}
    for g in GENS:
        for L in SECTIONS:
            for r in RATES:
                rs = [x for x in R if (x["generator"], x["section"], x["rate_pct"]) == (g, L, r)]
                M[g, L, r] = {"mi_z": med(x["mi_z"] for x in rs), "over": sum(x["mi_z"] > BAR for x in rs), "over_frac": sum(x["mi_z"] > FRAC * v[L]["mi_z"] for x in rs),
                              "seven": med(x["seven_oe"] for x in rs), "q": med(x["q_ratio"] for x in rs if x["q_ratio"] != ""), "realized": med(x["realized_pct"] for x in rs),
                              "changed": med(100 * x["changed"] / x["later_lines"] for x in rs), "min": min(x["mi_z"] for x in rs), "max": max(x["mi_z"] for x in rs)}
    first = lambda g, L, ok: next((r for r in RATES if ok(M[g, L, r])), None)
    S = {(g, L): {"tie": first(g, L, lambda m: m["seven"] >= TIE7), "tie_q": first(g, L, lambda m: m["q"] >= v[L]["ratio"]), "clear": first(g, L, lambda m: m["over"] >= 4),
                  "clear_frac": first(g, L, lambda m: m["over_frac"] >= 4)} for g in GENS for L in SECTIONS}
    c2 = all(M[g, L, 0]["realized"] == 0 and all(M[g, L, r]["realized"] > 0 for r in RATES if r) and
             all(abs(M[g, L, r]["realized"] - r) <= .25 * r for r in RATES if r >= 5) for g in GENS for L in SECTIONS)
    f1 = lambda x: "-" if x is None else f"{x:.1f}"
    md = ["# T820 · Could the opening-tie statistic see a tie in generated text?", "",
          "Exploratory, after the F764 and F777 verdicts. Plan: [plan.md](plan.md). Controls: [controls.md](controls.md). Data: [t820.csv](t820.csv), seeds: [seeds.csv](seeds.csv).", "",
          f"Control 2 (planted counts, realized rate within 25% of the target for rates >= 5, none at 0): **{'pass' if c2 else 'FAIL'}**.", "",
          f"## Median MI z per planted rate (bar {BAR}; 0.8 of Voynich {f1(FRAC * v['A']['mi_z'])} A, {f1(FRAC * v['B']['mi_z'])} B)", "",
          "| Generator | Section | " + " | ".join(f"{r}%" for r in RATES) + " | Voynich |", "|---|---|" + "---:|" * (len(RATES) + 1)]
    for g in GENS:
        for L in SECTIONS:
            md.append(f"| {NAME[g]} | {L} | " + " | ".join(f"{M[g, L, r]['mi_z']:.1f}" for r in RATES) + f" | {v[L]['mi_z']:.1f} |")
    md += ["", "## Seeds of 5 with MI z above the bar", "", "| Generator | Section | " + " | ".join(f"{r}%" for r in RATES) + " |", "|---|---|" + "---:|" * len(RATES)]
    for g in GENS:
        for L in SECTIONS: md.append(f"| {NAME[g]} | {L} | " + " | ".join(str(M[g, L, r]["over"]) for r in RATES) + " |")
    md += ["", f"## Tie size reached (pooled seven-pair O/E, target {TIE7}; q above ch ratio, target {v['A']['ratio']:.2f} A, {v['B']['ratio']:.2f} B)", "",
           "| Generator | Section | " + " | ".join(f"{r}%" for r in RATES) + " |", "|---|---|" + "---:|" * len(RATES)]
    for g in GENS:
        for L in SECTIONS: md.append(f"| {NAME[g]} | {L} | " + " | ".join(f"{M[g, L, r]['seven']:.2f} / {M[g, L, r]['q']:.2f}" for r in RATES) + " |")
    md += ["", "Cells: seven-pair O/E / q above ch ratio, medians over five seeds. Realized planted share of later lines and the share that changed the opener are in the CSV.", "",
           "## Verdict inputs", "", "| Generator | Section | R*: seven-pair O/E reaches 1.41 | R*: q above ch reaches Voynich ratio | Smallest rate with MI z above 5 in 4 of 5 seeds | Smallest rate with MI z above 0.8 of Voynich in 4 of 5 |", "|---|---|---:|---:|---:|---:|"]
    p = lambda x: "not reached" if x is None else f"{x}%"
    for g in GENS:
        for L in SECTIONS:
            s = S[g, L]; md.append(f"| {NAME[g]} | {L} | {p(s['tie'])} | {p(s['tie_q'])} | {p(s['clear'])} | {p(s['clear_frac'])} |")
    reached = all(S[k]["tie"] is not None for k in S)
    holds = reached and all(M[g, L, S[g, L]["tie"]]["over"] >= 4 for g, L in S)
    if not c2: verdict = "control-failed"
    elif not reached: verdict = "undecided"
    else: verdict = "favored" if holds else "refuted"
    md += ["", f"Verdict by the plan's rule: **{verdict}**."]
    (out / "table.md").write_text("\n".join(md) + "\n"); (out / "summary.json").write_text(json.dumps({"verdict": verdict, "c2": c2, "S": {f"{g}{L}": s for (g, L), s in S.items()},
        "M": {f"{g}{L}{r}": m for (g, L, r), m in M.items()}}, indent=1) + "\n")
    print("\n".join(md)); graph(R, M, v, verdict, out)


def graph(R, M, v, call, out):
    svg = dg.Svg(1100)
    dg.caption(svg, 16, 24, "Opening tie (MI z) against the planted copy rate, three generators", "Dots: seeds 980-984. Lines: median. Dashed: Voynich MI z and 0.8 of it. Dotted: 5, the refutation bar.")
    dg.legend(svg, 1084, 60, [(NAME[g], dg.SERIES[i]) for i, g in enumerate(GENS)] + [("Voynich", dg.SERIES[9])])
    top, W, H = 100, 360, 260
    hi = max(max(x["mi_z"] for x in R), v["A"]["mi_z"]) + 2
    lo = min(-2, min(x["mi_z"] for x in R) - 1)
    for i, L in enumerate(SECTIONS):
        x0 = 80 + i * 520
        svg.text(x0, top - 10, f"Section {L}", 12, dg.INK, weight="bold")
        X, Y = dg.axes(svg, x0, top, W, H, (-1, 31), (lo, hi), "planted rate (% of later line openings)", "opening tie (MI z)", xfmt=lambda t: f"{t:g}", yfmt=lambda t: f"{t:g}")
        for val, dash, label in ((v[L]["mi_z"], "6 4", f"Voynich {v[L]['mi_z']:.1f}"), (FRAC * v[L]["mi_z"], "6 4", f"0.8 of it {FRAC * v[L]['mi_z']:.1f}"), (BAR, "2 3", "5")):
            svg.add(f'<line x1="{x0}" y1="{Y(val):.1f}" x2="{x0 + W}" y2="{Y(val):.1f}" stroke="{dg.SERIES[9]}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
            svg.text(x0 + W + 4, Y(val) + 4, label, 10, tabular=True)
        for k, g in enumerate(GENS):
            col = dg.SERIES[k]
            pts = [(X(r), Y(M[g, L, r]["mi_z"])) for r in RATES]
            svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{col}" stroke-width="2"/>')
            for r in RATES:
                for j, x in enumerate(y for y in R if (y["generator"], y["section"], y["rate_pct"]) == (g, L, r)):
                    dg.marker(svg, "circle", X(r) - 6 + 3 * j + 4 * k, Y(x["mi_z"]), col, f"{NAME[g]}, {L}, {r}%, seed {x['seed']}: MI z {x['mi_z']:.1f}")
        dg.better_hint(svg, x0, top, W, H, "inside", label="stronger tie")
    height = dg.footnote(svg, ["scripts/t820_plant.py wrapping t666_glance.py, t683_glance.py", "scorer t649_report.beside", "Voynich: T606 (ZL3b)", f"verdict {call}"],
                         dg.host_specs(), [], top + H + 50, "github.com/nmoinvaz/voynich-log")
    (out / "t820.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, stage = Path(sys.argv[5]).resolve(), sys.argv[7]
    {"controls": controls, "report": report}[stage](out)
