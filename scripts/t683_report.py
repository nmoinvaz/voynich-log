"""T683: controls, the rule, the tables and the graph. Plan: results/t683/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t683_report.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|report"""
import hashlib, json, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
import t666_report as R666  # noqa: E402
from t549_glance_habits import load as saved  # noqa: E402
from t649_openers import BAND, GLYPHS, SEEDS, close_to, counts, later, share, targets  # noqa: E402
from t666_glance import PAIRS  # noqa: E402
from t683_glance import ORDERS, VS, WS, tag  # noqa: E402

CELLS = [(o, w, v) for o in ORDERS for w in WS for v in VS]
MI_FLOOR, MI_FRAC, VOYNICH_OPEN = 5, .8, {"A": .387, "B": .579}
med = statistics.median
SC = T448.SC


def name(c): return tag(*c)
def load(out, L, c, seed): return json.loads((out / "runs" / f"{L}_{name(c)}_seed{seed}.json").read_text())
def beside(out, L, c, seed): return json.loads((out / "beside" / f"{L}_{name(c)}_seed{seed}.json").read_text())
def plant(out, L, c): return json.loads((out / "runs" / f"{L}_{tag(*c, plant=True)}_seed980.json").read_text())
def save(path, x): path.write_text(json.dumps(x, indent=1) + "\n")
def hashes(out, stems): return {f"{n}/{L}_seed{s}.{k}": hashlib.sha256((out / n / f"{L}_seed{s}.{k}").read_bytes()).hexdigest() for n, L, s in stems for k in ("lines.jsonl", "layout.json")}


def lag_one(T):
    """T677's same-opening O/E on a generated text: every same-page line pair, a page being one T595 page."""
    import t677_score as S677
    return S677.same_opening([(pi, ln[0][0]) for pi, pg in enumerate(T) for para in pg for ln in para])


def voynich_open(repo, bibles, dl):
    import t389_panel as panel
    import t677_score as S677
    panel.setup(repo, bibles, dl)
    L = panel.voynich()["L"]
    return {lang: S677.same_opening([(page, words[0][0]) for lg, page, words, *_ in L if lg == lang]) for lang in "AB"}


def controls(out, repo):
    bibles, dl = sys.argv[2], sys.argv[4]
    vo = voynich_open(repo, bibles, dl)
    ok = all(round(vo[L], 3) == VOYNICH_OPEN[L] for L in "AB")
    md = ["# T683 controls", "", f"## 0. The manuscript's same-opening O/E through T677's function: A {vo['A']:.3f}, B {vo['B']:.3f} (T677: .387, .579). {'Matches.' if ok else 'DIFFERS.'}", "",
          "## 1, 2. w = v = 0 is T666's w 0, byte for byte, in both orders; reading back", "",
          "| Section | Order | Seed | Lines | Layout | Reads back | Openers misread | Tally agrees | Sees the line above |", "|---|---|---:|---|---|---:|---:|---|---|"]
    stems = []
    for L in "AB":
        for o in ORDERS:
            for s in SEEDS:
                x = load(out, L, (o, 0, 0), s)
                good = all(x["identical"]) and R666.text_ok(x) and R666.glance_ok(x)
                ok &= good
                stems.append((name((o, 0, 0)), L, s))
                md.append(f"| {L} | {o} | {s} | {'identical' if x['identical'][0] else 'DIFFER'} | {'identical' if x['identical'][1] else 'DIFFERS'} | "
                          f"{x['recovered']:.2%}{'' if x['reads_back'] else ' FAIL'} | {x['log']['opener misread']} | {'yes' if x['tally_agrees'] else 'NO'} | {'yes' if x['sees_above'] else 'NO'} |")
    md += ["", "## 3. Made-up tables, seed 980", "",
           "Every word may also open with y, t, s, o, d, q, ch or sh. Same opening: adjacent lines in a paragraph, lower a later line, with the same first glyph. "
           "Seven pairs: as T666 counts them.", "",
           "| Section | Order | w | v | Same opening | Seven pairs | Later lines | Reads back | Sees the line above |", "|---|---|---:|---:|---:|---:|---:|---|---|"]
    for L in "AB":
        for o in ORDERS:
            xs = {(w, v): plant(out, L, (o, w, v)) for w, v in ((0, 0), (0, 2), (2, 0))}
            low, up = xs[0, 2]["same"] < xs[0, 0]["same"], xs[2, 0]["pairs"] > xs[0, 0]["pairs"]
            need = (low, up) if o == "after" else (low,)
            ok &= all(need) and all(R666.glance_ok(x) for x in xs.values())
            for (w, v), x in xs.items():
                mark = (" lowered" if low else " NOT lowered") if (w, v) == (0, 2) else (" raised" if up else " NOT raised") if (w, v) == (2, 0) else ""
                md.append(f"| {L} | {o} | {w} | {v} | {x['same']}{mark if (w, v) == (0, 2) else ''} | {x['pairs']}{mark if (w, v) == (2, 0) else ''} | {x['later_lines']} | "
                          f"{'yes' if x['reads_back'] else 'no, unread'} | {'yes' if x['sees_above'] else 'NO'} |")
    md += ["", f"Controls 0, 1, 2 and 3 pass: {ok}. Control 4 (before, w 2, v 0 equals T666's w 2) is read from the cell's texts in the report.", ""]
    (out / "controls.md").write_text("\n".join(md) + "\n"); save(out / "controls.json", {"pass": ok, "voynich_open": vo, "hashes": hashes(out, stems)}); print("\n".join(md))
    if not ok: sys.exit("control-failed")


