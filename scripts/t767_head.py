"""T767. Does a paragraph's second line pair with the text after the gallows head? Plan: results/t767/plan.md.

Usage: t767_head.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ZL3b|IT2a] [--mutate=gallows|skip|strata|cut]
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
sys.argv = [ARGS[0], REPO, BIBLES, DL]
import t762_rerun as W  # noqa: E402  (first: it sets the argv the older modules read on import)
sys.argv = [ARGS[0], REPO, BIBLES, SCRIPTS, DL]
import t739_gate as P  # noqa: E402
import t760_heads as H  # noqa: E402
from t418a_recto_head import paragraphs  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

B, G = P.B, P.G
SEED, COPIES, BOOT = 767, 20, 2000
HITS = 15 if MUTATE == "cut" else 16
RATIO, LEVEL = 1.37, .05
GALLOWS = set("ptkfG")
READINGS = ("ZL3b", "IT2a")
CANDIDATES = {"a": "line 1's second word", "b": "the glyph after the head's gallows"}
NAMES7 = [f"{a}>{b}" for a, b in (("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh"))]


def check(ok, what):
    if not ok:
        raise ValueError(what)


def heads(path):
    """(language, page, line 1 words, line 2 words) for each paragraph of two or more lines whose head opens on a gallows."""
    rows, written = H.marked(path), W.loader("written")(path)
    check([(r[0], r[1]) for r in rows] == [(x[0], x[1]) for x in written], "the two readers disagree on the lines")
    out = []
    for para in paragraphs(rows):
        row = rows[para[0]]
        if not row[4] or len(para) < 2 or H.classify(row[2]) not in GALLOWS:
            continue
        first, second = written[para[0]][2], written[para[1]][2]
        check(first[0] == W.units(row[2]), f"head word differs: {row[2]}")
        out.append((row[0], row[1], first, second))
    return out


def upper(line, candidate):
    """The candidate's first-glyph class, or None when line 1 has none."""
    if candidate == "a":
        words = line if MUTATE == "skip" else [w for w in line if w[0] != "?"]
        return classify(words[1][0]) if len(words) > 1 else None
    head, at = line[0], 0 if MUTATE == "gallows" else 1
    return classify(head[at]) if len(head) > at and head[at] != "?" else None


def rows_of(units, candidate):
    """(language, page, upper class, lower class)."""
    out = []
    for lang, page, first, second in units:
        a = upper(first, candidate)
        if a is not None and second[0][0] != "?":
            out.append((lang, page, a, classify(second[0][0])))
    return out


def strata(rows):
    return B.strata([(lang if MUTATE == "strata" else page, a, b) for lang, page, a, b in rows])


def null_and_cut(by, n, rng):
    null = B.null_of(by, rng)
    e = sum(B.expected(by))
    mean = sum(null) / len(null)
    sd = (sum((x - mean) ** 2 for x in null) / len(null)) ** .5
    check(abs(mean - e) <= 4 * sd / len(null) ** .5 + 1e-9, f"simulated mean {mean} differs from exact {e}")
    cut = next((x for x in range(n + 2) if B.T.tail(null, x) < LEVEL), None)
    return null, e, mean, sd, cut


def gate_one(rows):
    by, rng = strata(rows), Random(SEED)
    n = len(rows)
    null, e, mean, sd, cut = null_and_cut(by, n, rng)
    fresh = [B.exchanged(by, rng) for _ in range(COPIES)]
    false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
    done = found = 0
    goals, planted = [], []
    for f in fresh:
        goal = P.binomial(n, min(1.0, RATIO * e / n), rng)
        text, ok = G.plant(f, goal, rng)
        B.check_plant(f, text)
        done += ok
        found += ok and B.T.tail(null, B.total(text)) < LEVEL
        goals.append(goal)
        planted.append(B.total(text))
    return dict(paragraphs=n, pages=len(by), movable=sum(len(a) for a, _ in by.values() if len(a) > 1), expected=e,
                null_mean=mean, null_sd=sd, cut=cut, goal_mean=sum(goals) / COPIES, planted_mean=sum(planted) / COPIES,
                completed=done, detected=found, false=false, testable=found >= HITS)


