"""T649: gate on the controls, measure the traits beside, apply the rule, draw the graph. Plan: results/t649/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t649_report.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|report
       ... beside A|B none|a|b|c SEED"""
import itertools, json, os, statistics, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as dg  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
import t632_shares as T632  # noqa: E402
import t643_exact as EX  # noqa: E402
import t643_order as ORDER  # noqa: E402
from t649_openers import BAND, FREE, GLYPHS, SEEDS, close_to, counts, later, share, targets  # noqa: E402

SC = T448.SC
RES, ARMS, EXTRA = HERE.parent / "results", ("none", *FREE), range(1040, 1045)
NAMES = {"none": "none", "a": "a, spelling", "b": "b, line break", "c": "c, both"}
med = statistics.median


def load(out, L, arm, seed): return json.loads((out / "runs" / f"{L}_{arm}_seed{seed}.json").read_text())
def save(path, x): path.parent.mkdir(exist_ok=True); path.write_text(json.dumps(x, indent=1) + "\n")
def text(out, L, arm, seed): return RES / f"t595/{L}_seed{seed}" if arm == "none" else out / arm / f"{L}_seed{seed}"


def zl(repo):
    T632.old.vx.setup(repo, sys.argv[4])
    lines = list(T632.load(repo / "voynich_20261028/data/ZL3b-n.txt"))
    return {L: {pos: counts([ln[-1] for ln in lines if ln[0] == L and (pos == "all" or ln[1] == "later")]) for pos in ("later", "all")}
            for L in "AB"}, T632.expected(lines), {L: sum(ln[0] == L and ln[1] == "later" for ln in lines) for L in "AB"}


def opening_classes(T): return ["".join({"q": "q", "ch": "c"}.get(ln[0][0], "o") for ln in para) for pg in T for para in pg]


def order(paras):
    f, r = EX.totals(paras); dist = EX.joint(paras); n = sum(dist.values())
    return {"q above ch": f, "ch above q": r, "expected": float(Fraction(sum(k[0] * m for k, m in dist.items()), n)),
            "expected reverse": float(Fraction(sum(k[1] * m for k, m in dist.items()), n))}


def controls(out, repo):
    md, ok = ["# T649 controls", "", "## 1, 2, 5, 6. No freedom", "",
              "| Section | Seed | Lines | Layout | Overall y share | T606 | Reads back | Openers misread | Tally agrees |", "|---|---:|---|---|---:|---:|---|---:|---|"], True
    old = json.loads((RES / "t606/t606.json").read_text())["runs"]
    for L in "AB":
        for s in SEEDS:
            x = load(out, L, "none", s); y, want = share(x["all"]["y"]), old[str(s)][L]["yshare"]
            good = all(x["identical"]) and y == want and x["reads_back"] and x["tally_agrees"] and x["starts_seen"] == x["later_lines"]
            ok &= good
            md.append(f"| {L} | {s} | {'identical' if x['identical'][0] else 'DIFFER'} | {'identical' if x['identical'][1] else 'DIFFERS'} | {y:.2%} | {want:.2%} | "
                      f"{x['recovered']:.2%}{'' if x['reads_back'] else ' FAIL'} | {x['log']['opener misread']} | {'yes' if x['tally_agrees'] else 'NO'} |")
        md.append(f"| {L} | median | | | {med(share(load(out, L, 'none', s)['all']['y']) for s in SEEDS):.1%} | {med(old[str(s)][L]['yshare'] for s in SEEDS):.1%} | | | |")
    got, *_ = zl(repo)
    md += ["", "## 3. Targets from ZL3b, later lines", "", "| Section | Glyph | T632 | Here | Equal |", "|---|---|---:|---:|---|"]
    for L in "AB":
        for g, want in targets(L).items():
            same = tuple(got[L]["later"][g]) == want; ok &= same
            md.append(f"| {L} | {g} | {want[0]}/{want[1]} | {got[L]['later'][g][0]}/{got[L]['later'][g][1]} | {'yes' if same else 'NO'} |")
    md += ["", "## 4. Chooser with made-up spellings", "", "Any word may begin with y, t or ch. Seed 980, spelling only.", "",
           "| Section | Glyph | Target | Reached | Within 20% |", "|---|---|---:|---:|---|"]
    for L in "AB":
        x = load(out, L, "plant", 980)
        for g, (k, n) in targets(L).items():
            v = share(x["later"][g]); near = close_to(v, k / n); ok &= near
            md.append(f"| {L} | {g} | {k / n:.1%} | {v:.1%} | {'yes' if near else 'NO'} |")
    md += ["", f"Controls pass: {ok}"]
    (out / "controls.md").write_text("\n".join(md) + "\n"); save(out / "controls.json", {"pass": ok}); print("\n".join(md))
    if not ok: sys.exit("control-failed")


