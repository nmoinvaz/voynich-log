"""T721. Do restarts after a plant stem carry the opening pairs? Plan: results/t721/plan.md.

Usage: t721_post.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Post-stem pairs are T343's: the first word after a line's first ZL <-> split, under the same word of
the line above. Seven-pair total, exchange null and plant are T708's and T705's.
"""
import json
import sys
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t343_stem_columns as P3  # noqa: E402
import t705_break as B  # noqa: E402
import t708_glance as G  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, TRIALS, BOOT = 721, 10000, 20, 2000
HITS = 15 if MUTATE == "cut" else 16
LEVEL = .05
RATIO = 1.37
READINGS = ("ZL3b", "IT2a")
SEVEN, SEVEN_NAMES = B.SEVEN, B.SEVEN_NAMES
CODES = G.CODES


def rows_of(L):
    """Stratum is the page. post: first word after the first split, under the same word above. last: last word before the first
    split, under the first word after the split above. margin: line openers, T343's list."""
    post, margin, _ = P3.pairs(L)
    post_rows = [(p[0], classify(p[1]), classify(p[2])) for p in post]
    margin_rows = [(p[0], classify(p[1]), classify(p[2])) for p in margin]
    last_rows = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]:
            continue
        ga = next((k for k, g in enumerate(a[3]) if g), None)
        gb = next((k for k, g in (reversed(list(enumerate(b[3]))) if MUTATE == "lastgap" else enumerate(b[3])) if g), None)
        if ga is not None and gb is not None:
            last_rows.append((b[1], classify(a[2][ga][0]), classify(b[2][gb - 1][0])))
    return post_rows, last_rows, margin_rows


def page_totals(by):
    out = {}
    for k, v in by.items():
        out[k] = (B.total({k: v}), sum(B.expected({k: v})))
    return out


def bootstrap(by, seed=SEED):
    pg = page_totals(by)
    keys = sorted(pg)
    o = np.array([pg[k][0] for k in keys], float)
    e = np.array([pg[k][1] for k in keys], float)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(BOOT):
        i = rng.integers(0, len(keys), len(keys))
        if e[i].sum() > 0:
            draws.append(o[i].sum() / e[i].sum())
    return float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))


def pair_tab(by, pairs):
    from collections import Counter
    o, e = Counter(), Counter()
    for a, b in by.values():
        n, ca, cb = len(a), Counter(a), Counter(b)
        for x, y in pairs:
            e[x, y] += ca[x] * cb[y] / n
        for t, c in Counter(zip(a, b)).items():
            o[t] += c
    return [(o[k], e[k]) for k in pairs]


def enough(hits):
    return hits >= HITS


def verdict(testable, p, hi, ref_oe):
    if not testable:
        return "untestable"
    if p < LEVEL:
        return "run-start habit"
    if p >= LEVEL and (hi <= ref_oe if MUTATE == "strict" else hi < ref_oe):
        return "margin habit"
    return "mixed"


def fixture():
    G.fixture()
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d",), ("y",)], [False, False, True, False], True, False),
         ("A", "f1r", [("y",), ("o", "x"), ("ch",), ("q",)], [False, False, True, False], False, False),
         ("A", "f1r", [("o",), ("s",), ("d",), ("q",), ("y",)], [False, True, False, False, True], False, False),
         ("A", "f1r", [("q",), ("o",)], [False, False], False, True),
         ("A", "f2r", [("d",), ("y",), ("y",)], [False, False, True], True, False),
         ("A", "f2r", [("q",), ("d",), ("o",)], [False, True, False], False, True)]
    post, last, margin = rows_of(L)
    got_post = [(p[0], p[1], p[2]) for p in post]
    c = classify
    exp_post = [("f1r", c("d"), c("ch")), ("f1r", c("ch"), c("s")), ("f2r", c("y"), c("d"))]
    if got_post != exp_post:
        raise ValueError(f"post fixture differs: {got_post}")
    exp_last = [("f1r", c("d"), c("o")), ("f1r", c("ch"), c("o")), ("f2r", c("y"), c("q"))]
    if last != exp_last:
        raise ValueError(f"last-before fixture differs: {last}")
    if margin != [("f1r", c("q"), c("y")), ("f1r", c("y"), c("o")), ("f1r", c("o"), c("q")), ("f2r", c("d"), c("q"))]:
        raise ValueError(f"margin fixture differs: {margin}")
    lo, hi = bootstrap(B.strata([(f"p{i}", "y", "o") for i in range(4)]))
    if abs(lo - 1) > 1e-9 or abs(hi - 1) > 1e-9:
        raise ValueError("bootstrap fixture differs")
    base = B.strata([("p1", x, y) for x, y in zip("yoqdsyqdyo", "qyqqoqCoqy")] + [("p2", x, y) for x, y in zip("ydoqsq", "doyqqy")])
    pt = page_totals(base)
    if abs(sum(v[1] for v in pt.values()) - sum(B.expected(base))) > 1e-9 or sum(v[0] for v in pt.values()) != B.total(base):
        raise ValueError("page totals differ from the stratum totals")
    cases = [(False, .001, 1, 1), (True, .01, 3, 1), (True, .5, .9, 1), (True, .5, 1, 1), (True, .5, 1.2, 1), (True, .05, .9, 1), (True, .049, .9, 1)]
    got = [verdict(*c) for c in cases]
    if got != ["untestable", "run-start habit", "margin habit", "mixed", "mixed", "margin habit", "run-start habit"]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16) or enough(14):
        raise ValueError("gate threshold fixture differs")
    rng = Random(2)
    t0 = B.total(base)
    text, ok = G.plant(base, t0 + 2, rng)
    B.check_plant(base, text)
    if not ok or B.total(text) != t0 + 2:
        raise ValueError("plant fixture differs")


