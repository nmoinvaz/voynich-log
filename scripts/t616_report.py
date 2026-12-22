"""T616: score the variants, apply the rule, draw the graph. Plan: results/t616/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t616_report.py REPO BIBLES WORK DL OUTDIR SLOTDL control|report"""
import json, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t606_pair_scorecard as Q  # noqa: E402
import data_graphs as dg  # noqa: E402
from t616_line_start import SEEDS, VARIANTS  # noqa: E402

G, SC, T448 = Q.G, Q.SC, Q.G.T448
med = statistics.median
GLYPHS = ("y", "t", "s", "q", "ch")
# T611's "All" rows: share of words beginning with the glyph that open a line
T611 = {"A": {"y": .3281, "t": .3860, "ch": .0369}, "B": {"y": .3652, "t": .4101, "ch": .0178}}


def opening_share(lines, g):
    words = sum(w[0] == g for ln in lines for w in ln)
    return sum(ln[0][0] == g for ln in lines) / words if words else None


def line_starts(T):
    paras = [para for pg in T for para in pg]
    every = [ln for para in paras for ln in para]
    out = {g: opening_share(every, g) for g in GLYPHS}
    out["y_first"] = opening_share([para[0] for para in paras], "y")
    out["y_later"] = opening_share([ln for para in paras for ln in para[1:]], "y")
    out["general"] = len(every) / sum(map(len, every))
    return out


def traits(T, lines, paras, L):
    o, sh = G.openings(paras, L), Q.shlead(lines)
    return {**line_starts(T), "open": o["open"], "mi_z": o["mi_z"], "sh": sh["d"], "shn": sh["n"]}


def voynich():
    zl = G.voy_lines(G.M.vx.REPO / "voynich_20261028/data/ZL3b-n.txt")
    hdr, rows = G.headers(G.M.vx.REPO), G.zl_lines(G.M.vx.REPO)
    return {L: traits(SC.structure(L), [l for l in zl if l[0] == L], G.Q.T.build(rows, L, hdr), L) for L in "AB"}