def beside(out, repo, L, arm, seed):
    import t549_glance_habits as G
    T = G.load(text(out, L, arm, seed))
    exp = T632.expected([(L, "later" if j else "first", "?", "?", ln) for pg in T for para in pg for j, ln in enumerate(para)])
    o = G.openings(G.view(T, L)[1], L)
    x = {"mi_z": o["mi_z"], "open": o["open"], **order(opening_classes(T)),
         "chance": {g: float(exp[L, "Paragraph later", g]["mu"] / exp[L, "Paragraph later", g]["total"]) for g in GLYPHS}}
    save(out / "beside" / f"{L}_{arm}_seed{seed}.json", x)
    print(L, arm, seed, {k: v if isinstance(v, dict) else round(v, 2) for k, v in x.items()}, flush=True)


def recount(out, R):
    """The shares counted again from the saved files."""
    from t549_glance_habits import load as saved
    for L in "AB":
        for a in ARMS:
            for s, x in zip(SEEDS, R[L][a]):
                assert {g: list(c) for g, c in counts(later(saved(text(out, L, a, s)))).items()} == x["later"], (L, a, s)


def more_seeds(out):
    """Exploratory: A's coupling on T616's seeds, its v0 texts being T595's scribe untouched."""
    old = json.loads((RES / "t616/runs_A.json").read_text())
    sets = {"980-984": ([load(out, "A", "none", s) for s in SEEDS], [load(out, "A", "c", s) for s in SEEDS]),
            "1040-1044": ([old[f"v0_seed{s}"] for s in EXTRA], [load(out, "A", "c", s) for s in EXTRA])}
    sets["all ten"] = tuple(a + b for a, b in zip(*sets.values()))
    md = ["", "## Exploratory: A's coupling on five more seeds", "", "Chosen after the verdict and changing nothing in it. No freedom on seeds 1040-1044 is T616's v0.", "",
          "| Seeds | Arm | Edge MI, median | In band | R, median | In band | Edge excess inside lines, median |", "|---|---|---:|---:|---:|---:|---:|"]
    for name, pair in sets.items():
        for arm, xs in zip(("none", "c"), pair):
            md.append(f"| {name} | {NAMES[arm]} | {med(x['t448']['edge'] for x in xs):.4f} | {sum('edge' not in x['misses'] for x in xs)}/{len(xs)} | "
                      f"{med(x['t448']['R'] for x in xs):.4f} | {sum('R' not in x['misses'] for x in xs)}/{len(xs)} | {med(x['gates']['edge'] for x in xs):.4f} |")
    v = old["voynich"]["t448"]
    md += ["", "| Trait | Mean change under c, ten seeds | Two-sided sign-flip p |", "|---|---:|---:|"]
    for k, name in (("edge", "Edge MI"), ("R", "R")):
        d = [b["t448"][k] - a["t448"][k] for a, b in zip(*sets["all ten"])]
        p = sum(abs(sum(x * s for x, s in zip(d, signs))) >= abs(sum(d)) - 1e-12 for signs in itertools.product((1, -1), repeat=len(d))) / 2 ** len(d)
        md.append(f"| {name} | {sum(d) / len(d):+.4f} | {p:.3f} |")
    return [*md, "", f"The bands start at {v['edge'] * .75:.4f} for edge MI and {v['R'] * .75:.4f} for R."]


def verdict(M, want, held, which):
    near = {L: {g: close_to(M[L]["c"][which][g], want[L][g]) for g in GLYPHS} for L in "AB"}
    if all(all(x.values()) for x in near.values()) and all(held.values()): return "can", near
    return "cannot" if all(M[L]["c"][which]["y"] < want[L]["y"] / 2 for L in "AB") else "partial", near


