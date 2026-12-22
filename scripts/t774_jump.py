"""T774. Does the opener tie jump a gallows head to the paragraph before? Plan: results/t774/plan.md.

Usage: t774_jump.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ZL3b|IT2a] [--mutate=NAME]
NAME is cross, head, mark, short, first, control, strata or cut.
"""
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t767_head as T  # noqa: E402  (T767's page exchange, T739's plant gate, T762's loader, T760's lines, T658's classes)

B, H, W, MUTATE, check = T.B, T.H, T.W, T.MUTATE, T.check
OUT, PHASE, REST = T.OUT, T.PHASE, T.REST
if PHASE == "fixture" and not MUTATE:
    T.fixture()
T.SEED = 774
READINGS, NAMES7, table = T.READINGS, T.NAMES7, T.table
DROPS = ("no paragraph mark", "head not a gallows", "previous paragraph has one line", "new paragraph has one line",
         "upper opener unreadable", "line 2 opener unreadable")


def read(path):
    """T760's line rows, the words of each line as written, and the paragraphs as lists of line indices."""
    rows, written = H.marked(path), W.loader("written")(path)
    check([(r[0], r[1]) for r in rows] == [(x[0], x[1]) for x in written], "the two readers disagree on the lines")
    return rows, [x[2] for x in written], T.paragraphs(rows)


def opener(words):
    """T658's class of the line's first glyph, or None when it is unreadable."""
    return None if words[0][0] == "?" else T.classify(words[0][0])


def units(path):
    """(language, page, upper class, lower class) per paragraph break that qualifies, and why the others were dropped."""
    rows, words, paras = read(path)
    out, dropped = [], Counter()
    for prev, new in zip(paras, paras[1:]):
        head = rows[new[0]]
        if rows[prev[0]][1] != head[1] and MUTATE != "cross":
            continue
        dropped["same-page breaks"] += 1
        why = ("no paragraph mark" if not head[4] and MUTATE != "mark"
               else "head not a gallows" if H.classify(head[2]) not in T.GALLOWS and MUTATE != "head"
               else "previous paragraph has one line" if len(prev) < 2 and MUTATE != "short"
               else "new paragraph has one line" if len(new) < 2 else None)
        if why is None:
            a, b = opener(words[prev[0 if MUTATE == "first" else -1]]), opener(words[new[1]])
            why = "upper opener unreadable" if a is None else "line 2 opener unreadable" if b is None else None
        if why:
            dropped[why] += 1
        else:
            out.append((head[0], head[1], a, b))
    return out, dict(dropped)


def control_rows(path, pages):
    """Openers of adjacent continuing lines (neither is a paragraph's first) on the given pages."""
    rows, words, paras = read(path)
    out = []
    for para in paras:
        lang, page = rows[para[0]][0], rows[para[0]][1]
        if page not in pages:
            continue
        for i, j in list(zip(para, para[1:]))[0 if MUTATE == "control" else 1:]:
            a, b = opener(words[i]), opener(words[j])
            if a is not None and b is not None:
                out.append((lang, page, a, b))
    return out


def passes(x):
    return x["p"] < T.LEVEL and x["ratio"] > 1


def verdict(control, testable, x):
    if not control:
        return "void"
    if not testable:
        return "untestable"
    if passes(x):
        return "carries"
    return "glance holds" if x["interval"][1] < T.RATIO else "undecided"


def run_gate(out, name):
    fixture()
    found, dropped = units(T.data(name))
    pages = {u[1] for u in found}
    control = T.score_one(control_rows(T.data(name), pages))
    control["units"] = control.pop("paragraphs")
    gate = T.gate_one(found)
    gate["units"] = gate.pop("paragraphs")
    per = Counter(u[1] for u in found)
    res = dict(reading=name, dropped=dropped, pages_with_one_unit=sum(v == 1 for v in per.values()),
               units_by_language=dict(sorted(Counter(u[0] for u in found).items())), control=control,
               control_ok=passes(control), gate=gate)
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(name, "units", gate["units"], "pages", gate["pages"], "movable", gate["movable"], "E", round(gate["expected"], 2),
          "cut", gate["cut"], "control", res["control_ok"], round(control["ratio"], 3), "detected", gate["detected"],
          "false", gate["false"], "completed", gate["completed"], flush=True)


def run_score(out, name):
    old = json.loads((out / f"gate_{name}.json").read_text())
    found, _ = units(T.data(name))
    gate = old["gate"]
    check(len(found) == gate["units"], "units differ from the gate's")
    res = dict(reading=name, jump={})
    for k in ("all", "A", "B"):
        x = T.score_one([u for u in found if k in ("all", u[0])])
        x["units"] = x.pop("paragraphs")
        res["jump"][k] = x
    both = res["jump"]["all"]
    check(both["cut"] == gate["cut"] and abs(both["expected"] - gate["expected"]) < 1e-9, "null differs from the gate's")
    res["verdict"] = verdict(old["control_ok"], gate["testable"], both)
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(name, res["verdict"], both["observed"], round(both["expected"], 2), round(both["ratio"], 3), both["p"],
          [round(v, 3) for v in both["interval"]], flush=True)


