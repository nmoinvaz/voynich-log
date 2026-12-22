"""T770. Does a line's opener pair with the second word of the line above? Plan: results/t770/plan.md.

Usage: t770_second.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ZL3b|IT2a] [--mutate=head|cross|opener|skip|strata|cut]
"""
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
REST = [a for a in ARGS[1:] if not a.startswith("--")]
REPO, BIBLES, SCRIPTS, DL, OUT, PHASE = REST[:6]
sys.argv = [ARGS[0], *REST[:6]]
import t767_head as T  # noqa: E402  (brings T762's loader, T760's lines, T658's classes and T739's plant)
sys.argv = ARGS

B, G, P, H, W = T.B, T.G, T.P, T.H, T.W
check, table, central = T.check, T.table, T.central
SEED, COPIES, BOOT = 770, 20, 2000
HITS = 15 if MUTATE == "cut" else 16
RATIO, LEVEL = 1.31, .05
PAIRABLE = set("yodsq")
READINGS = ("ZL3b", "IT2a")
NULLS = {"page": "page", "class": "page x opener class"}
WORDS = {"opener": "first word (control)", "second": "second word", "third": "third word"}
NAMES7 = T.NAMES7


def units(path):
    """One row per continuing line pair with a pairable opener above, and why the rest were dropped."""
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
        for upper, lower in list(zip(para, para[1:]))[0 if MUTATE == "head" else 1:]:
            lang, page, words, gaps = written[upper][:4]
            dropped["continuing line pairs"] += 1
            opener = T.classify(words[0][0])
            if opener not in PAIRABLE and MUTATE != "opener":
                dropped["opener above starts no pair"] += 1
                continue
            readable = [i for i, w in enumerate(words) if MUTATE == "skip" or w[0] != "?"]
            if len(readable) < 2:
                dropped["no second readable word above"] += 1
                continue
            below = written[lower][2][0]
            if below[0] == "?":
                dropped["lower opener unreadable"] += 1
                continue
            out.append(dict(lang=lang, page=page, opener=opener, second=T.classify(words[readable[1]][0]),
                            third=T.classify(words[readable[2]][0]) if len(readable) > 2 else None,
                            lower=T.classify(below[0]), gap=any(gaps[1:readable[1] + 1])))
    return out, dict(dropped)


def rows_of(found, word, lang=None):
    """(page, opener class, upper class, lower class) for one upper word."""
    return [(u["page"], u["opener"], u[word], u["lower"]) for u in found if u[word] is not None and lang in (None, u["lang"])]


def strata(rows, null):
    by_class = null == "class" and MUTATE != "strata"
    return B.strata([((page, opener) if by_class else page, a, b) for page, opener, a, b in rows])


def per_page(rows, null):
    """page -> (observed, exact expected) under one exchange."""
    out = {}
    for key, pair in strata(rows, null).items():
        page = key[0] if isinstance(key, tuple) else key
        o, e = out.get(page, (0, 0.0))
        out[page] = (o + B.total({key: pair}), e + sum(B.expected({key: pair})))
    return out


def interval(per):
    rng, pages = Random(SEED), sorted(per)
    return central(T.ratio_of(per, rng.choices(pages, k=len(pages))) for _ in range(BOOT))


def one_null(rows, null, rng):
    by = strata(rows, null)
    draws, e, _, sd, cut = T.null_and_cut(by, len(rows), rng)
    observed = B.total(by)
    return dict(observed=observed, expected=e, ratio=observed / e, p=B.T.tail(draws, observed), sd=sd, cut=cut,
                movable=sum(len(a) for a, _ in by.values() if len(a) > 1), strata=len(by), counts_expected=B.expected(by))


def passes(x):
    return x["p"] < LEVEL and x["ratio"] > 1


def score_rows(rows):
    res = dict(units=len(rows), pages=len({r[0] for r in rows}), observed=B.total(strata(rows, "page")),
               counts=B.counts(strata(rows, "page")))
    for null in NULLS:
        x = one_null(rows, null, Random(SEED))
        x["interval"] = interval(per_page(rows, null))
        res[null] = x
    return res


def carries(rows, draws, expected, rng):
    """The decision rule on one copy: (excess under the page exchange, excess under both)."""
    observed = B.total(strata(rows, "page"))
    page = B.T.tail(draws, observed) < LEVEL and observed > expected
    return page, page and passes(one_null(rows, "class", rng))