def reading_rows(dl, name):
    L = lines(dl / "ivtff" / f"{name}-n.txt")
    post, last, margin = rows_of(L)
    pages = {r[0] for r in post}
    ref = [r for r in margin if r[0] in pages]
    return post, last, ref, margin


def null_check(by, rng):
    null = B.null_of(by, rng)
    e = sum(B.expected(by))
    mean = sum(null) / DRAWS
    sd = (sum((x - mean) ** 2 for x in null) / DRAWS) ** .5
    if abs(mean - e) > 4 * sd / DRAWS ** .5 + 1e-9:
        raise ValueError(f"null mean {mean} differs from exact {e}")
    return null, e, mean, sd


def run_gate(dl, out, names):
    fixture()
    for name in names:
        post, _, ref, _ = reading_rows(dl, name)
        by = B.strata(post)
        rng = Random(SEED)
        null, e, mean, sd = null_check(by, rng)
        target = int(e * RATIO + .5)
        n = sum(len(a) for a, _ in by.values())
        cut = next((x for x in range(n + 1) if B.T.tail(null, x) < LEVEL), None)
        fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
        false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
        done = found = 0
        trials = []
        for f in fresh:
            text, ok = G.plant(f, target, rng)
            B.check_plant(f, text)
            hit = bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
            done += ok
            found += hit
            trials.append(dict(completed=bool(ok), planted=B.total(text), detected=hit))
        res = dict(reading=name, pairs=n, pages=len(by), ref_pairs=len(ref), expected=e, null_mean=mean, null_sd=sd, ratio=RATIO, target=target,
                   cut=cut, completed=done, detected=found, false=false, testable=enough(found), trials=trials)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


def stat(rows, seed=SEED):
    by = B.strata(rows)
    null = B.null_of(by, Random(seed))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = bootstrap(by)
    tab = pair_tab(by, SEVEN)
    same = pair_tab(by, [(c, c) for c in CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o), lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(CODES, same)])


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        post, last, ref, _ = reading_rows(dl, name)
        if len(post) != gate["pairs"]:
            raise ValueError("post-stem pairs differ from the gate's")
        res = dict(reading=name, gate_testable=gate["testable"], post=stat(post), last=stat(last), ref=stat(ref))
        res["t343_pairs"] = len(post)
        res["verdict"] = verdict(gate["testable"], res["post"]["p"], res["post"]["hi"], res["ref"]["oe"])
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        p = res["post"]
        print(name, res["verdict"], p["total"], round(p["expected"], 1), p["p"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    md = ["# T721: do restarts after a plant stem carry the opening pairs?\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if "ZL3b" in sc:
        s = sc["ZL3b"]
        p, r = s["post"], s["ref"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. Post-stem pairs: {p['total']} of the seven pairs in {p['n']} pairs against {p['expected']:.1f} expected "
                  f"(O/E {p['oe']:.2f}, interval {p['lo']:.2f} to {p['hi']:.2f}, p {p['p']:.4f}). Same-page openers: {r['total']} against {r['expected']:.1f} "
                  f"(O/E {r['oe']:.2f}, interval {r['lo']:.2f} to {r['hi']:.2f}).\n")
    md.append("## Power gate (exchanged data only)\n")
    md += table(["Reading", "Pairs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, g["pairs"], g["pages"], f"{g['expected']:.2f}", f"{g['null_sd']:.2f}", g["cut"], g["target"], g["completed"], g["detected"], g["false"],
                  "testable" if g["testable"] else "untestable") for n in names for g in [json.loads((out / f"gate_{n}.json").read_text())]])
    md.append("")
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    for n, s in sc.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        md += table(["Units", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p"],
                    [(lab, s[k]["n"], s[k]["pages"], s[k]["total"], f"{s[k]['expected']:.1f}", f"{s[k]['oe']:.2f}" if s[k]["oe"] is not None else "-",
                      f"{s[k]['lo']:.2f} to {s[k]['hi']:.2f}", f"{s[k]['p']:.4f}")
                     for lab, k in (("Post-stem words (primary)", "post"), ("Same-page line openers (reference)", "ref"),
                                    ("Last word before split under first word after split (beside)", "last"))]) + [""]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Units", *names7], [(lab, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["exp_by_pair"])))
                                          for lab, k in (("Post-stem", "post"), ("Openers", "ref"), ("Last before split", "last"))]) + [""]
        md.append(f"### {n}: same-glyph pairs\n")
        md += table(["Class", "Post O", "Post E", "Post O/E", "Opener O", "Opener E", "Opener O/E"],
                    [(c, o, f"{e:.1f}", f"{o / e:.2f}" if e >= 1 else "-", o2, f"{e2:.1f}", f"{o2 / e2:.2f}" if e2 >= 1 else "-")
                     for (c, o, e), (_, o2, e2) in zip(s["post"]["same"], s["ref"]["same"])]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t721.md").write_text("\n".join(md) + "\n")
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