def scorer_control(out, V):
    stored = json.loads((Q.RES / "t606/t606.json").read_text())["voynich"]
    md = ["## T616 scorer control", "", "| Section | Value | Stored | Here | Equal |", "|---|---|---:|---:|---|"]
    ok = True
    for L in "AB":
        for name, want, got, d in (*((k, stored[L][k], V[L][k], 6) for k in ("open", "mi_z", "sh")),
                                   ("y share (T606)", stored[L]["yshare"], V[L]["y"], 6),
                                   *((f"{g} share (T611)", v, V[L][g], 4) for g, v in T611[L].items())):
            same = round(got, d) == round(want, d); ok &= same
            md.append(f"| {L} | {name} | {want:.{d}f} | {got:.{d}f} | {'yes' if same else 'NO'} |")
    (out / "control_scorer.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    return ok


FIELDS = [("y", "y line-start share", "{:.1%}"), ("y_first", "y, paragraph line 1", "{:.1%}"),
          ("y_later", "y, later lines", "{:.1%}"), ("general", "general line-start share", "{:.1%}"),
          ("t", "t share", "{:.1%}"), ("s", "s share", "{:.1%}"), ("q", "q share", "{:.1%}"), ("ch", "ch share", "{:.1%}"),
          ("sh", "sh lead-in", "{:+.3f}"), ("shn", "sh line-initial words", "{:.0f}"), ("open", "same-opening O/E", "{:.2f}"),
          ("mi_z", "opening MI z", "{:.1f}"), ("edge", "edge excess (gates)", "{:+.3f}"), ("types", "types per 10k", "{:,.0f}"),
          ("single", "singletons", "{:.1%}"), ("misses", "T448 misses", "{:g}"), ("recovered", "reader", "{:.2%}")]


def flat(x):
    """The measures of one text from its run record."""
    return {"edge": x["gates"]["edge"], "types": x["t448"]["types"], "single": x["gates"]["single"],
            "misses": len(x["misses"]), "miss_list": x["misses"], "recovered": x["recovered"]}


def graph(res, out):
    svg = dg.Svg(900)
    dg.caption(svg, 16, 24, "Share of y-words that open a line, by how the first word is spelled",
               "Dots: seeds 1040-1044. Bar: median. No variant comes near the manuscript (red line).")
    dg.legend(svg, 884, 56, [("model text", dg.SERIES[0]), ("its general line-start share", dg.SERIES[-1]),
                             ("Voynich y share", dg.SERIES[7])])
    names = {"v0": "v0 as is", "v1": "v1 no junction", "v2": "v2 as after -y", "v1c": "v1c card only"}
    top = 80
    for L in "AB":
        svg.text(80, top - 6, f"Section {L}", 12, dg.INK, weight="bold")
        X, Y = dg.axes(svg, 80, top, 720, 220, (-.5, 3.5), (0, .4), "variant of the first word of a line",
                       "y-words opening a line (share)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0%}")
        voy = res["voynich"][L]
        svg.line(80, Y(voy["y"]), 800, Y(voy["y"]), dg.SERIES[7], 2)
        svg.text(804, Y(voy["y"]) + 4, f"{voy['y']:.1%}", 11, tabular=True)
        for i, v in enumerate(VARIANTS):
            xs = [res["runs"][L][v][str(s)] for s in SEEDS]
            svg.text(X(i), top + 236, names[v], 11, anchor="middle")
            general, mid = med(x["general"] for x in xs), res["medians"][L][v]["y"]
            svg.line(X(i) - 50, Y(general), X(i) + 50, Y(general), dg.SERIES[-1], 2)
            svg.line(X(i) - 22, Y(mid), X(i) + 22, Y(mid), dg.SERIES[0], 3)
            for k, x in enumerate(xs):
                dg.marker(svg, "circle", X(i) - 14 + 7 * k, Y(x["y"]), dg.SERIES[0],
                          f"{v} {L} seed {SEEDS[k]}: {x['y']:.1%} (general {x['general']:.1%})")
            svg.text(X(i), Y(min(x["y"] for x in xs)) + 20, f"{mid:.1%}", 11, anchor="middle", tabular=True)
        if L == "A":
            dg.callout(svg, X(2), Y(res["medians"][L]["v2"]["y"]), "v2 on A: up, still below general", dx=60, dy=-50)
        top += 310
    height = dg.footnote(svg, ["scripts/t616_line_start.py, t616_report.py", "T595 scribes on the Latin Bible", "ZL3b"],
                         dg.host_specs(), [], top - 30, "github.com/nmoinvaz/voynich-log")
    (out / "t616.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, stage = Path(sys.argv[5]).resolve(), sys.argv[7]
    Q.SH.setup()
    V = voynich()
    if not scorer_control(out, V): sys.exit("control-failed")
    if stage == "control": sys.exit()

    records = {L: json.loads((out / f"runs_{L}.json").read_text()) for L in "AB"}
    res = {"seeds": list(SEEDS), "voynich": {}, "runs": {}, "medians": {}}
    bad, same_v1 = [], []
    for L in "AB":
        res["voynich"][L] = {**V[L], **flat({**records[L]["voynich"], "misses": [], "recovered": float("nan")})}
        res["runs"][L], res["medians"][L] = {}, {}
        for v in VARIANTS:
            res["runs"][L][v] = {}
            for s in SEEDS:
                x = records[L][f"{v}_seed{s}"]
                if "undecodable" in x or not x["sound"]: bad.append(f"{L} {v} {s}"); continue
                T = G.load(out / v / f"{L}_seed{s}")
                lines, paras = G.view(T, L)
                res["runs"][L][v][str(s)] = {**traits(T, lines, paras, L), **flat(x), "line_start_calls": x["line_start_calls"], "lines": x["lines"]}
                print(L, v, s, flush=True)
            xs = list(res["runs"][L][v].values())
            res["medians"][L][v] = {k: (med(have) if len(have := [x[k] for x in xs if x[k] is not None]) >= 3 else None)
                                    for k, _, _ in FIELDS} if xs else {}
        same_v1 += [(out / "v1" / f"{L}_seed{s}.{e}").read_bytes() == (out / "v0" / f"{L}_seed{s}.{e}").read_bytes()
                    for s in SEEDS for e in ("lines.jsonl", "layout.json")]
    res["v1_files_identical_to_v0"] = [sum(same_v1), len(same_v1)]

    M = res["medians"]
    checks = {}
    for v in ("v1", "v2"):
        checks[v] = {L: {"within_25": abs(M[L][v]["y"] - V[L]["y"]) <= .25 * V[L]["y"],
                         "misses_no_worse": M[L][v]["misses"] <= M[L]["v0"]["misses"],
                         "above_general": M[L][v]["y"] > M[L][v]["general"]} for L in "AB"}
    res["checks"] = checks
    res["verdict"] = ("control-failed" if bad else
                      "favored" if any(all(c["within_25"] and c["misses_no_worse"] for c in x.values()) for x in checks.values()) else
                      "refuted" if not any(c["above_general"] for x in checks.values() for c in x.values()) else "undecided")
    (out / "t616.json").write_text(json.dumps(res, indent=1) + "\n")

    fmt = lambda f, x: "-" if x is None or x != x else f.format(x)
    md = ["# T616: how he begins a line", "",
          "T595's pair, seeds 1040-1044, medians. Plan: plan.md. Line-start share: of the words beginning with the glyph, "
          "the share that open a line.", "", f"Verdict: **{res['verdict']}**.", "",
          f"v1 files identical to v0: {sum(same_v1)} of {len(same_v1)}."]
    for L in "AB":
        md += ["", f"## Section {L}", "", "| Measure | Voynich | " + " | ".join(VARIANTS) + " |", "|---|---:|" + "---:|" * len(VARIANTS)]
        md += [f"| {name} | {fmt(f, res['voynich'][L].get(k))} | " + " | ".join(fmt(f, M[L][v][k]) for v in VARIANTS) + " |"
               for k, name, f in FIELDS]
    md += ["", "## Rule", "", "| Variant | Section | y share within 25% | Misses no worse than v0 | Above general share |", "|---|---|---|---|---|"]
    md += [f"| {v} | {L} | " + " | ".join("yes" if b else "no" for b in c.values()) + " |" for v, x in checks.items() for L, c in x.items()]
    md += ["", "## T448 misses by seed", "", "| Section | Variant | " + " | ".join(map(str, SEEDS)) + " |", "|---|---|" + "---|" * len(SEEDS)]
    md += [f"| {L} | {v} | " + " | ".join(", ".join(res["runs"][L][v][str(s)]["miss_list"]) or "none" for s in SEEDS) + " |"
           for L in "AB" for v in VARIANTS]
    md += ["", "![y line-start share per variant and section](t616.svg)", "", "## Notes (written after the numbers; exploratory)", "",
           "- y-words open 14.8% of the manuscript's A lines (231 of 1,557) and 14.4% of its B lines (355 of 2,466). In v0 they open about 2% of model lines.",
           "- The plan expected v2 not to raise y on A. It did, from 7.0% to 10.7%. The count of one y entry in gamma1 ignored how often its letter (s) comes up. It stays below the general share.",
           "- On B, v2 is v0 with other random draws, as the plan said: gamma1 is not on that desk.",
           "- Dropping the glance at line starts (v1c) changes y little, so the glance is not what keeps y out.",
           "- These variants change only how the first word is spelled. None of them tests a different word choice, an added stroke, or a form used only at line starts.",
           "- v0 on these seeds misses a median 4 T448 traits on A (T595, seeds 980-984: 2)."]
    (out / "t616.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    graph(res, out)
