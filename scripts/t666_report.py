"""T666: gate on the controls, apply the rule, draw MI z against w. Plan: results/t666/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t666_report.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|report"""
import json, os, statistics, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
import t658_screen as S658  # noqa: E402
from t549_glance_habits import load as saved  # noqa: E402
from t649_openers import BAND, GLYPHS, SEEDS, close_to, counts, later, share, targets  # noqa: E402
from t666_glance import LEAN, PAIRS, WEIGHTS, paragraphs, tag  # noqa: E402

SC, RES, MI_FLOOR, MI_FRAC = T448.SC, HERE.parent / "results", 5, .8
FREE = [w for w in WEIGHTS if w]
ORDERED = [(a, b) for a, bs in LEAN.items() for b in bs]
med = statistics.median


def load(out, L, name, seed): return json.loads((out / "runs" / f"{L}_{name}_seed{seed}.json").read_text())
def beside(out, L, name, seed): return json.loads((out / "beside" / f"{L}_{name}_seed{seed}.json").read_text())
def save(path, x): path.write_text(json.dumps(x, indent=1) + "\n")


def voynich():
    """The manuscript's numbers as T649 reports them."""
    t649, t606 = json.loads((RES / "t649/t649.json").read_text()), json.loads((RES / "t606/t606.json").read_text())["voynich"]
    v = {L: {"mi_z": t606[L]["mi_z"], "open": t606[L]["open"], **t649["voynich_q_ch"][L]} for L in "AB"}
    for L in "AB": v[L]["ratio"] = v[L]["q above ch"] / v[L]["expected"]
    return v, t649


def glance_ok(x): return x["sees_above"] and not x["log"].get("first thought differs", 0)


def text_ok(x): return "undecodable" not in x and x["reads_back"] and x["tally_agrees"] and x["starts_seen"] == x["later_lines"]


def controls(out, repo):
    md, ok = ["# T666 controls", "", "## 1, 2, 3. w = 0 is T649's arm c", "",
              "| Section | Seed | Lines | Layout | Record as T649's | Reads back | Openers misread | Tally agrees | Sees the line above |",
              "|---|---:|---|---|---|---:|---:|---|---|"], True
    for L in "AB":
        for s in SEEDS:
            x, old = load(out, L, "w0", s), json.loads((RES / f"t649/runs/{L}_c_seed{s}.json").read_text())
            same = all(x[k] == old[k] for k in ("later", "all", "log", "misses", "recovered", "lines", "t448"))
            good = all(x["identical"]) and same and text_ok(x) and glance_ok(x)
            ok &= good
            md.append(f"| {L} | {s} | {'identical' if x['identical'][0] else 'DIFFER'} | {'identical' if x['identical'][1] else 'DIFFERS'} | "
                      f"{'yes' if same else 'NO'} | {x['recovered']:.2%}{'' if x['reads_back'] else ' FAIL'} | {x['log']['opener misread']} | "
                      f"{'yes' if x['tally_agrees'] else 'NO'} | {'yes' if x['sees_above'] else 'NO'} |")
    md += ["", "## 3, 4. Made-up tables, seed 980", "",
           "Every word may also open with o, d, q, ch or sh. Count: adjacent lines in a paragraph whose openers form one of the seven pairs.", "",
           "| Section | w | Seven pairs | Later lines | Thoughts set aside | First thought not reproduced | Sees the line above | Raised |",
           "|---|---:|---:|---:|---:|---:|---|---|"]
    for L in "AB":
        x0, x2 = load(out, L, tag(0, True), 980), load(out, L, tag(2, True), 980)
        up = x2["pairs"] > x0["pairs"]
        ok &= up and glance_ok(x0) and glance_ok(x2)
        for w, x in ((0, x0), (2, x2)):
            md.append(f"| {L} | {w} | {x['pairs']} | {x['later_lines']} | {x['log'].get('set aside', 0)} | {x['log'].get('first thought differs', 0)} | "
                      f"{'yes' if x['sees_above'] else 'NO'} | {('yes' if up else 'NO') if w else ''} |")
    md += ["", f"Controls pass: {ok}"]
    (out / "controls.md").write_text("\n".join(md) + "\n"); save(out / "controls.json", {"pass": ok}); print("\n".join(md))
    if not ok: sys.exit("control-failed")