def total_row(x):
    return (x["units"], x["pages"], x["observed"], f"{x['expected']:.1f}", f"{x['ratio']:.2f}",
            f"{x['interval'][0]:.2f} to {x['interval'][1]:.2f}", f"{x['p']:.4f}")


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    z = scores["ZL3b"]["jump"]["all"]
    total_head = ["Units", "Pages", "O", "E", "O/E", "95% page bootstrap", "p"]
    md = ["# T774: does the opener tie jump a gallows head to the paragraph before?\n",
          f"ZL3b decides: **{scores['ZL3b']['verdict']}**. O/E {z['ratio']:.2f} "
          f"({z['interval'][0]:.2f} to {z['interval'][1]:.2f}), p {z['p']:.4f}.\n", "## Units\n"]
    md += table(["Reading", "Same-page breaks", *(d.capitalize() for d in DROPS), "Units", "Currier A / B", "Pages",
                 "Pages with one unit", "Units that can move"],
                [(n, g["dropped"]["same-page breaks"], *(g["dropped"].get(k, 0) for k in DROPS), g["gate"]["units"],
                  f"{g['units_by_language'].get('A', 0)} / {g['units_by_language'].get('B', 0)}", g["gate"]["pages"],
                  g["pages_with_one_unit"], g["gate"]["movable"]) for n, g in gates.items()])
    md += ["", "## Control: adjacent continuing lines on the same pages\n"]
    md += table(["Reading", *total_head], [(n, *total_row(g["control"])) for n, g in gates.items()])
    md += ["", "## Power gate (exchanged data only)\n"]
    md += table(["Reading", "Units", "Exact E", "Null sd", "Cut (p < .05)", "Mean goal", "Mean planted", "Completed",
                 "Detected of 20", "False of 20", "Gate"],
                [(n, x["units"], f"{x['expected']:.2f}", f"{x['null_sd']:.2f}", x["cut"], f"{x['goal_mean']:.1f}",
                  f"{x['planted_mean']:.1f}", x["completed"], x["detected"], x["false"],
                  "testable" if x["testable"] else "untestable") for n, g in gates.items() for x in [g["gate"]]])
    md += ["", "## Previous paragraph's last opener above line 2's opener\n"]
    md += table(["Reading", "Language", *total_head],
                [(n, {"all": "A and B"}.get(k, k), *total_row(x)) for n, s in scores.items() for k, x in s["jump"].items()])
    md += ["", "## Per pair, A and B (descriptive): observed / expected\n"]
    md += table(["Reading", "Units", *NAMES7],
                [(n, label, *(f"{o}/{e:.1f}" for o, e in zip(x["counts"], x["counts_expected"])))
                 for n in READINGS for label, x in (("control", gates[n]["control"]), ("across the head", scores[n]["jump"]["all"]))])
    md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t774.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>pchor.ol
<f1r.2,+P0>    qokeedy.dy
<f1r.3,+P0>    daiin.ol<$>
<f1r.4,+P0>    <%>tshol.dy
<f1r.5,+P0>    ol.chedy
<f1r.6,+P0>    chedy.qol
<f1r.7,+P0>    sor.dal<$>
<f1r.8,+P0>    <%>daiin.ol
<f1r.9,+P0>    qol.dy<$>
<f1r.10,+P0>   <%>kchor.ol<$>
<f1r.11,+P0>   <%>fchor.dy
<f1r.12,+P0>   ?ol.dy<$>
<f1r.13,+P0>   <%>pol.dy
<f1r.14,+P0>   dal.ol<$>
<f1r.15,+P0>   <%>tol.dy
<f1r.16,+P0>   ?al.dy<$>
<f2r>    <! $L=B>
<f2r.1,@P0>    <%>pchor.ol
<f2r.2,+P0>    ykeedy.dy<$>
<f2r.3,+P0>    {cth}or.ol
<f2r.4,+P0>    sol.dy<$>
<f2r.5,+P0>    <%>{cth}or.ol
<f2r.6,+P0>    chedy.dy
<f2r.7,+P0>    qol.dy<$>
<f2r.8,+P0>    <%>@132;or.ol
<f2r.9,+P0>    shedy.dy<$>
<f3r>    <! $L=B>
<f3r.1,@P0>    <%>pol.dy
<f3r.2,+P0>    qol.dy
<f3r.3,+P0>    chedy.dy<$>
"""


def fixture():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        found, dropped = units(path)
        control = control_rows(path, {u[1] for u in found})
    check(found == [("A", "f1r", "d", "o"), ("B", "f2r", "s", "C"), ("B", "f2r", "q", "H")], f"units {found}")
    check(dropped == {"same-page breaks": 9, **{k: 1 for k in DROPS}}, f"dropped {dropped}")
    check(control == [("A", "f1r", "q", "d"), ("A", "f1r", "o", "C"), ("A", "f1r", "C", "s"), ("B", "f2r", "C", "q")],
          f"control {control}")
    rows = [("A", "x", "d", "q"), ("A", "x", "q", "d"), ("A", "y", "y", "o")]
    check(sorted(T.strata(rows)) == ["x", "y"], "strata")
    check(T.per_page(rows) == {"x": (1, 0.5), "y": (1, 1.0)}, f"page totals {T.per_page(rows)}")
    hit, low, wide = (dict(p=.04, ratio=1.2, interval=[1.0, 1.5]), dict(p=.5, ratio=1.0, interval=[.8, 1.2]),
                      dict(p=.2, ratio=1.1, interval=[.9, 1.4]))
    got = [verdict(c, t, x) for c, t, x in ((False, True, hit), (True, False, hit), (True, True, hit), (True, True, low),
                                             (True, True, wide))]
    check(got == ["void", "untestable", "carries", "glance holds", "undecided"], f"verdicts {got}")
    check(T.SEED == 774 and T.RATIO == 1.37 and T.HITS == 16 and T.COPIES == 20 and len(B.SEVEN_NAMES) == 7 and B.DRAWS == 10000
          and T.GALLOWS == set("ptkfG"), "constants")


if __name__ == "__main__":
    out = Path(OUT).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if PHASE == "fixture":
        fixture()
        print("fixture ok")
    elif PHASE == "gate":
        run_gate(out, REST[6])
    elif PHASE == "score":
        run_score(out, REST[6])
    else:
        run_report(out)