def per_page(rows):
    """page -> (observed, exact expected)."""
    return {k: (B.total({k: v}), sum(B.expected({k: v}))) for k, v in strata(rows).items()}


def ratio_of(table, pick):
    e = sum(table.get(p, (0, 0))[1] for p in pick)
    return sum(table.get(p, (0, 0))[0] for p in pick) / e if e else float("nan")


def central(values):
    values = sorted(values)
    return [values[int(.025 * len(values))], values[int(.975 * len(values)) - 1]]


def interval(table):
    rng, pages = Random(SEED), sorted(table)
    return central(ratio_of(table, rng.choices(pages, k=len(pages))) for _ in range(BOOT))


def paired(x, y):
    """O/E(x) - O/E(y) over the same page draws."""
    rng, pages = Random(SEED), sorted(set(x) | set(y))
    draws = []
    for _ in range(BOOT):
        pick = rng.choices(pages, k=len(pages))
        draws.append(ratio_of(x, pick) - ratio_of(y, pick))
    return dict(pages=len(pages), difference=ratio_of(x, pages) - ratio_of(y, pages), interval=central(draws),
                share_not_above=sum(d <= 0 for d in draws) / BOOT)


def score_one(rows):
    by, n = strata(rows), len(rows)
    null, e, _, _, cut = null_and_cut(by, n, Random(SEED))
    observed = B.total(by)
    return dict(paragraphs=n, pages=len(by), observed=observed, expected=e, ratio=observed / e, p=B.T.tail(null, observed),
                cut=cut, interval=interval(per_page(rows)), counts=B.counts(by), counts_expected=B.expected(by))


def verdict(testable, p, ratio):
    if not testable:
        return "untestable"
    return "carries" if p < LEVEL and ratio > 1 else "does not carry"


def overall(verdicts):
    if "carries" in verdicts:
        return "supported"
    return "refuted" if all(v == "does not carry" for v in verdicts) else "undecided"


def t705_split(path):
    """T705's first-line-above-second rows, split by whether line 1 opens on a gallows."""
    rows = B.inside(B.paragraphs(path))
    out = {}
    for label, keep in (("gallows", lambda a: a in "ptkf"), ("other", lambda a: a not in "ptkf")):
        by = B.strata([r for r in rows if keep(r[1])])
        out[label] = dict(rows=sum(len(a) for a, _ in by.values()), seven=B.total(by))
    return out


def data(name):
    return Path(REPO).resolve() / f"voynich_20261028/data/{name}-n.txt"


def run_gate(out, name):
    fixture()
    units = heads(data(name))
    per = Counter(u[1] for u in units)
    res = dict(reading=name, heads=len(units), head_pages=len(per), heads_alone_on_page=sum(v == 1 for v in per.values()),
               lower_unreadable=sum(u[3][0][0] == "?" for u in units), lone=sum(len(u[2][0]) == 1 for u in units),
               candidates={c: gate_one(rows_of(units, c)) for c in CANDIDATES})
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    for c, g in res["candidates"].items():
        print(name, c, {k: round(v, 2) if isinstance(v, float) else v for k, v in g.items()}, flush=True)