def gate_rows(rows):
    by, rng = strata(rows, "page"), Random(SEED)
    openers = {}
    for page, opener, _, _ in rows:
        openers.setdefault(page, []).append(opener)

    def rebuilt(text):
        return [(page, o, a, b) for page, (up, low) in text.items() for o, a, b in zip(openers[page], up, low)]

    n = len(rows)
    null, e, _, sd, cut = T.null_and_cut(by, n, rng)
    check(sorted(rebuilt(by)) == sorted(rows), "rows do not rebuild from the page strata")
    fresh = [B.exchanged(by, rng) for _ in range(COPIES)]
    false = sum(carries(rebuilt(f), null, e, rng)[1] for f in fresh)
    done = found = found_page = 0
    goals, planted = [], []
    for k, f in enumerate(fresh):
        goal = P.binomial(n, min(1.0, RATIO * e / n), rng)
        text, ok = G.plant(f, goal, rng)
        B.check_plant(f, text)
        page, both = carries(rebuilt(text), null, e, rng)
        done += ok
        found_page += ok and page
        found += ok and both
        goals.append(goal)
        planted.append(B.total(text))
        print(f"copy {k + 1}: goal {goal}, planted {planted[-1]}, page {page}, both {both}", flush=True)
    return dict(units=n, pages=len(by), expected=e, null_sd=sd, cut=cut, goal_mean=sum(goals) / COPIES,
                planted_mean=sum(planted) / COPIES, completed=done, detected_page=found_page, detected=found, false=false,
                testable=found >= HITS)


def control_ok(scores):
    """Page exchange only: the class exchange cannot move the opener against the lower opener."""
    return passes(scores["page"])


def verdict(testable, control, both):
    """both: the second word's scores under the two exchanges."""
    if not control:
        return "void"
    if not testable:
        return "untestable"
    if all(passes(both[n]) for n in NULLS):
        return "carries"
    return "glance holds" if all(both[n]["interval"][1] < RATIO for n in NULLS) else "undecided"


def run_gate(out, name):
    fixture()
    found, dropped = units(T.data(name))
    rows = rows_of(found, "second")
    control = score_rows(rows_of(found, "opener"))
    check(control["units"] == len(rows), "the control is not on the same units")
    exact = {null: one_null(rows, null, Random(SEED)) for null in NULLS}
    res = dict(reading=name, units=len(found), pages=len({u["page"] for u in found}), dropped=dropped,
               second_after_gap=sum(u["gap"] for u in found), third_units=len(rows_of(found, "third")),
               expected={n: exact[n]["expected"] for n in NULLS}, movable={n: exact[n]["movable"] for n in NULLS},
               control=control, control_ok=control_ok(control), gate=gate_rows(rows))
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    g = res["gate"]
    print(name, "units", res["units"], "E", {k: round(v, 1) for k, v in res["expected"].items()}, "control", res["control_ok"],
          "detected", g["detected"], "page only", g["detected_page"], "false", g["false"], "completed", g["completed"], flush=True)


def run_score(out, name):
    gate = json.loads((out / f"gate_{name}.json").read_text())
    found, _ = units(T.data(name))
    check(len(found) == gate["units"], "units differ from the gate's")
    res = dict(reading=name, words={})
    for word in ("second", "third"):
        res["words"][word] = {k: score_rows(rows_of(found, word, None if k == "all" else k)) for k in ("all", "A", "B")}
    second = res["words"]["second"]["all"]
    for null in NULLS:
        check(abs(second[null]["expected"] - gate["expected"][null]) < 1e-9, f"{null}: expectation differs from the gate's")
    res["verdict"] = verdict(gate["gate"]["testable"], gate["control_ok"], second)
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(name, res["verdict"], second["observed"], {n: (round(second[n]["expected"], 1), round(second[n]["ratio"], 3), second[n]["p"],
                                                        [round(v, 3) for v in second[n]["interval"]]) for n in NULLS}, flush=True)


