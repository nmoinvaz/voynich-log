"""T772. Does a line's opener pair with the restart after a stem on the line above? Plan: results/t772/plan.md.

Usage: t772_restart.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ZL3b|IT2a] [--mutate=cross|lastgap|before|head|unread|strata|cut]
"""
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t770_second as M  # noqa: E402  (T770's exchanges, gate and verdict, with T658's classes and T739's plant)
sys.argv = [ARGS[0], *M.REST[:4]]
import t724_partners as Q  # noqa: E402  (brings T721's units, for the check against T724's published openers)
sys.argv = ARGS

T, B, H, W, MUTATE, check, table = M.T, M.B, M.H, M.W, M.MUTATE, M.check, M.table
OUT, PHASE, REST = M.OUT, M.PHASE, M.REST
if PHASE == "fixture" and not MUTATE:
    M.fixture()
M.SEED, M.RATIO = 772, 1.37
READINGS, NULLS, NAMES7 = M.READINGS, M.NULLS, M.NAMES7
WORDS = {"opener": "line n's opener (control)", "restart": "restart on line n"}
DROPS = ("continuing line pairs", "no stem split above", "opener above unreadable", "restart unreadable", "lower opener unreadable")


def units(path):
    """One row per line pair of a paragraph whose upper line has a drawing gap, and why the rest were dropped."""
    rows, written = H.marked(path), W.loader("written")(path)
    check([(r[0], r[1]) for r in rows] == [(x[0], x[1]) for x in written], "the two readers disagree on the lines")
    paras = T.paragraphs(rows)
    if MUTATE == "cross":
        pages = {}
        for p in paras:
            pages.setdefault(rows[p[0]][1], []).extend(p)
        paras = list(pages.values())
    out, dropped = [], Counter()
    for para in paras:
        for upper, lower in list(zip(para, para[1:]))[1 if MUTATE == "head" else 0:]:
            lang, page, words, gaps = written[upper][:4]
            dropped["continuing line pairs"] += 1
            after = [i for i, g in enumerate(gaps) if g]
            if not after:
                dropped["no stem split above"] += 1
                continue
            k = after[-1] if MUTATE == "lastgap" else after[0]
            if MUTATE == "before":
                k -= 1
            below = written[lower][2]
            if MUTATE == "unread":
                words, below = ([w for w in x if w[0] != "?"] for x in (words, below))
                k = min(k, len(words) - 1)
            first, restart, low = words[0][0], words[k][0], below[0][0]
            why = ("opener above unreadable" if first == "?" else "restart unreadable" if restart == "?"
                   else "lower opener unreadable" if low == "?" else None)
            if why:
                dropped[why] += 1
                continue
            out.append(dict(lang=lang, page=page, opener=T.classify(first), restart=T.classify(restart), lower=T.classify(low),
                            head=upper == para[0], below_split=any(written[lower][3])))
    return out, dict(dropped)


def rows_of(found, word, lang=None):
    """(page, line n's opener class, upper class, lower class) for one upper word."""
    return [(u["page"], u["opener"], u[word], u["lower"]) for u in found if lang in (None, u["lang"])]


def t724_openers(name):
    """T724's line-opener pairs, recomputed with its own reader and checked against its published totals."""
    us = Q.load(Path(M.DL).resolve(), name)
    by = B.strata([(u["page"], u["open"], u["own"]) for u in us])
    old = json.loads((HERE.parent / f"results/t724/score_{name}.json").read_text())["openers"]
    got = dict(units=len(us), observed=B.total(by), expected=sum(B.expected(by)))
    check(got["units"] == old["n"] and got["observed"] == old["total"] and abs(got["expected"] - old["expected"]) < 1e-9,
          f"T724's openers not reproduced: {got}")
    return got


def run_gate(out, name):
    fixture()
    found, dropped = units(T.data(name))
    rows = rows_of(found, "restart")
    control = M.score_rows(rows_of(found, "opener"))
    exact = {null: M.one_null(rows, null, M.Random(M.SEED)) for null in NULLS}
    res = dict(reading=name, units=len(found), pages=len({u["page"] for u in found}), dropped=dropped,
               head_above=sum(u["head"] for u in found), below_split=sum(u["below_split"] for u in found),
               t724=t724_openers(name),
               expected={n: exact[n]["expected"] for n in NULLS}, movable={n: exact[n]["movable"] for n in NULLS},
               control=control, control_ok=M.control_ok(control), gate=M.gate_rows(rows))
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    g = res["gate"]
    print(name, "units", res["units"], "E", {k: round(v, 1) for k, v in res["expected"].items()}, "control", res["control_ok"],
          "detected", g["detected"], "page only", g["detected_page"], "false", g["false"], "completed", g["completed"], flush=True)


def run_score(out, name):
    gate = json.loads((out / f"gate_{name}.json").read_text())
    found, _ = units(T.data(name))
    check(len(found) == gate["units"], "units differ from the gate's")
    res = dict(reading=name, restart={k: M.score_rows(rows_of(found, "restart", None if k == "all" else k)) for k in ("all", "A", "B")})
    both = res["restart"]["all"]
    for null in NULLS:
        check(abs(both[null]["expected"] - gate["expected"][null]) < 1e-9, f"{null}: expectation differs from the gate's")
    res["verdict"] = M.verdict(gate["gate"]["testable"], gate["control_ok"], both)
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(name, res["verdict"], both["observed"], {n: (round(both[n]["expected"], 1), round(both[n]["ratio"], 3), both[n]["p"],
                                                       [round(v, 3) for v in both[n]["interval"]]) for n in NULLS}, flush=True)