def seven(T):
    """Observed and T658's exact expected counts of each of the seven pairs."""
    paras = ["".join(S658.classify(g) for g in p) for p in paragraphs(T)]
    exp = S658.means(paras)
    obs = {k: sum(1 for p in paras for ab in zip(p, p[1:]) if ab == k) for k in exp}
    code = {(a, b): (S658.classify(a), S658.classify(b)) for a, b in ORDERED}
    out = {f"{a}>{b}": (obs.get(code[a, b], 0), float(exp.get(code[a, b], Fraction(0)))) for a, b in ORDERED}
    out["all seven"] = (sum(o for o, _ in out.values()), sum(e for _, e in out.values()))
    return out


def per_seed(x, b, want, v):
    sh = {g: share(c) for g, c in x["later"].items()}
    ratio = b["q above ch"] / b["expected"] if b["expected"] else None
    flags = {"shares": all(close_to(sh[g], want[g]) for g in GLYPHS), "mi": b["mi_z"] >= MI_FRAC * v["mi_z"],
             "ratio": ratio is not None and close_to(ratio, v["ratio"])}
    return {"shares": sh, "mi_z": b["mi_z"], "open": b["open"], "q above ch": b["q above ch"], "expected": b["expected"], "ratio": ratio,
            "ch above q": b["ch above q"], "expected reverse": b["expected reverse"], "flags": flags, "pass": all(flags.values())}


