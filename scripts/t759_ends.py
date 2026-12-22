"""T759. Do line-final words pair with the line-final word above? Plan: results/t759/plan.md.

Usage: t759_ends.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Units are T343's consecutive continuing paragraph lines; the pair is each line's last word, upper then lower.
"""
import json
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
import t739_gate as H  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

B, G, classify = T.B, T.G, T.classify
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, LEVEL, RATIO, CODES = 759, 20, .05, 1.37, T.CODES
HITS = 15 if MUTATE == "cut" else 16
LIMIT = 1.2
READINGS = ("ZL3b", "IT2a")
SEVEN_NAMES = B.SEVEN_NAMES


def units(L):
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]:
            continue
        out.append(dict(page=b[1], up=a[2][-1], lo=b[2][-1], nu=len(a[2]), nl=len(b[2])))
    return out


def rows(us, glyph="first"):
    pick = (lambda w: w[-1]) if glyph == "last" else (lambda w: w[0])
    if MUTATE == "lastglyph":
        pick = lambda w: w[-1]  # noqa: E731
    return [(u["page"], classify(pick(u["up"])), classify(pick(u["lo"]))) for u in us]


def near(u):
    return abs(u["nu"] - u["nl"]) <= 1


def verdict(testable, p, oe, hi):
    if not testable:
        return "untestable"
    if p < LEVEL and (oe > 1 or MUTATE == "any"):
        return "pair"
    if p >= LEVEL and (hi <= LIMIT if MUTATE == "strict" else hi < LIMIT):
        return "do not pair"
    return "mixed"


def enough(h):
    return h >= HITS


def fixture():
    T.fixture()
    c = classify
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d", "n")], [False, False, True], True, False),
         ("A", "f1r", [("y",), ("o", "x"), ("s", "r")], [False, False, True], False, False),
         ("A", "f1r", [("o",), ("s",), ("d",), ("q", "y")], [False, False, False, False], False, True),
         ("A", "f1r", [("q",), ("o",)], [False, False], False, False),
         ("A", "f2r", [("d",), ("y",), ("y",)], [False, False, True], True, False),
         ("A", "f2r", [("q",), ("d",), ("o",)], [False, True, False], False, True),
         ("A", "f3r", [("k",), ("t",)], [False, False], False, True),
         ("A", "f3r", [("q",), ("p", "m")], [False, False], False, False)]
    got = units(L)
    want = [dict(page="f1r", up=("d", "n"), lo=("s", "r"), nu=3, nl=3), dict(page="f1r", up=("s", "r"), lo=("q", "y"), nu=3, nl=4),
            dict(page="f2r", up=("y",), lo=("o",), nu=3, nl=3)]
    if got != want:
        raise ValueError(f"unit fixture differs: {got}")
    if rows(got) != [("f1r", c("d"), c("s")), ("f1r", c("s"), c("q")), ("f2r", c("y"), c("o"))]:
        raise ValueError("first-glyph rows differ")
    if rows(got, "last") != [("f1r", c("n"), c("r")), ("f1r", c("r"), c("y")), ("f2r", c("y"), c("o"))]:
        raise ValueError("last-glyph rows differ")
    if [near(u) for u in got] != [True, True, True] or near(dict(nu=2, nl=4)) or not near(dict(nu=5, nl=4)) or near(dict(nu=1, nl=3)):
        raise ValueError("length partition differs")
    cases = [((False, .001, 1.5, 1.6), "untestable"), ((True, .01, 1.3, 1.5), "pair"), ((True, .049, 1.1, 1.2), "pair"),
             ((True, .05, 1.0, 1.1), "do not pair"), ((True, .5, 1.1, 1.2), "mixed"), ((True, .5, 1.1, 1.19), "do not pair"),
             ((True, .06, 1.3, 1.5), "mixed"), ((True, .02, .9, 1.0), "mixed")]
    got = [verdict(*a) for a, _ in cases]
    if got != [w for _, w in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16) or enough(14):
        raise ValueError("gate threshold fixture differs")
    rng = Random(3)
    if abs(sum(H.binomial(200, .25, rng) for _ in range(2000)) / 2000 - 50) > .5:
        raise ValueError("binomial mean differs")