def report(out, repo):
    Z, Zexp, Zlines = zl(repo)
    voy = {L: json.loads((RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"] for L in "AB"}
    t606 = json.loads((RES / "t606/t606.json").read_text())["voynich"]
    zq = {L: order(p) for L, p in ORDER.load(repo / "voynich_20261028/data/ZL3b-n.txt").items()}
    want = {pos: {L: {g: share(Z[L][pos][g]) for g in GLYPHS} for L in "AB"} for pos in ("later", "all")}
    R = {L: {a: [load(out, L, a, s) for s in SEEDS] for a in ARMS} for L in "AB"}
    B = {L: {a: [json.loads((out / "beside" / f"{L}_{a}_seed{s}.json").read_text()) for s in SEEDS] for a in ARMS} for L in "AB"}
    recount(out, R)
    M, bad = {L: {} for L in "AB"}, []
    for L in "AB":
        for a in ARMS:
            xs, bs = R[L][a], B[L][a]
            bad += [f"{L} {a} {s}" for s, x in zip(SEEDS, xs) if "undecodable" in x or not (x["reads_back"] and x["tally_agrees"] and x["starts_seen"] == x["later_lines"])]
            menus = [m for x in xs for m in x["menus"]]
            M[L][a] = {"later": {g: med(share(x["later"][g]) for x in xs) for g in GLYPHS}, "all": {g: med(share(x["all"][g]) for x in xs) for g in GLYPHS},
                       "seeds_near": {g: sum(close_to(share(x["later"][g]), want["later"][L][g]) for x in xs) for g in GLYPHS},
                       "chance": {g: med(b["chance"][g] for b in bs) for g in GLYPHS},
                       "in_band": {k: sum(k not in x["misses"] for x in xs) for k in T448.KEYS}, "misses": med(len(x["misses"]) for x in xs),
                       "respelled": med(x["log"].get("respelled", 0) / x["later_lines"] for x in xs),
                       "moved": med((x["log"].get("broke early", 0) + x["log"].get("squeezed in", 0)) / x["later_lines"] for x in xs), "y_lines": med(x["later"]["y"][0] / x["later_lines"] for x in xs), "lines": med(x["lines"] for x in xs),
                       "recovered": min(x["recovered"] for x in xs), "log": {k: med(x["log"].get(k, 0) for x in xs) for k in ("respelled", "broke early", "squeezed in")},
                       "firsts": statistics.mean(m[0] for m in menus), "firsts_spread": {n: sum(m[0] == n for m in menus) / len(menus) for n in sorted({m[0] for m in menus})},
                       "has": {n: sum(m[i] for m in menus) / len(menus) for i, n in enumerate(("y", "t", "not ch", "y in view", "t in view"), 1)},
                       **{k: med(b[k] for b in bs) for k in ("mi_z", "open", "q above ch", "ch above q", "expected", "expected reverse")}}
            if a == "c":
                M[L][a]["y_cap"] = med((r := sum(m[4] for m in x["menus"])) / (r + x["later"]["y"][1] - x["later"]["y"][0]) for x in xs)
    kept = {L: [k for k in T448.KEYS if M[L]["none"]["in_band"][k] >= 3] for L in "AB"}
    held = {L: all(M[L]["c"]["in_band"][k] >= 3 for k in kept[L]) for L in "AB"}
    call, near = verdict(M, want["later"], held, "later")
    other, near_all = verdict(M, want["all"], held, "all")
    if bad: call = "control-failed"
    save(out / "t649.json", {"seeds": list(SEEDS), "verdict": call, "verdict_on_overall_shares": other, "bad": bad, "targets": want, "held_by_t595": kept,
                             "held_under_c": held, "near": near, "near_overall": near_all, "medians": M, "voynich_q_ch": zq})

    pc = "{:.1%}".format
    md = ["# T649: could the scribe choose his line openers?", "", "T595's pair, seeds 980-984, medians. Plan: plan.md. Controls: controls.md.", "",
          f"Verdict: **{call}**." + (f" Failed texts: {', '.join(bad)}." if bad else ""), "",
          "Later-line share: of the words on later lines of a paragraph that begin with the glyph, the share that open their line. "
          "In bold: within 20% of the manuscript's.", "",
          "## Rule", "", "| Section | Arm | y | t | ch | Fitted traits held | y below half the manuscript's |", "|---|---|---:|---:|---:|---:|---|"]
    for L in "AB":
        w = want["later"][L]
        md.append(f"| {L} | Voynich | {pc(w['y'])} | {pc(w['t'])} | {pc(w['ch'])} | - | - |")
        for a in ARMS:
            m = M[L][a]
            cell = lambda g: f"**{pc(m['later'][g])}**" if close_to(m["later"][g], w[g]) else pc(m["later"][g])
            md.append(f"| {L} | {NAMES[a]} | {cell('y')} | {cell('t')} | {cell('ch')} | {sum(m['in_band'][k] >= 3 for k in kept[L])} of {len(kept[L])} | "
                      f"{'yes' if m['later']['y'] < w['y'] / 2 else 'no'} |")
    md += ["", f"T595's own texts hold {len(kept['A'])} of the 12 T448 traits in A and {len(kept['B'])} in B on at least 3 of 5 seeds. "
           "The column counts how many of those each arm still holds.", "",
           f"On overall shares (paragraph first lines included) the same rule reads **{other}**.", "",
           "## Seeds within 20% of the target, of 5", "", "| Section | Arm | y | t | ch |", "|---|---|---:|---:|---:|"]
    md += [f"| {L} | {NAMES[a]} | " + " | ".join(str(M[L][a]["seeds_near"][g]) for g in GLYPHS) + " |" for L in "AB" for a in ARMS]
    md += ["", "## What his tables offer at a line start", "",
           "First glyphs: how many different first glyphs his tables give the one word he must write next. Offered: share of line starts where some "
           "spelling of that word begins so. In view: the same over every word he weighed for that line start, his default spelling alone where he may not choose.", "",
           "| Section | Arm | First glyphs, mean | y offered | t offered | Not ch offered | y in view | t in view |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {L} | {NAMES[a]} | {M[L][a]['firsts']:.2f} | " + " | ".join(pc(v) for v in M[L][a]["has"].values()) + " |" for L in "AB" for a in ARMS]
    md += ["", "Share of line starts by how many first glyphs are offered:", "", "| Section | " + " | ".join(map(str, range(1, 7))) + " |", "|---|" + "---:|" * 6]
    md += [f"| {L}, arm none | " + " | ".join(pc(M[L]["none"]["firsts_spread"].get(n, 0)) for n in range(1, 7)) + " |" for L in "AB"]
    md += ["", "Highest later-line y share he could reach under c by always taking y when it is in view, his inside words unchanged: "
           + ", ".join(f"{L} {pc(M[L]['c']['y_cap'])}" for L in "AB") + ".",
           "", "## What he did", "", "| Section | Arm | Later lines opened by y | Openers respelled | Breaks moved | of these early | late | Lines | Reader, lowest |", "|---|---|" + "---:|" * 7]
    for L in "AB":
        md.append(f"| {L} | Voynich | {pc(Z[L]['later']['y'][0] / Zlines[L])} | - | - | - | - | - | - |")
        md += [f"| {L} | {NAMES[a]} | {pc(M[L][a]['y_lines'])} | {pc(M[L][a]['respelled'])} | {pc(M[L][a]['moved'])} | {M[L][a]['log']['broke early']:g} | {M[L][a]['log']['squeezed in']:g} | "
               f"{M[L][a]['lines']:g} | {M[L][a]['recovered']:.2%} |" for a in ARMS]
    md += ["", "## Shares beside", "", "| Section | Arm | y, chance | t, chance | ch, chance | y, overall | t, overall | ch, overall |", "|---|---|" + "---:|" * 6]
    for L in "AB":
        e = {g: float(Zexp[L, "Paragraph later", g]["mu"] / Zexp[L, "Paragraph later", g]["total"]) for g in GLYPHS}
        md.append(f"| {L} | Voynich | " + " | ".join([*(pc(e[g]) for g in GLYPHS), *(pc(want["all"][L][g]) for g in GLYPHS)]) + " |")
        md += [f"| {L} | {NAMES[a]} | " + " | ".join([*(pc(M[L][a]["chance"][g]) for g in GLYPHS), *(pc(M[L][a]["all"][g]) for g in GLYPHS)]) + " |" for a in ARMS]
    md += ["", "Chance: the exact expectation if the words of each later line were shuffled (T632).", "",
           "## Traits nothing here aims at", "", "| Section | Arm | Opening tie, MI z | Same opening O/E | q above ch | Expected | ch above q | Expected |", "|---|---|" + "---:|" * 6]
    for L in "AB":
        q = zq[L]
        md.append(f"| {L} | Voynich | {t606[L]['mi_z']:.1f} | {t606[L]['open']:.2f} | {q['q above ch']} | {q['expected']:.1f} | {q['ch above q']} | {q['expected reverse']:.1f} |")
        md += [f"| {L} | {NAMES[a]} | {m['mi_z']:.1f} | {m['open']:.2f} | {m['q above ch']:g} | {m['expected']:.1f} | {m['ch above q']:g} | {m['expected reverse']:.1f} |"
               for a in ARMS for m in (M[L][a],)]
    md += ["", "## The 12 T448 traits, seeds of 5 in band", "", "| Trait | " + " | ".join(f"{L} {a}" for L in "AB" for a in ARMS) + " |", "|---|" + "---:|" * 8]
    md += [f"| {SC.LABEL[k]} | " + " | ".join(str(M[L][a]["in_band"][k]) for L in "AB" for a in ARMS) + " |" for k in T448.KEYS]
    md.append("| Median traits missed | " + " | ".join(f"{M[L][a]['misses']:g}" for L in "AB" for a in ARMS) + " |")
    md += ["", "![Later-line shares per arm and section](t649.svg)"]
    if all((out / "runs" / f"A_c_seed{s}.json").exists() for s in EXTRA): md += more_seeds(out)
    notes = out / "notes.md"
    if notes.exists(): md += ["", notes.read_text().rstrip()]
    (out / "t649.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    graph(R, M, want["later"], call, out)


def graph(R, M, want, call, out):
    svg = dg.Svg(1060)
    dg.caption(svg, 16, 24, "How often words in y, t and ch open a later line, by what the scribe may choose",
               "Dots: seeds 980-984. Bar: median. Shaded: within 20% of the manuscript's share (line).")
    dg.legend(svg, 1044, 60, [("model text", dg.SERIES[0]), ("Voynich", dg.SERIES[7])])
    top, W, H = 100, 240, 210
    for L in "AB":
        svg.text(70, top - 10, f"Section {L}", 12, dg.INK, weight="bold")
        for i, g in enumerate(GLYPHS):
            x0, hi, w = 70 + i * 340, (.16 if g == "ch" else .5), want[L][g]
            X, Y = dg.axes(svg, x0, top, W, H, (-.5, 3.5), (0, hi), "what he may choose", f"{g}-words opening a line (share)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0%}")
            svg.add(f'<rect x="{x0}" y="{Y(w * (1 + BAND)):.1f}" width="{W}" height="{Y(w * (1 - BAND)) - Y(w * (1 + BAND)):.1f}" fill="{dg.SERIES[7]}" fill-opacity="0.15"/>')
            svg.line(x0, Y(w), x0 + W, Y(w), dg.SERIES[7], 2)
            svg.text(x0 + W + 4, Y(w) + 4, f"{w:.1%}", 11, tabular=True)
            for j, a in enumerate(ARMS):
                svg.text(X(j), top + H + 15, ("nothing", "spelling", "break", "both")[j], 11, anchor="middle")
                m = M[L][a]["later"][g]
                svg.line(X(j) - 28, Y(m), X(j) + 28, Y(m), dg.SERIES[0], 3)
                for k, x in enumerate(R[L][a]):
                    v = share(x["later"][g])
                    dg.marker(svg, "circle", X(j) - 14 + 7 * k, Y(v), dg.SERIES[0], f"{L} {g}, {NAMES[a]}, seed {SEEDS[k]}: {v:.1%}")
                up = max(share(x["later"][g]) for x in R[L][a])
                svg.text(X(j), Y(up) - 10, f"{m:.1%}", 11, anchor="middle", tabular=True)
        top += H + 80
    height = dg.footnote(svg, ["scripts/t649_openers.py, t649_report.py", "T595 scribes on the Latin Bible", "ZL3b (T632)"], dg.host_specs(), [], top - 10,
                         "github.com/nmoinvaz/voynich-log")
    (out / "t649.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    repo, out, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[5]).resolve(), sys.argv[7]
    if stage == "beside": beside(out, repo, sys.argv[8], sys.argv[9], int(sys.argv[10]))
    else: {"controls": controls, "report": report}[stage](out, repo)