def total_row(x, null):
    y = x[null]
    return (x["units"], NULLS[null], y["observed"], f"{y['expected']:.1f}", f"{y['ratio']:.2f}",
            f"{y['interval'][0]:.2f} to {y['interval'][1]:.2f}", f"{y['p']:.4f}")


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    total_head = ["Units", "Exchange", "O", "E", "O/E", "95% page bootstrap", "p"]
    md = ["# T772: does a line's opener pair with the restart after a stem on the line above?\n",
          f"ZL3b decides: **{scores['ZL3b']['verdict']}**.\n", "## Units\n"]
    md += table(["Reading", *(d.capitalize() for d in DROPS), "Units", "Pages", "Line n is a paragraph's first", "Line n+1 also split",
                 "T724's units"],
                [(n, *(g["dropped"].get(k, 0) for k in DROPS), g["units"], g["pages"], g["head_above"], g["below_split"],
                  g["t724"]["units"]) for n, g in gates.items()])
    md += ["", "## Control: line n's opener, same units\n"]
    md += table(["Reading", *total_head], [(n, *total_row(g["control"], null)) for n, g in gates.items() for null in NULLS])
    md += ["", "The page x opener class exchange holds the control's pairs fixed, so its row reads O = E by construction. "
           "The control is judged on the page exchange.\n", "## Power gate (exchanged data only)\n"]
    md += table(["Reading", "Units", "Exact E (page)", "Exact E (class)", "Null sd", "Cut (p < .05)", "Mean goal", "Mean planted",
                 "Completed", "Detected, page only", "Detected, both", "False, both", "Gate"],
                [(n, x["units"], f"{x['expected']:.2f}", f"{g['expected']['class']:.2f}", f"{x['null_sd']:.2f}", x["cut"],
                  f"{x['goal_mean']:.1f}", f"{x['planted_mean']:.1f}", x["completed"], x["detected_page"], x["detected"], x["false"],
                  "testable" if x["testable"] else "untestable") for n, g in gates.items() for x in [g["gate"]]])
    md += ["", "## The restart on line n against the opener below\n"]
    md += table(["Reading", "Language", *total_head],
                [(n, {"all": "A and B"}.get(k, k), *total_row(x, null)) for n, s in scores.items()
                 for k, x in s["restart"].items() for null in NULLS])
    md += ["", "## Per pair, A and B (descriptive): observed / expected under the page exchange\n"]
    md += table(["Reading", "Upper word", *NAMES7],
                [(n, WORDS[word], *(f"{o}/{e:.1f}" for o, e in zip(x["counts"], x["page"]["counts_expected"])))
                 for n in READINGS for word, x in (("opener", gates[n]["control"]), ("restart", scores[n]["restart"]["all"]))])
    md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t772.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>daiin.qo<->ol.dy
<f1r.2,+P0>    qokeedy.shedy.<->chol.<->sor
<f1r.3,+P0>    ol.dy
<f1r.4,+P0>    chedy.qol
<f1r.5,+P0>    sor.<->?al.y
<f1r.6,+P0>    ykeedy.<->dal
<f1r.7,+P0>    ?ol.kal<$>
<f1r.8,+P0>    <%>pchor.<->shol
<f1r.9,+P0>    dy.ol<$>
<f2r>    <! $L=B>
<f2r.1,@P0>    <%>?.dy<->tol
<f2r.2,+P0>    dal.<->kol
<f2r.3,+P0>    o.@100;y<$>
"""


def fixture():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        found, dropped = units(path)
    got = [(u["page"], u["opener"], u["restart"], u["lower"], u["head"], u["below_split"]) for u in found]
    check(got == [("f1r", "d", "o", "q", True, True), ("f1r", "q", "C", "o", False, False), ("f1r", "p", "H", "d", True, False),
                  ("f2r", "d", "k", "o", False, False)], f"units {got}")
    check(dropped == {"continuing line pairs": 9, "no stem split above": 2, "restart unreadable": 1, "lower opener unreadable": 1,
                      "opener above unreadable": 1}, f"dropped {dropped}")
    rows = [("x", "d", "q", "C"), ("x", "d", "q", "C"), ("x", "q", "d", "o"), ("x", "q", "d", "o")]
    check(sorted(M.strata(rows, "page")) == ["x"] and sorted(M.strata(rows, "class")) == [("x", "d"), ("x", "q")], "strata")
    check(rows_of([dict(lang="A", page="x", opener="d", restart="q", lower="C")], "restart", "A") == [("x", "d", "q", "C")]
          and rows_of([dict(lang="A", page="x", opener="d", restart="q", lower="C")], "opener", "B") == [], "rows")
    check(M.SEED == 772 and M.RATIO == 1.37 and M.HITS == 16 and len(B.SEVEN_NAMES) == 7 and B.DRAWS == 10000, "constants")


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