def run_score(out, name):
    gate = json.loads((out / f"gate_{name}.json").read_text())
    units = heads(data(name))
    res = dict(reading=name, candidates={})
    for c in CANDIDATES:
        rows, g = rows_of(units, c), gate["candidates"][c]
        check(len(rows) == g["paragraphs"], f"{c}: paragraphs differ from the gate's")
        row = {"all": score_one(rows)}
        check(row["all"]["cut"] == g["cut"], f"{c}: null differs from the gate's")
        for lang in "AB":
            row[lang] = score_one([r for r in rows if r[0] == lang])
        row["verdict"] = verdict(g["testable"], row["all"]["p"], row["all"]["ratio"])
        row["upper_classes"] = dict(Counter(r[2] for r in rows).most_common())
        res["candidates"][c] = row
    found = [res["candidates"][c]["verdict"] for c in CANDIDATES]
    res["overall"] = overall(found)
    res["paired"] = paired(per_page(rows_of(units, "a")), per_page(rows_of(units, "b"))) if found == ["carries"] * 2 else None
    res["lone"] = [dict(page=u[1], head="".join(u[2][0]), second="".join(u[2][1]) if len(u[2]) > 1 else "-",
                        below="".join(u[3][0])) for u in units if len(u[2][0]) == 1]
    res["t705"] = t705_split(data(name))
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    for c, row in res["candidates"].items():
        a = row["all"]
        print(name, c, row["verdict"], a["observed"], round(a["expected"], 1), round(a["ratio"], 3), a["p"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS}
    z = scores["ZL3b"]
    md = ["# T767: does a paragraph's second line pair with the text after the gallows head?\n",
          f"ZL3b decides. Candidate (a), line 1's second word: **{z['candidates']['a']['verdict']}**. Candidate (b), the glyph after the "
          f"head's gallows: **{z['candidates']['b']['verdict']}**. Hypothesis: **{z['overall']}**.\n",
          "## Units\n"]
    md += table(["Reading", "Gallows paragraphs of 2+ lines", "Pages", "Pages with one", "Line 2 opens on `?`", "Lone gallows head",
                 "(a) scored", "(b) scored"],
                [(n, g["heads"], g["head_pages"], g["heads_alone_on_page"], g["lower_unreadable"], g["lone"],
                  g["candidates"]["a"]["paragraphs"], g["candidates"]["b"]["paragraphs"]) for n, g in gates.items()])
    md += ["", "## Power gate (exchanged data only)\n"]
    md += table(["Reading", "Candidate", "Paragraphs", "On pages with 2+", "Exact E", "Null sd", "Cut (p < .05)", "Mean goal",
                 "Mean planted", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, c, g["paragraphs"], g["movable"], f"{g['expected']:.2f}", f"{g['null_sd']:.2f}", g["cut"], f"{g['goal_mean']:.1f}",
                  f"{g['planted_mean']:.1f}", g["completed"], g["detected"], g["false"], "testable" if g["testable"] else "untestable")
                 for n, gate in gates.items() for c, g in gate["candidates"].items()])
    md += ["", "## Seven-pair totals\n"]
    md += table(["Reading", "Candidate", "Language", "Paragraphs", "O", "E", "O/E", "95% page bootstrap", "p", "Verdict"],
                [(n, c, {"all": "A and B"}.get(k, k), x["paragraphs"], x["observed"], f"{x['expected']:.1f}", f"{x['ratio']:.2f}",
                  f"{x['interval'][0]:.2f} to {x['interval'][1]:.2f}", f"{x['p']:.4f}",
                  row["verdict"] if n == "ZL3b" and k == "all" else "-")
                 for n, s in scores.items() for c, row in s["candidates"].items() for k, x in ((k, row[k]) for k in ("all", "A", "B"))])
    md += ["", "## Per pair, A and B (descriptive): observed / expected\n"]
    md += table(["Reading", "Candidate", *NAMES7],
                [(n, c, *(f"{o}/{e:.1f}" for o, e in zip(row["all"]["counts"], row["all"]["counts_expected"])))
                 for n, s in scores.items() for c, row in s["candidates"].items()])
    classes = ["q", "C", "H", "o", "d", "y", "s", "t", "k", "p", "f", "X"]
    md += ["", "## Upper classes (descriptive)\n", "The pairs start from q, o, d, y and s only.\n"]
    md += table(["Reading", "Candidate", "q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f", "other"],
                [(n, c, *(row["upper_classes"].get(k, 0) for k in classes)) for n, s in scores.items() for c, row in s["candidates"].items()])
    md += ["", "## Paired comparison\n"]
    if any(s["paired"] for s in scores.values()):
        md += table(["Reading", "Pages", "O/E(a) - O/E(b)", "95% page bootstrap", "Share of draws at or below 0"],
                    [(n, p["pages"], f"{p['difference']:+.2f}", f"{p['interval'][0]:+.2f} to {p['interval'][1]:+.2f}", f"{p['share_not_above']:.3f}")
                     for n, s in scores.items() for p in [s["paired"]] if p])
    else:
        md.append("Not run: it applies only when both candidates carry.")
    md += ["", "## Paragraphs whose head is a lone gallows word\n"]
    lone = [(n, x["page"], f"`{x['head']}`", f"`{x['second']}`", f"`{x['below']}`") for n, s in scores.items() for x in s["lone"]]
    md += table(["Reading", "Page", "Head", "Line 1's second word", "Line 2's opener"], lone) if lone else ["None."]
    md += ["", "## T705's first-line-above-second count, split by line 1's opener\n"]
    md += table(["Reading", "Line 1 opens on", "Paragraphs", "Seven pairs"],
                [(n, label, s["t705"][key]["rows"], s["t705"][key]["seven"]) for n, s in scores.items()
                 for key, label in (("gallows", "p, t, k, f or a bench gallows"), ("other", "anything else"))])
    md.append("")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t767.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>pchor.daiin.ol