def report(out, repo):
    v, t649 = voynich()
    kept = t649["held_by_t595"]
    c_held = {L: [k for k, n in t649["medians"][L]["c"]["in_band"].items() if n >= 3] for L in "AB"}
    want = {L: {g: k / n for g, (k, n) in targets(L).items()} for L in "AB"}
    R, M, bad = {}, {L: {} for L in "AB"}, []
    for L in "AB":
        for w in WEIGHTS:
            name, rows = tag(w), []
            for s in SEEDS:
                x = load(out, L, name, s)
                if "undecodable" in x or not (text_ok(x) and glance_ok(x)): bad.append(f"{L} w{w:g} {s}"); continue
                T = saved(out / name / f"{L}_seed{s}")
                assert {g: list(c) for g, c in counts(later(T)).items()} == x["later"], (L, w, s)
                rows.append({"seed": s, **per_seed(x, beside(out, L, name, s), want[L], v[L]), "seven": seven(T), "in_band": [k for k in T448.KEYS if k not in x["misses"]],
                             "log": x["log"], "later_lines": x["later_lines"], "lines": x["lines"], "recovered": x["recovered"]})
            R[L, w] = rows
            in_band = {k: sum(k in r["in_band"] for r in rows) for k in T448.KEYS}
            M[L][w] = {"n": len(rows), "passing": sum(r["pass"] for r in rows), "flags": {f: sum(r["flags"][f] for r in rows) for f in ("shares", "mi", "ratio")},
                       "shares": {g: med(r["shares"][g] for r in rows) for g in GLYPHS}, "in_band": in_band,
                       "held": all(in_band[k] >= 3 for k in kept[L]), "held_of": sum(in_band[k] >= 3 for k in kept[L]),
                       "held_vs_c": all(in_band[k] >= 3 for k in c_held[L]), "held_vs_c_of": sum(in_band[k] >= 3 for k in c_held[L]),
                       **{k: med(r[k] for r in rows) for k in ("mi_z", "open", "q above ch", "expected", "ratio", "ch above q", "expected reverse")},
                       "seven": {p: [med(r["seven"][p][0] for r in rows), med(r["seven"][p][1] for r in rows), med(r["seven"][p][0] / r["seven"][p][1] for r in rows)]
                                 for p in rows[0]["seven"]} if rows else {},
                       "log": {**{k: med(r["log"].get(k, 0) / r["later_lines"] for r in rows) for k in ("glance weighed", "set aside", "respelled")},
                               "paired": med(r["seven"]["all seven"][0] / r["later_lines"] for r in rows)},
                       "recovered": min(r["recovered"] for r in rows) if rows else None}
    failed_w = {w for w in FREE if any(b.startswith(f"{L} w{w:g} ") for b in bad for L in "AB")}
    can = [w for w in FREE if w not in failed_w and all(M[L][w]["passing"] >= 4 and M[L][w]["held"] for L in "AB")]
    cannot = all(M[L][w]["mi_z"] <= MI_FLOOR for w in FREE for L in "AB" if M[L][w]["n"])
    call = "control-failed" if any(b.split()[1] == "w0" for b in bad) or failed_w == set(FREE) else "can" if can else "cannot" if cannot else "partial"
    loose = [w for w in FREE if w not in failed_w and all(M[L][w]["passing"] >= 4 and M[L][w]["held_vs_c"] for L in "AB")]
    save(out / "t666.json", {"seeds": list(SEEDS), "weights": list(WEIGHTS), "verdict": call, "can_at": can, "bad": bad, "voynich": v, "targets": want,
                             "held_by_t595": kept, "held_by_c": c_held, "loose_can_at": loose, "medians": {L: {str(w): M[L][w] for w in WEIGHTS} for L in "AB"},
                             "seeds_detail": {f"{L} {w:g}": R[L, w] for L in "AB" for w in WEIGHTS}})
    pc, f1, f2 = "{:.1%}".format, "{:.1f}".format, "{:.2f}".format
    md = ["# T666: can a scribe who glances at the opener above also make the opening tie?", "",
          "T649's arm c (seeds 980-984) with a glance at the opener of the line above. Plan: plan.md. Controls: controls.md. w 0 is T649's arm c.", "",
          f"Verdict: **{call}**." + (f" Passing at w {', '.join(f'{w:g}' for w in can)}." if can else "") + (f" Failed texts: {', '.join(bad)}." if bad else ""), "",
          "A seed passes when all three later-line shares are within 20% of the manuscript's, MI z is at least 0.8 of the manuscript's, "
          "and q above ch over its expectation is within 20% of the manuscript's ratio. Shares in bold are within 20%.", "",
          "## Rule", "",
          "| Section | w | y | t | ch | MI z | q above ch, ratio | Seeds: shares | MI z | ratio | all | Fitted traits held |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        md.append(f"| {L} | Voynich | {pc(want[L]['y'])} | {pc(want[L]['t'])} | {pc(want[L]['ch'])} | {f1(v[L]['mi_z'])} | {f2(v[L]['ratio'])} | - | - | - | - | - |")
        for w in WEIGHTS:
            m = M[L][w]
            cell = lambda g: f"**{pc(m['shares'][g])}**" if close_to(m["shares"][g], want[L][g]) else pc(m["shares"][g])
            md.append(f"| {L} | {w:g} | {cell('y')} | {cell('t')} | {cell('ch')} | {f1(m['mi_z'])} | {f2(m['ratio'])} | {m['flags']['shares']} | {m['flags']['mi']} | "
                      f"{m['flags']['ratio']} | {m['passing']} | {m['held_of']} of {len(kept[L])} |")
    md += ["", f"Medians over five seeds; seed columns count seeds of 5. MI z floor for a pass: {f1(MI_FRAC * v['A']['mi_z'])} in A, {f1(MI_FRAC * v['B']['mi_z'])} in B. "
           f"Ratio bands: {f2(v['A']['ratio'] * (1 - BAND))}-{f2(v['A']['ratio'] * (1 + BAND))} in A, {f2(v['B']['ratio'] * (1 - BAND))}-{f2(v['B']['ratio'] * (1 + BAND))} in B. "
           f"\"Cannot\" needs every w > 0 at median MI z of {MI_FLOOR} or less in both sections.", "",
           f"Fitted traits held: of the {len(kept['A'])} (A) and {len(kept['B'])} (B) T448 traits T595's own texts hold on at least 3 of 5 seeds, how many this w still holds (T649's count).", "",
           "Beside, deciding nothing: against the traits T649's arm c held (" + ", ".join(f"{L} {len(c_held[L])}" for L in "AB") + "), "
           + "; ".join(f"{L}: " + ", ".join(f"w {w:g} {M[L][w]['held_vs_c_of']}" for w in WEIGHTS) for L in "AB")
           + f". Under that reading the rule would pass at: {', '.join(f'w {w:g}' for w in loose) or 'no w'}.", "",
           "## Per seed", "", "| Section | w | Seed | y | t | ch | MI z | q above ch | Expected | Ratio | Pass |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for L in "AB":
        for w in WEIGHTS:
            for r in R[L, w]:
                md.append(f"| {L} | {w:g} | {r['seed']} | " + " | ".join(pc(r["shares"][g]) for g in GLYPHS) + f" | {f1(r['mi_z'])} | {r['q above ch']} | {f1(r['expected'])} | "
                          f"{f2(r['ratio']) if r['ratio'] is not None else '-'} | {'yes' if r['pass'] else 'no'} |")
    md += ["", "## The seven pairs", "",
           "Observed over T658's exact mean (first, second and last lines of each paragraph fixed, middle lines exchangeable), medians over seeds. "
           "T658's manuscript ratios pool A and B and are given for scale only.", "",
           "| Section | w | " + " | ".join(f"{a}>{b}" for a, b in ORDERED) + " | All seven, count | Expected | O/E |", "|---|---:|" + "---:|" * (len(ORDERED) + 3)]
    zl = {"y>o": 1.272, "y>d": 1.280, "o>q": 1.392, "d>q": 1.361, "s>q": 1.260, "q>ch": 1.698, "q>sh": 1.635}
    md.append("| A+B | ZL3b (T658) | " + " | ".join(f2(zl[f"{a}>{b}"]) for a, b in ORDERED) + " | - | - | - |")
    for L in "AB":
        for w in WEIGHTS:
            s = M[L][w]["seven"]
            md.append(f"| {L} | {w:g} | " + " | ".join(f2(s[f"{a}>{b}"][2]) for a, b in ORDERED) + f" | {s['all seven'][0]:g} | {f1(s['all seven'][1])} | {f2(s['all seven'][2])} |")
    md += ["", "## Traits the glance does not aim at", "", "| Section | w | Same opening O/E | ch above q | Expected |", "|---|---:|---:|---:|---:|"]
    for L in "AB":
        md.append(f"| {L} | Voynich | {f2(v[L]['open'])} | {v[L]['ch above q']} | {f1(v[L]['expected reverse'])} |")
        md += [f"| {L} | {w:g} | {f2(M[L][w]['open'])} | {M[L][w]['ch above q']:g} | {f1(M[L][w]['expected reverse'])} |" for w in WEIGHTS]
    md += ["", "## What he did", "",
           "Shares of later lines. Weighed: the first thought did not pair but some option did. Set aside: he drew again. "
           "Respelled: T649's tally changed the opener. Paired: the written opener makes one of the seven pairs with the opener above.", "",
           "| Section | w | Weighed | Set aside | Respelled | Paired | Lines | Reader, lowest |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        for w in WEIGHTS:
            m = M[L][w]; lg = m["log"]
            md.append(f"| {L} | {w:g} | {pc(lg['glance weighed'])} | {pc(lg['set aside'])} | {pc(lg['respelled'])} | {pc(lg['paired'])} | "
                      f"{med(r['lines'] for r in R[L, w]):g} | {m['recovered']:.2%} |")
    md += ["", "## The 12 T448 traits, seeds of 5 in band", "", "| Trait | " + " | ".join(f"{L} w{w:g}" for L in "AB" for w in WEIGHTS) + " |", "|---|" + "---:|" * 8]
    md += [f"| {SC.LABEL[k]}{' *' if k in kept['A'] or k in kept['B'] else ''} | " + " | ".join(str(M[L][w]["in_band"][k]) for L in "AB" for w in WEIGHTS) + " |" for k in T448.KEYS]
    md += ["", "Starred: held by T595's own texts in A or B (" + "; ".join(f"{L}: {', '.join(kept[L])}" for L in "AB") + ").", "", "![MI z against w](t666.svg)"]
    notes = out / "notes.md"
    if notes.exists(): md += ["", notes.read_text().rstrip()]
    (out / "t666.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    graph(R, M, v, call, out)


def graph(R, M, v, call, out):
    svg = dg.Svg(1100)
    dg.caption(svg, 16, 24, "Opening tie (MI z) against the glance weight w, T649's scribe, arm c",
               "Dots: seeds 980-984. Line: median. Dashed: the manuscript's MI z and 0.8 of it (the pass floor). Dotted: 5, the cannot line.")
    dg.legend(svg, 1084, 60, [("model text", dg.SERIES[0]), ("Voynich", dg.SERIES[9])])
    top, W, H, hi = 100, 360, 260, 17
    lo = min(-2, min(r["mi_z"] for rows in R.values() for r in rows) - 1)
    for i, L in enumerate("AB"):
        x0 = 80 + i * 520
        svg.text(x0, top - 10, f"Section {L}", 12, dg.INK, weight="bold")
        X, Y = dg.axes(svg, x0, top, W, H, (-.25, 2.25), (lo, hi), "glance weight w", "opening tie (MI z)", xfmt=lambda t: f"{t:g}", yfmt=lambda t: f"{t:g}")
        for val, dash, label in ((v[L]["mi_z"], "6 4", f"Voynich {v[L]['mi_z']:.1f}"), (MI_FRAC * v[L]["mi_z"], "6 4", f"0.8 of it {MI_FRAC * v[L]['mi_z']:.1f}"),
                                 (MI_FLOOR, "2 3", "5")):
            svg.add(f'<line x1="{x0}" y1="{Y(val):.1f}" x2="{x0 + W}" y2="{Y(val):.1f}" stroke="{dg.SERIES[9]}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
            svg.text(x0 + W + 4, Y(val) + 4, label, 10, tabular=True)
        pts = [(X(w), Y(M[L][w]["mi_z"])) for w in WEIGHTS]
        svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{dg.SERIES[0]}" stroke-width="2"/>')
        for w in WEIGHTS:
            for k, r in enumerate(R[L, w]):
                dg.marker(svg, "circle", X(w) - 10 + 5 * k, Y(r["mi_z"]), dg.SERIES[0], f"{L}, w {w:g}, seed {r['seed']}: MI z {r['mi_z']:.1f}")
            svg.text(X(w) + 20, Y(M[L][w]["mi_z"]) + 4, f"{M[L][w]['mi_z']:.1f}", 11, tabular=True)
        best = max(WEIGHTS, key=lambda w: M[L][w]["mi_z"])
        dg.callout(svg, X(best), Y(M[L][best]["mi_z"]), f"highest median, w {best:g}", dx=-30, dy=-30)
        dg.better_hint(svg, x0, top, W, H, "inside", label="stronger tie")
    height = dg.footnote(svg, ["scripts/t666_glance.py, t666_report.py", "T649 arm c scribe on the Latin Bible", "Voynich: T606 (ZL3b)", f"verdict {call}"],
                         dg.host_specs(), [], top + H + 50, "github.com/nmoinvaz/voynich-log")
    (out / "t666.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    repo, out, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[5]).resolve(), sys.argv[7]
    {"controls": controls, "report": report}[stage](out, repo)