def load(dl, name):
    return units(lines(dl / "ivtff" / f"{name}-n.txt"))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        us = load(dl, name)
        by = B.strata(rows(us))
        rng = Random(SEED)
        null, e, mean, sd = T.null_check(by, rng)
        n = sum(len(a) for a, _ in by.values())
        pb = min(1.0, RATIO * e / n)
        cut = next((x for x in range(n + 1) if B.T.tail(null, x) < LEVEL), None)
        fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
        false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
        done = found = 0
        trials = []
        for f in fresh:
            goal = H.binomial(n, pb, rng)
            text, ok = G.plant(f, goal, rng)
            B.check_plant(f, text)
            hit = bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
            done += ok
            found += hit
            trials.append(dict(goal=goal, completed=bool(ok), planted=B.total(text), detected=hit))
        res = dict(reading=name, pairs=n, pages=len(by), expected=e, null_mean=mean, null_sd=sd, ratio=RATIO, p_plant=pb, cut=cut,
                   completed=done, detected=found, false=false, testable=enough(found), trials=trials)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


def stat(rs):
    by = B.strata(rs)
    null = B.null_of(by, Random(SEED))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = T.bootstrap(by, SEED)
    tab = T.pair_tab(by, B.SEVEN)
    same = T.pair_tab(by, [(c, c) for c in CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o), lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(CODES, same)])


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        us = load(dl, name)
        if len(us) != gate["pairs"]:
            raise ValueError("units differ from the gate's")
        res = dict(reading=name, gate_testable=gate["testable"], primary=stat(rows(us)), lastglyph=stat(rows(us, "last")),
                   near=stat(rows([u for u in us if near(u)])), far=stat(rows([u for u in us if not near(u)])))
        p = res["primary"]
        res["verdict"] = verdict(gate["testable"], p["p"], p["oe"], p["hi"])
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res["verdict"], p["total"], round(p["expected"], 1), p["p"], flush=True)


def table(head, rs):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rs]


LABELS = (("primary", "Last words, first glyphs (primary)"), ("lastglyph", "Last glyphs of the last words (beside)"),
          ("near", "Ends within one word in length (beside)"), ("far", "The rest (beside)"))


def run_report(out):
    md = ["# T759: do line-final words pair with the line-final word above?\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if "ZL3b" in sc:
        s = sc["ZL3b"]
        p = s["primary"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. {p['total']} of the seven pairs in {p['n']} line pairs against {p['expected']:.1f} expected "
                  f"(O/E {p['oe']:.2f}, interval {p['lo']:.2f} to {p['hi']:.2f}, p {p['p']:.4f}).\n")
    md.append("## Power gate (exchanged data only, binomial plant)\n")
    md += table(["Reading", "Line pairs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Plant probability", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, g["pairs"], g["pages"], f"{g['expected']:.2f}", f"{g['null_sd']:.2f}", g["cut"], f"{g['p_plant']:.4f}", g["completed"], g["detected"], g["false"],
                  "testable" if g["testable"] else "untestable") for n in names for g in [json.loads((out / f"gate_{n}.json").read_text())]])
    md.append("")
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    for n, s in sc.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        md += table(["Units", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                    [(lab, s[k]["n"], s[k]["pages"], s[k]["total"], f"{s[k]['expected']:.1f}", f"{s[k]['oe']:.2f}" if s[k]["oe"] is not None else "-",
                      f"{s[k]['lo']:.2f} to {s[k]['hi']:.2f}", f"{s[k]['p']:.4f}") for k, lab in LABELS]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Units", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["exp_by_pair"])))
                                          for k, lab in LABELS]) + [""]
        md.append(f"### {n}: same-class pairs (O / E)\n")
        md += table(["Class", *(lab for _, lab in LABELS)],
                    [(row[0][0], *(f"{r[1]} / {r[2]:.1f}" for r in row)) for row in zip(*(s[k]["same"] for k, _ in LABELS))]) + [""]
        tot = lambda v: (sum(x[1] for x in v["same"]), sum(x[2] for x in v["same"]))
        md += table(["Units", "Same-class O", "Same-class E", "O/E"], [(lab, tot(s[k])[0], f"{tot(s[k])[1]:.1f}", f"{tot(s[k])[0] / tot(s[k])[1]:.2f}")
                                                                      for k, lab in LABELS]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t759.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