<f1r.2,+P0>    qokeedy.dy<$>
<f1r.3,+P0>    <%>tol.?x.shedy
<f1r.4,+P0>    qol<$>
<f1r.5,+P0>    <%>k.ydy
<f1r.6,+P0>    odaiin<$>
<f1r.7,+P0>    <%>daiin.ol
<f1r.8,+P0>    qol<$>
<f1r.9,+P0>    <%>pol.y<$>
<f1r.10,@P0>   pol.dy
<f1r.11,+P0>   qol<$>
<f2r>    <! $L=B>
<f2r.1,@P0>    <%>cphol.or
<f2r.2,+P0>    sor<$>
<f2r.3,+P0>    <%>{c@132;h}oo.@100;y
<f2r.4,+P0>    dal<$>
<f2r.5,+P0>    <%>fol.dy
<f2r.6,+P0>    ?ol<$>
<f2r.7,+P0>    <%>tedy.dy
<f2r.8,+P0>    chol
<f3r>    <! $L=B>
<f3r.1,@P0>    <%>kchy.sain
<f3r.2,+P0>    ycheor<$>
"""


def fixture():
    P.fixture()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        units = heads(path)
    check(["".join(u[2][0]) for u in units] == ["pchor", "tol", "k", "cphol", "{c@132;h}oo", "fol", "tedy", "kchy"],
          f"heads {[u[2][0] for u in units]}")
    a = [r[1:] for r in rows_of(units, "a")]
    check(a == [("f1r", "d", "q"), ("f1r", "H", "q"), ("f1r", "y", "o"), ("f2r", "o", "s"), ("f2r", "X", "d"), ("f2r", "d", "C"),
                ("f3r", "s", "y")], f"candidate a {a}")
    b = [r[1:] for r in rows_of(units, "b")]
    check(b == [("f1r", "C", "q"), ("f1r", "o", "q"), ("f2r", "o", "s"), ("f2r", "o", "d"), ("f2r", "X", "C"), ("f3r", "C", "y")],
          f"candidate b {b}")
    table_a = per_page(rows_of(units, "a"))
    check(sorted(table_a) == ["f1r", "f2r", "f3r"], f"strata {sorted(table_a)}")
    check(table_a["f1r"][0] == 2 and abs(table_a["f1r"][1] - 1) < 1e-12, f"page total {table_a['f1r']}")
    check(interval({"x": (3, 2.0), "y": (6, 4.0)}) == [1.5, 1.5], "bootstrap of a constant ratio")
    same = paired({"x": (3, 2.0), "y": (1, 4.0)}, {"x": (3, 2.0), "y": (1, 4.0)})
    check(same["difference"] == 0 and same["interval"] == [0, 0] and same["share_not_above"] == 1, "paired with itself")
    check([verdict(*v) for v in ((True, .04, 1.2), (True, .05, 1.2), (True, .04, 1.0), (False, .001, 2.0))]
          == ["carries", "does not carry", "does not carry", "untestable"], "verdicts")
    check([overall(v) for v in (["carries", "untestable"], ["does not carry"] * 2, ["does not carry", "untestable"])]
          == ["supported", "refuted", "undecided"], "overall")
    check(HITS == 16 and len(B.SEVEN_NAMES) == 7 and B.DRAWS == 10000, "constants")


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
