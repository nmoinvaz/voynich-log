"""T724. After a plant stem, does the restart pair with the restart above, line n's opener, or its own line's opener?
Plan: results/t724/plan.md.

Usage: t724_partners.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Units are T721's post-stem pairs; the lower word is the first word after the first split of line n+1.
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
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

B, G, classify = T.B, T.G, T.classify
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, LEVEL, RATIO = 724, 20, .05, 1.37
HITS = 15 if MUTATE == "cut" else 16
READINGS = ("ZL3b", "IT2a")
PARTNERS = (("post", "(i) post-stem word above"), ("open", "(ii) first word of line n"), ("own", "(iii) own line's first word"))
SEVEN_NAMES = B.SEVEN_NAMES
CODES = T.CODES


def units(L):
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]:
            continue
        ga = next((k for k, g in enumerate(a[3]) if g), None)
        gb = next((k for k, g in enumerate(b[3]) if g), None)
        if ga is None or gb is None:
            continue
        out.append(dict(page=b[1], post=classify(a[2][ga][0]), open=classify(a[2][0][0]), own=classify(b[2][0][0]), low=classify(b[2][gb][0])))
    if MUTATE == "own":
        for u in out:
            u["own"] = u["open"]
    return out


def rows(us, partner):
    return [(u["page"], u[partner], u["low"]) for u in us]


def verdict(testable, s):
    """s maps partner to (p, O/E)."""
    if not all(testable):
        return "untestable"
    yes = {k: v[0] < LEVEL for k, v in s.items()}
    if yes["post"] and not yes["open"] and not yes["own"]:
        return "glance"
    if yes["open"] and (s["open"][1] > s["post"][1] if MUTATE == "strict" else s["open"][1] >= s["post"][1]):
        return "recall"
    if yes["own"]:
        return "own-line"
    return "mixed"


def enough(h):
    return h >= HITS


def fixture():
    T.fixture()
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d",), ("y",)], [False, False, True, False], True, False),
         ("A", "f1r", [("y",), ("o", "x"), ("ch",), ("q",)], [False, False, True, False], False, False),
         ("A", "f1r", [("o",), ("s",), ("d",), ("q",), ("y",)], [False, True, False, False, True], False, False),
         ("A", "f1r", [("q",), ("o",)], [False, False], False, True),
         ("A", "f2r", [("d",), ("y",), ("y",)], [False, False, True], True, False),
         ("A", "f2r", [("q",), ("d",), ("o",)], [False, True, False], False, True)]
    c = classify
    want = [dict(page="f1r", post=c("d"), open=c("q"), own=c("y"), low=c("ch")),
            dict(page="f1r", post=c("ch"), open=c("y"), own=c("o"), low=c("s")),
            dict(page="f2r", post=c("y"), open=c("d"), own=c("q"), low=c("d"))]
    got = units(L)
    if got != want:
        raise ValueError(f"unit fixture differs: {got}")
    old = T.rows_of(L)[0]
    if rows(got, "post") != old:
        raise ValueError("units differ from T721's post-stem rows")
    cases = [((True, True, False), {}), ((True, True, True), dict(post=(.001, 1.5), open=(.5, 1), own=(.5, 1))),
             ((True, True, True), dict(post=(.001, 1.5), open=(.01, 1.5), own=(.5, 1))),
             ((True, True, True), dict(post=(.001, 1.5), open=(.01, 1.2), own=(.5, 1))),
             ((True, True, True), dict(post=(.5, 1), open=(.5, 1), own=(.01, 1.3))),
             ((True, True, True), dict(post=(.5, 1), open=(.5, 1), own=(.5, 1))),
             ((True, True, True), dict(post=(.01, 1.2), open=(.01, 2), own=(.5, 1))),
             ((True, True, True), dict(post=(.01, 1.2), open=(.5, 1), own=(.01, 1.4))),
             ((True, True, True), dict(post=(.05, 1.2), open=(.049, 1.4), own=(.5, 1)))]
    got = [verdict(t, s) for t, s in cases]
    if got != ["untestable", "glance", "recall", "mixed", "own-line", "mixed", "recall", "own-line", "recall"]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16) or enough(14):
        raise ValueError("gate threshold fixture differs")


def load(dl, name):
    return units(lines(dl / "ivtff" / f"{name}-n.txt"))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        us = load(dl, name)
        if rows(us, "post") != T.reading_rows(dl, name)[0] and MUTATE != "own":
            raise ValueError("units differ from T721's post-stem rows")
        res = dict(reading=name, pairs=len(us), pages=len({u["page"] for u in us}), partners={})
        for k, _ in PARTNERS:
            by = B.strata(rows(us, k))
            rng = Random(SEED)
            null, e, mean, sd = T.null_check(by, rng)
            target = int(e * RATIO + .5)
            cut = next((x for x in range(len(us) + 1) if B.T.tail(null, x) < LEVEL), None)
            fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
            false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
            done = found = 0
            for f in fresh:
                text, ok = G.plant(f, target, rng)
                B.check_plant(f, text)
                done += ok
                found += bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
            res["partners"][k] = dict(expected=e, null_mean=mean, null_sd=sd, target=target, cut=cut, completed=done, detected=found, false=false, testable=enough(found))
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res, flush=True)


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
        res = dict(reading=name, gate={k: v["testable"] for k, v in gate["partners"].items()}, partners={k: stat(rows(us, k)) for k, _ in PARTNERS})
        res["openers"] = stat([(u["page"], u["open"], u["own"]) for u in us])
        res["verdict"] = verdict(list(res["gate"].values()), {k: (v["p"], v["oe"]) for k, v in res["partners"].items()})
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res["verdict"], {k: (v["total"], round(v["expected"], 1), v["p"]) for k, v in res["partners"].items()}, flush=True)


def table(head, rs):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rs]


def run_report(out):
    md = ["# T724: after a plant stem, which word does the restart pair with?\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if "ZL3b" in sc:
        s = sc["ZL3b"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. " + "; ".join(
            f"{lab} {s['partners'][k]['total']} against {s['partners'][k]['expected']:.1f} (O/E {s['partners'][k]['oe']:.2f}, interval {s['partners'][k]['lo']:.2f} to "
            f"{s['partners'][k]['hi']:.2f}, p {s['partners'][k]['p']:.4f})" for k, lab in PARTNERS) + ".\n")
    md.append("## Power gate (exchanged data only)\n")
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
    md += table(["Reading", "Partner", "Units", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, lab, g["pairs"], g["pages"], f"{p['expected']:.2f}", f"{p['null_sd']:.2f}", p["cut"], p["target"], p["completed"], p["detected"], p["false"],
                  "testable" if p["testable"] else "untestable") for n, g in gates.items() for k, lab in PARTNERS for p in [g["partners"][k]]])
    md.append("")
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    for n, s in sc.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        allrows = [(lab, k) for k, lab in PARTNERS]
        md += table(["Partner", "Units", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                    [(lab, s["partners"][k]["n"], s["partners"][k]["pages"], s["partners"][k]["total"], f"{s['partners'][k]['expected']:.1f}", f"{s['partners'][k]['oe']:.2f}",
                      f"{s['partners'][k]['lo']:.2f} to {s['partners'][k]['hi']:.2f}", f"{s['partners'][k]['p']:.4f}") for lab, k in allrows]
                    + [("Beside: line n's opener under... line n+1's opener, same lines", s["openers"]["n"], s["openers"]["pages"], s["openers"]["total"], f"{s['openers']['expected']:.1f}",
                        f"{s['openers']['oe']:.2f}", f"{s['openers']['lo']:.2f} to {s['openers']['hi']:.2f}", f"{s['openers']['p']:.4f}")]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Partner", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["exp_by_pair"])))
                                          for lab, v in [*((lab, s["partners"][k]) for k, lab in PARTNERS), ("Openers, same lines", s["openers"])]]) + [""]
        md.append(f"### {n}: same-glyph pairs (O / E)\n")
        md += table(["Class", *(lab for _, lab in PARTNERS), "Openers, same lines"],
                    [(row[0][0], *(f"{r[1]} / {r[2]:.1f}" for r in row)) for row in zip(*(s["partners"][k]["same"] for k, _ in PARTNERS), s["openers"]["same"])]) + [""]
        tot = lambda v: (sum(x[1] for x in v["same"]), sum(x[2] for x in v["same"]))
        md += table(["Partner", "Same-glyph O", "Same-glyph E", "O/E"], [(lab, tot(v)[0], f"{tot(v)[1]:.1f}", f"{tot(v)[0] / tot(v)[1]:.2f}")
                                                                      for lab, v in [*((lab, s["partners"][k]) for k, lab in PARTNERS), ("Openers, same lines", s["openers"])]]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t724.md").write_text("\n".join(md) + "\n")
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
