"""T730. When the line above has no stem split, what does a restart pair with? Plan: results/t730/plan.md.

Usage: t730_nosplit.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. T730_IVTFF names the directory of the -n.txt files when DL has no ivtff. Units: the first word after the first split of line n+1, where line n of the same paragraph has no split.
"""
import json
import os
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t357_null_audit import ok, word_pairs  # noqa: E402
sys.argv = ARGS

B, G, classify = T.B, T.G, T.classify
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, LEVEL, RATIO = 730, 20, .05, 1.37
HITS = 15 if MUTATE == "cut" else 16
READINGS = ("ZL3b", "IT2a")
PARTNERS = (("above", "(i) word straight above (T358, d = 0)"), ("open", "(ii) first word of line n"))
SEVEN_NAMES = B.SEVEN_NAMES
CODES = T.CODES


def units(L):
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5] or any(a[3]):
            continue
        gb = next((k for k, g in enumerate(b[3]) if g), None)
        if gb is None:
            continue
        oa, _ = offsets(a[2])
        ob, _ = offsets(b[2])
        c = cover(a[2], oa, ob[gb]) + (1 if MUTATE == "d1" else 0)
        c = min(c, len(a[2]) - 1)
        if MUTATE != "d1" and word_pairs(a, b, 0, 0)[gb - 1][1] != a[2][c]:
            raise ValueError("above word differs from T358's d = 0 pair")
        out.append(dict(page=b[1], above=classify(a[2][c][0]), open=classify(a[2][0][0]), low=classify(b[2][gb][0]), at=c, split=gb))
    return out


def rows(us, partner):
    return [(u["page"], u[partner], u["low"]) for u in us]


def verdict(testable_above, s):
    """s maps partner to (p, O/E). Rule order is the issue's; its 'else mixed' is only the case where (i) is untestable and neither partner is above expectation."""
    if s["above"][0] < LEVEL:
        return "word-above glance"
    if s["open"][0] < LEVEL:
        return "opener recall"
    return "run-start glance" if testable_above else "untestable"


def enough(h):
    return h >= HITS


def fixture():
    T.fixture()
    F, Tr = False, True
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d",), ("y",)], [F, F, F, F], True, False),
         ("A", "f1r", [("y",), ("o", "x"), ("ch",), ("q",)], [F, F, Tr, F], False, False),
         ("A", "f1r", [("o",), ("s",), ("d",), ("q",), ("y",)], [F, Tr, F, F, Tr], False, False),
         ("A", "f1r", [("q",), ("o",)], [F, F], False, True),
         ("A", "f2r", [("d",), ("y",), ("y",)], [F, F, F], True, False),
         ("A", "f2r", [("q",), ("d",), ("o",)], [F, Tr, F], False, False),
         ("A", "f2r", [("s",), ("q",)], [F, F], False, False),
         ("A", "f3r", [("o",), ("d",)], [F, Tr], False, False),
         ("A", "f3r", [("y",), ("q",)], [F, F], True, False),
         ("A", "f3r", [("o",), ("d",), ("q",)], [F, Tr, F], True, False)]
    c = classify
    want = [dict(page="f1r", above=c("ch"), open=c("q"), low=c("ch"), at=1, split=2),
            dict(page="f2r", above=c("y"), open=c("d"), low=c("d"), at=1, split=1)]
    got = units(L)
    if got != want:
        raise ValueError(f"unit fixture differs: {got}")
    if [r[0] for r in rows(got, "above")] != ["f1r", "f2r"]:
        raise ValueError("row fixture differs")
    cases = [((True,), dict(above=(.001, 1.5), open=(.5, 1))), ((True,), dict(above=(.001, 1.5), open=(.001, 2))),
             ((True,), dict(above=(.5, 1), open=(.01, 1.3))), ((True,), dict(above=(.5, 1), open=(.5, 1))),
             ((False,), dict(above=(.5, 1), open=(.5, 1))), ((False,), dict(above=(.01, 1.3), open=(.5, 1))),
             ((False,), dict(above=(.5, 1), open=(.01, 1.3))), ((True,), dict(above=(.05, 1.3), open=(.049, 1.3)))]
    got = [verdict(t[0], s) for t, s in cases]
    if got != ["word-above glance", "word-above glance", "opener recall", "run-start glance", "untestable", "word-above glance", "opener recall", "opener recall"]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16) or enough(14):
        raise ValueError("gate threshold fixture differs")


def load(dl, name):
    L = lines(Path(os.environ.get("T730_IVTFF") or dl / "ivtff") / f"{name}-n.txt")
    return L, units(L)


def run_gate(dl, out, names):
    fixture()
    for name in names:
        _, us = load(dl, name)
        res = dict(reading=name, pairs=len(us), pages=len({u["page"] for u in us}), same_word=sum(u["at"] == 0 for u in us), partners={})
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
                text, ok_ = G.plant(f, target, rng)
                B.check_plant(f, text)
                done += ok_
                found += bool(ok_ and B.T.tail(null, B.total(text)) < LEVEL)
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
        L, us = load(dl, name)
        if len(us) != gate["pairs"]:
            raise ValueError("units differ from the gate's")
        pages = {u["page"] for u in us}
        mid = [r for r in G.midline_rows(L) if r[0][0] in pages]
        res = dict(reading=name, gate={k: v["testable"] for k, v in gate["partners"].items()}, partners={k: stat(rows(us, k)) for k, _ in PARTNERS},
                   midline=stat(mid), units=dict(n=len(us), pages=len(pages), same_word=sum(u["at"] == 0 for u in us), first_split=sum(u["split"] == 1 for u in us)))
        res["verdict"] = verdict(res["gate"]["above"], {k: (v["p"], v["oe"]) for k, v in res["partners"].items()})
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res["verdict"], {k: (v["total"], round(v["expected"], 1), v["p"]) for k, v in res["partners"].items()}, flush=True)


def table(head, rs):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rs]


def run_report(out):
    md = ["# T730: when the line above has no stem split, what does a restart pair with?\n"]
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
        u = s["units"]
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        md.append(f"{u['n']} units on {u['pages']} pages. The word straight above is line n's first word in {u['same_word']} of them; the restart is the second word of line n+1 in {u['first_split']}.\n")
        allrows = [(lab, s["partners"][k]) for k, lab in PARTNERS] + [("Beside: T708's mid-line d = 0 pairs on the same pages", s["midline"])]
        md += table(["Partner", "Units", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                    [(lab, v["n"], v["pages"], v["total"], f"{v['expected']:.1f}", f"{v['oe']:.2f}", f"{v['lo']:.2f} to {v['hi']:.2f}", f"{v['p']:.4f}") for lab, v in allrows]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Partner", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["exp_by_pair"]))) for lab, v in allrows]) + [""]
        md.append(f"### {n}: same-glyph pairs (O / E)\n")
        md += table(["Class", *(lab for lab, _ in allrows)], [(row[0][0], *(f"{r[1]} / {r[2]:.1f}" for r in row)) for row in zip(*(v["same"] for _, v in allrows))]) + [""]
        tot = lambda v: (sum(x[1] for x in v["same"]), sum(x[2] for x in v["same"]))
        md += table(["Partner", "Same-glyph O", "Same-glyph E", "O/E"], [(lab, tot(v)[0], f"{tot(v)[1]:.1f}", f"{tot(v)[0] / tot(v)[1]:.2f}") for lab, v in allrows]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t730.md").write_text("\n".join(md) + "\n")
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