def per_seed(x, b, want, v, vo, T):
    o = lag_one(T)
    r = R666.per_seed(x, b, want, v)
    r["same"] = o; r["flags"]["same"] = close_to(o, vo)
    r["pass"] = all(r["flags"].values())
    return r


def report(out, repo):
    v, t649 = R666.voynich()
    vo = json.loads((out / "controls.json").read_text())["voynich_open"]
    kept = t649["held_by_t595"]
    c_held = {L: [k for k, n in t649["medians"][L]["c"]["in_band"].items() if n >= 3] for L in "AB"}
    c_count = {L: sum(k in c_held[L] for k in kept[L]) for L in "AB"}
    want = {L: {g: k / n for g, (k, n) in targets(L).items()} for L in "AB"}
    R, M, bad, stems = {}, {L: {} for L in "AB"}, [], []
    for L in "AB":
        for c in CELLS:
            rows = []
            for s in SEEDS:
                x = load(out, L, c, s)
                if "undecodable" in x or not (R666.text_ok(x) and R666.glance_ok(x)): bad.append(f"{L} {name(c)} {s}"); continue
                T = saved(out / name(c) / f"{L}_seed{s}")
                assert {g: list(k) for g, k in counts(later(T)).items()} == x["later"], (L, c, s)
                stems.append((name(c), L, s))
                rows.append({"seed": s, **per_seed(x, beside(out, L, c, s), want[L], v[L], vo[L], T), "seven": R666.seven(T), "in_band": [k for k in T448.KEYS if k not in x["misses"]],
                             "log": x["log"], "later_lines": x["later_lines"], "lines": x["lines"], "recovered": x["recovered"], "same_count": x["same"], "identical": x.get("identical")})
            R[L, c] = rows
            in_band = {k: sum(k in r["in_band"] for r in rows) for k in T448.KEYS}
            M[L][c] = {"n": len(rows), "passing": sum(r["pass"] for r in rows), "flags": {f: sum(r["flags"][f] for r in rows) for f in ("shares", "mi", "ratio", "same")},
                       "shares": {g: med(r["shares"][g] for r in rows) for g in GLYPHS}, "in_band": in_band, "held_of": sum(in_band[k] >= 3 for k in kept[L]),
                       **{k: med(r[k] for r in rows) for k in ("mi_z", "same", "q above ch", "expected", "ratio", "ch above q")},
                       "seven": {p: med(r["seven"][p][0] / r["seven"][p][1] for r in rows) for p in rows[0]["seven"]} if rows else {},
                       "log": {k: med(r["log"].get(k, 0) / r["later_lines"] for r in rows) for k in ("glance weighed", "set aside", "respelled", "paired", "repeated")},
                       "recovered": min(r["recovered"] for r in rows) if rows else None}
    ref = [(L, s) for L in "AB" for s in SEEDS]
    w2_same = all(all(r["identical"]) for L in "AB" for r in R[L, ("before", 2, 0)] if r["identical"]) and all(len(R[L, ("before", 2, 0)]) == 5 for L in "AB")
    failed = {c for c in CELLS if any(b.split()[1] == name(c) for b in bad)}
    live = [c for c in CELLS if (c[1], c[2]) != (0, 0)]
    can = [c for c in live if c not in failed and all(M[L][c]["passing"] >= 4 and M[L][c]["held_of"] >= c_count[L] for L in "AB")]
    cannot = all(M[L][c]["mi_z"] <= MI_FLOOR for c in CELLS for L in "AB" if M[L][c]["n"])
    call = "control-failed" if not w2_same or any(name(c) in [b.split()[1] for b in bad] for c in CELLS[:1] + CELLS[6:7]) else "can" if can else "cannot" if cannot else "partial"
    save(out / "t683.json", {"seeds": list(SEEDS), "verdict": call, "can_at": [name(c) for c in can], "bad": bad, "voynich": v, "voynich_open": vo, "targets": want, "held_by_t595": kept,
                             "arm_c_held": c_count, "t666_w2_reproduced": w2_same, "medians": {L: {name(c): M[L][c] for c in CELLS} for L in "AB"},
                             "seeds_detail": {f"{L} {name(c)}": R[L, c] for L in "AB" for c in CELLS}})
    (out / "hashes.json").write_text(json.dumps(hashes(out, stems), indent=1, sort_keys=True) + "\n")
    pc, f1, f2 = "{:.1%}".format, "{:.1f}".format, "{:.2f}".format
    md = ["# T683: can a scribe who avoids the opener above, and glances after his tally, make the opening tie?", "",
          "T666's scribe (T649's arm c plus a glance at the opener above) with an avoidance weight v and the glance before or after his tally. Seeds 980-984. Plan: plan.md. Controls: controls.md.", "",
          f"Verdict: **{call}**." + (f" Passing in: {', '.join(name(c) for c in can)}." if can else "") + (f" Failed texts: {', '.join(bad)}." if bad else ""), "",
          f"Check 4: before, w 2, v 0 reproduces T666's w 2 texts byte for byte on all ten seeds: {'yes' if w2_same else 'NO'}.", "",
          "A seed passes when all three later-line shares are within 20% of the manuscript's, MI z is at least 0.8 of the manuscript's, q above ch over its expectation is within 20% of its ratio, "
          "and the same-opening O/E (T677's function) is within 20% of the manuscript's. A cell can when 4 of 5 seeds pass in both sections and it holds at least as many fitted traits as T649's arm c "
          f"(A {c_count['A']}, B {c_count['B']}). Shares in bold are within 20%.", "",
          "## Rule", "", "| Section | Order | w | v | y | t | ch | MI z | Same O/E | q above ch, ratio | Seeds: shares | MI z | same | ratio | all | Traits held |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        md.append(f"| {L} | Voynich | | | {pc(want[L]['y'])} | {pc(want[L]['t'])} | {pc(want[L]['ch'])} | {f1(v[L]['mi_z'])} | {f2(vo[L])} | {f2(v[L]['ratio'])} | - | - | - | - | - | - |")
        for c in CELLS:
            m = M[L][c]
            cell = lambda g: f"**{pc(m['shares'][g])}**" if close_to(m["shares"][g], want[L][g]) else pc(m["shares"][g])
            md.append(f"| {L} | {c[0]} | {c[1]} | {c[2]} | {cell('y')} | {cell('t')} | {cell('ch')} | {f1(m['mi_z'])} | {f2(m['same'])} | {f2(m['ratio'])} | {m['flags']['shares']} | {m['flags']['mi']} | "
                      f"{m['flags']['same']} | {m['flags']['ratio']} | {m['passing']} | {m['held_of']} of {len(kept[L])} |")
    md += ["", f"Medians over five seeds. MI z floor for a pass: {f1(MI_FRAC * v['A']['mi_z'])} in A, {f1(MI_FRAC * v['B']['mi_z'])} in B. Ratio bands: "
           f"{f2(v['A']['ratio'] * (1 - BAND))}-{f2(v['A']['ratio'] * (1 + BAND))} in A, {f2(v['B']['ratio'] * (1 - BAND))}-{f2(v['B']['ratio'] * (1 + BAND))} in B. "
           f"Same-opening bands: {f2(vo['A'] * (1 - BAND))}-{f2(vo['A'] * (1 + BAND))} in A, {f2(vo['B'] * (1 - BAND))}-{f2(vo['B'] * (1 + BAND))} in B. "
           f"\"Cannot\" needs every cell at median MI z of {MI_FLOOR} or less in both sections.", "",
           "## Per seed", "", "| Section | Order | w | v | Seed | y | t | ch | MI z | Same O/E | q above ch | Expected | Ratio | Pass |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for L in "AB":
        for c in CELLS:
            for r in R[L, c]:
                md.append(f"| {L} | {c[0]} | {c[1]} | {c[2]} | {r['seed']} | " + " | ".join(pc(r["shares"][g]) for g in GLYPHS) + f" | {f1(r['mi_z'])} | {f2(r['same'])} | {r['q above ch']} | "
                          f"{f1(r['expected'])} | {f2(r['ratio']) if r['ratio'] is not None else '-'} | {'yes' if r['pass'] else 'no'} |")
    md += ["", "## The seven pairs", "", "Observed over T658's exact mean, medians over seeds, per pair and all seven (T658's manuscript ratios pool A and B).", "",
           "| Section | Order | w | v | " + " | ".join(f"{a}>{b}" for a, b in R666.ORDERED) + " | All seven |", "|---|---|---:|---:|" + "---:|" * (len(R666.ORDERED) + 1)]
    zl = {"y>o": 1.272, "y>d": 1.280, "o>q": 1.392, "d>q": 1.361, "s>q": 1.260, "q>ch": 1.698, "q>sh": 1.635}
    md.append("| A+B | ZL3b (T658) | | | " + " | ".join(f2(zl[f"{a}>{b}"]) for a, b in R666.ORDERED) + " | |")
    for L in "AB":
        for c in CELLS:
            s = M[L][c]["seven"]
            md.append(f"| {L} | {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f2(s[f"{a}>{b}"]) for a, b in R666.ORDERED) + f" | {f2(s['all seven'])} |")
    md += ["", "## What he did", "", "Shares of later lines, medians. Weighed: the glance had a say (the thought or the tally's pick was not at the best weight). Set aside: he drew again. "
           "Respelled: T649's tally changed the opener. Paired: the written opener makes one of the seven pairs with the opener above. Repeated: it repeats it.", "",
           "| Section | Order | w | v | Weighed | Set aside | Respelled | Paired | Repeated | Reader, lowest |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        for c in CELLS:
            lg = M[L][c]["log"]
            md.append(f"| {L} | {c[0]} | {c[1]} | {c[2]} | {pc(lg['glance weighed'])} | {pc(lg['set aside'])} | {pc(lg['respelled'])} | {pc(lg['paired'])} | {pc(lg['repeated'])} | {M[L][c]['recovered']:.2%} |")
    md += ["", "## The 12 T448 traits, seeds of 5 in band", "", "| Trait | " + " | ".join(f"{L} {name(c)}" for L in "AB" for c in CELLS) + " |", "|---|" + "---:|" * (2 * len(CELLS))]
    md += [f"| {SC.LABEL[k]}{' *' if k in kept['A'] or k in kept['B'] else ''} | " + " | ".join(str(M[L][c]["in_band"][k]) for L in "AB" for c in CELLS) + " |" for k in T448.KEYS]
    md += ["", "Starred: held by T595's own texts in A or B.", "", "![MI z and same-opening O/E by cell](t683.svg)"]
    notes = out / "notes.md"
    if notes.exists(): md += ["", notes.read_text().rstrip()]
    (out / "t683.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    graph(R, M, v, vo, call, out)


def graph(R, M, v, vo, call, out):
    svg = dg.Svg(1100)
    dg.caption(svg, 16, 24, "Opening tie (MI z) and same-opening O/E by glance weight w and avoidance weight v",
               "Dots: seeds 980-984, line: median. Dashed: the manuscript and (MI z) 0.8 of it. Dotted: MI z 5, the cannot line. Blue: glance before the tally, orange: after.")
    dg.legend(svg, 1084, 60, [("before", dg.SERIES[0]), ("after", dg.SERIES[1]), ("Voynich", dg.SERIES[9])])
    combos = [(w, v) for w in WS for v in VS]
    W, H = 360, 200
    for r, (key, title, floor) in enumerate((("mi_z", "opening tie (MI z)", True), ("same", "same-opening O/E (T677)", False))):
        top = 100 + r * 290
        for i, L in enumerate("AB"):
            x0 = 80 + i * 520
            vals = [rw[key] for c in CELLS for rw in R[L, c]]
            lo, hi = min(0, min(vals)) - .1 * abs(max(vals)), max(max(vals), v[L]["mi_z"] if floor else vo[L]) * 1.1
            svg.text(x0, top - 10, f"Section {L}", 12, dg.INK, weight="bold")
            X, Y = dg.axes(svg, x0, top, W, H, (-.5, len(combos) - .5), (lo, hi), "glance weight w, avoidance weight v", title, xfmt=lambda t: "", yfmt=lambda t: f"{t:g}")
            for k, (w, vv) in enumerate(combos):
                svg.text(X(k), top + H + 14, f"{w},{vv}", 10, dg.INK, anchor="middle")
            lines = ((v[L]["mi_z"], "6 4"), (MI_FRAC * v[L]["mi_z"], "6 4"), (MI_FLOOR, "2 3")) if floor else ((vo[L], "6 4"),)
            for val, dash in lines:
                svg.add(f'<line x1="{x0}" y1="{Y(val):.1f}" x2="{x0 + W}" y2="{Y(val):.1f}" stroke="{dg.SERIES[9]}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
            for j, o in enumerate(ORDERS):
                col, pts = dg.SERIES[j], []
                for k, (w, vv) in enumerate(combos):
                    c = (o, w, vv)
                    pts.append((X(k + (j - .5) * .3), Y(M[L][c][key])))
                    for q, rw in enumerate(R[L, c]):
                        dg.marker(svg, "circle", X(k + (j - .5) * .3) - 6 + 3 * q, Y(rw[key]), col, f"{L} {o} w {w} v {vv} seed {rw['seed']}: {rw[key]:.2f}")
                svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{col}" stroke-width="1.5"/>')
            if floor: svg.text(x0 + W + 4, Y(v[L]["mi_z"]) + 4, f"{v[L]['mi_z']:.1f}", 10, tabular=True)
            else: svg.text(x0 + W + 4, Y(vo[L]) + 4, f"{vo[L]:.2f}", 10, tabular=True)
    height = dg.footnote(svg, ["scripts/t683_glance.py, t683_report.py", "T649 arm c scribe on the Latin Bible", "Voynich: T606, T677 (ZL3b)", f"verdict {call}"],
                         dg.host_specs(), [], 100 + 290 + H + 50, "github.com/nmoinvaz/voynich-log")
    (out / "t683.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    repo, out, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[5]).resolve(), sys.argv[7]
    {"controls": controls, "report": report}[stage](out, repo)