def total_row(x, null):
    y = x[null]
    return (x["units"], NULLS[null], y["observed"], f"{y['expected']:.1f}", f"{y['ratio']:.2f}",
            f"{y['interval'][0]:.2f} to {y['interval'][1]:.2f}", f"{y['p']:.4f}")


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    z = scores["ZL3b"]
    total_head = ["Units", "Exchange", "O", "E", "O/E", "95% page bootstrap", "p"]
    md = ["# T770: does a line's opener pair with the second word of the line above?\n",
          f"ZL3b decides: **{z['verdict']}**.\n", "## Units\n"]
    keys = ["continuing line pairs", "opener above starts no pair", "no second readable word above", "lower opener unreadable"]
    md += table(["Reading", "Continuing line pairs", "Opener above starts no pair", "No second word above", "Lower opener `?`", "Units",
                 "Pages", "Second word follows a stem", "Units with a third word"],
                [(n, *(g["dropped"].get(k, 0) for k in keys), g["units"], g["pages"], g["second_after_gap"], g["third_units"])
                 for n, g in gates.items()])
    md += ["", "## Control: the first word above, same units\n"]
    md += table(["Reading", *total_head], [(n, *total_row(g["control"], null)) for n, g in gates.items() for null in NULLS])
    md += ["", "The page x opener class exchange holds the control's pairs fixed, so its row reads O = E by construction. "
           "The control is judged on the page exchange.\n", "## Power gate (exchanged data only)\n"]
    md += table(["Reading", "Units", "Exact E (page)", "Null sd", "Cut (p < .05)", "Mean goal", "Mean planted", "Completed",
                 "Detected, page only", "Detected, both", "False, both", "Gate"],
                [(n, x["units"], f"{x['expected']:.2f}", f"{x['null_sd']:.2f}", x["cut"], f"{x['goal_mean']:.1f}",
                  f"{x['planted_mean']:.1f}", x["completed"], x["detected_page"], x["detected"], x["false"],
                  "testable" if x["testable"] else "untestable") for n, g in gates.items() for x in [g["gate"]]])
    for word in ("second", "third"):
        md += ["", f"## The {WORDS[word]} above against the opener below\n"]
        md += table(["Reading", "Language", *total_head],
                    [(n, {"all": "A and B"}.get(k, k), *total_row(x, null)) for n, s in scores.items()
                     for k, x in s["words"][word].items() for null in NULLS])
    md += ["", "## Per pair, A and B (descriptive): observed / expected under the page exchange\n"]
    md += table(["Reading", "Upper word", *NAMES7],
                [(n, WORDS[word], *(f"{o}/{e:.1f}" for o, e in zip(x["counts"], x["page"]["counts_expected"])))
                 for n in READINGS for word, x in (("opener", gates[n]["control"]), ("second", scores[n]["words"]["second"]["all"]),
                                                   ("third", scores[n]["words"]["third"]["all"]))])
    md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t770.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>daiin.qo.ol
<f1r.2,+P0>    qokeedy.?x.shedy.ol
<f1r.3,+P0>    ol.dy
<f1r.4,+P0>    chedy.qol.or
<f1r.5,+P0>    sor.{cth}y.<->dal.y
<f1r.6,+P0>    ykeedy<$>
<f1r.7,+P0>    <%>pchor.ol
<f1r.8,+P0>    daiin.?.ol
<f1r.9,+P0>    ?ol.dy
<f1r.10,+P0>   dy.shol
<f1r.11,+P0>   qol.<->chol.sor
<f1r.12,+P0>   qol<$>
<f2r>    <! $L=B>
<f2r.1,@P0>    <%>tol.dy
<f2r.2,+P0>    dal.kol
<f2r.3,+P0>    o.@100;y
<f2r.4,+P0>    ?.dy
<f2r.5,+P0>    sol
<f2r.6,+P0>    dy.dy<$>
"""


def fixture():
    P.fixture()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        found, dropped = units(path)
    got = [(u["page"], u["opener"], u["second"], u["third"], u["lower"], u["gap"]) for u in found]
    check(got == [("f1r", "q", "H", "o", "o", False), ("f1r", "o", "d", None, "C", False), ("f1r", "s", "t", "d", "y", False),
                  ("f1r", "d", "H", None, "q", False), ("f1r", "q", "C", "s", "q", True), ("f2r", "d", "k", None, "o", False)],
          f"units {got}")
    check(dropped == {"continuing line pairs": 12, "opener above starts no pair": 3, "no second readable word above": 1,
                      "lower opener unreadable": 2}, f"dropped {dropped}")
    rows = [("x", "d", "q", "C"), ("x", "d", "q", "C"), ("x", "q", "d", "o"), ("x", "q", "d", "o")]
    check(sorted(strata(rows, "page")) == ["x"] and sorted(strata(rows, "class")) == [("x", "d"), ("x", "q")], "strata")
    check(per_page(rows, "page") == {"x": (2, 1.0)} and per_page(rows, "class") == {"x": (2, 2.0)},
          f"page totals {per_page(rows, 'page')} {per_page(rows, 'class')}")
    openers = [("x", "q", "q", "C"), ("x", "q", "q", "C"), ("x", "d", "d", "o"), ("x", "d", "d", "o")]
    check(one_null(openers, "class", Random(1))["p"] == 1, "the class exchange moved the control")
    check(interval({"x": (3, 2.0), "y": (6, 4.0)}) == [1.5, 1.5], "bootstrap of a constant ratio")
    hit, miss, low = (dict(p=.04, ratio=1.2, interval=[1, 1.4]), dict(p=.2, ratio=1.1, interval=[.9, 1.4]),
                      dict(p=.5, ratio=1.0, interval=[.8, 1.2]))
    cases = [(True, False, hit, hit), (False, True, hit, hit), (True, True, hit, hit), (True, True, low, low), (True, True, hit, low),
             (True, True, low, miss)]
    got = [verdict(t, c, dict(page=a, **{"class": b})) for t, c, a, b in cases]
    check(got == ["void", "untestable", "carries", "glance holds", "undecided", "undecided"], f"verdicts {got}")
    check(HITS == 16 and RATIO == 1.31 and len(B.SEVEN_NAMES) == 7 and B.DRAWS == 10000, "constants")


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
