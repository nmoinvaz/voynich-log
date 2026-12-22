"""T752. Do the FSG and Currier readings show T658's ratio for the seven opening pairs? Plan: results/t752/plan.md.

Usage: t752_pairs.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING] [--mutate=NAME]
READING is ZL3b, IT2a, GC2a, FG2a or CD2a. Lines come from T742's loader, paragraphs are T343's runs of lines, the statistic is the seven-pair
count over adjacent lines, and the null and exact expectation are T658's: first, second and last line fixed, middle lines shuffled.
"""
import json
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t643_order as study  # noqa: E402
import t658_screen as S  # noqa: E402
import t705_break as B  # noqa: E402
import t721_post as T  # noqa: E402
import t742_pairs as X  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, BOOT, TRIALS, HITS, LEVEL, RATIO = 752, 10000, 2000, 20, 16, .05, 1.37
READINGS = ("ZL3b", "IT2a", "GC2a", "FG2a", "CD2a")
SEVEN_NAMES = B.SEVEN_NAMES[:-1] if MUTATE == "pair" else B.SEVEN_NAMES
SEVEN = [(S.CODE[a], S.CODE[b]) for a, b in SEVEN_NAMES]
SEVEN_STR = {a + b for a, b in SEVEN}
PUBLISHED_COUNTS = {"y>o": 94, "y>d": 114, "o>q": 130, "d>q": 119, "s>q": 75, "q>ch": 63, "q>sh": 52}
REPO = HERE.parent
OUT = Path(ARGS[5]).resolve() if len(ARGS) > 5 else None
DL = Path(ARGS[4]).resolve() if len(ARGS) > 4 else None


def paragraphs(L):
    """(page, class string) per paragraph. A line opens a new one on a page change, a start flag, or after an end flag."""
    out = []
    for i, line in enumerate(L):
        if not out or L[i - 1][1] != line[1] or line[4] or L[i - 1][5]:
            out.append((line[1], []))
        out[-1][1].append(S.classify(line[2][0][0]))
    return [(page, "".join(cls)) for page, cls in out]


def total_of(texts):
    return sum(p[i:i + 2] in SEVEN_STR for p in texts for i in range(len(p) - 1))


def pair_counts(texts):
    c = Counter(p[i:i + 2] for p in texts for i in range(len(p) - 1))
    return [c[a + b] for a, b in SEVEN]


def expected_of(texts):
    e = S.means(texts)
    return [float(e[k]) for k in SEVEN]


def draw(texts, rng):
    if MUTATE == "all":
        return ["".join(rng.sample(p, len(p))) for p in texts]
    if MUTATE == "first":
        return [p[:1] + "".join(rng.sample(p[1:-1], len(p) - 2)) + p[-1:] if len(p) > 2 else p for p in texts]
    return study.shuffled(texts, rng)


def tail(sorted_null, x):
    n = len(sorted_null)
    ge = n - bisect_left(sorted_null, x + (1 if MUTATE == "tail" else 0))
    return (1 + ge) / (1 + n)


def null_of(texts, rng, draws=DRAWS):
    return sorted(total_of(draw(texts, rng)) for _ in range(draws))


def null_check(null, e):
    mean = sum(null) / len(null)
    sd = (sum((x - mean) ** 2 for x in null) / len(null)) ** .5
    if abs(mean - e) > 4 * sd / len(null) ** .5 + 1e-9:
        raise ValueError(f"null mean {mean} differs from exact {e}")
    return mean, sd


def boot(pg, seed):
    """pg: page -> (observed, expected). Whole-page bootstrap of summed observed over summed expected (T721's)."""
    keys = sorted(pg)
    o = np.array([pg[k][0] for k in keys], float)
    e = np.array([pg[k][1] for k in keys], float)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(BOOT):
        i = rng.integers(0, len(keys), len(keys))
        if e[i].sum() > 0:
            draws.append(o[i].sum() / e[i].sum())
    lo, hi = (5, 95) if MUTATE == "boot" else (2.5, 97.5)
    return float(np.percentile(draws, lo)), float(np.percentile(draws, hi))


def page_totals(paras):
    pg = defaultdict(lambda: [0, 0.0])
    for page, p in paras:
        pg[page][0] += total_of([p])
        pg[page][1] += sum(expected_of([p]))
    return {k: tuple(v) for k, v in pg.items()}


def binomial(n, p, rng):
    return sum(rng.random() < p for _ in range(n))


def plant(base, goal, rng, limit=400000):
    """Swap two middle lines of a paragraph, keeping the swap when the total moves toward the goal without passing it."""
    text = [list(p) for p in base]
    free = [k for k, p in enumerate(text) if len(p) >= 5]
    first = 1 if MUTATE == "plant" else 2
    cur = total_of(base)

    def local(p, i, j):
        return sum("".join(p[e:e + 2]) in SEVEN_STR for e in {i - 1, i, j - 1, j})

    for _ in range(limit):
        if cur == goal:
            break
        k = rng.choice(free)
        p = text[k]
        i, j = rng.randrange(first, len(p) - 1), rng.randrange(first, len(p) - 1)
        if p[i] == p[j]:
            continue
        before = local(p, i, j)
        p[i], p[j] = p[j], p[i]
        d = local(p, i, j) - before
        need = goal - cur
        if need * d > 0 and abs(d) <= abs(need):
            cur += d
        else:
            p[i], p[j] = p[j], p[i]
    return ["".join(p) for p in text], cur == goal


def check_plant(base, text):
    for p, q in zip(base, text, strict=True):
        if p[:2] != q[:2] or p[-1:] != q[-1:] or sorted(p[2:-1]) != sorted(q[2:-1]):
            raise ValueError("plant moved a fixed line or changed an inventory")


def reading_paras(name):
    return paragraphs(X.load_lines(DL, name))


def table_values():
    """T658's ZL3b seven-pair rows: name -> (count, expected)."""
    sec = (REPO / "results/t658/tables.md").read_text().split("\n## ")
    zl = next(s for s in sec if s.startswith("ZL3b"))
    out = {}
    for m in re.finditer(r"^\| (\w+) \| (\w+) \| (\d+) \| ([\d.]+) \|", zl, re.M):
        out[f"{m[1]}>{m[2]}"] = (int(m[3]), float(m[4]))
    return {f"{a}>{b}": out[f"{a}>{b}"] for a, b in SEVEN_NAMES if f"{a}>{b}" in out}


def fixture_toy():
    S.fixture(False)
    T.fixture()
    if [(a, b) for a, b in B.SEVEN] != SEVEN and not MUTATE:
        raise ValueError("seven pairs differ from T705's")
    cl = lambda c: [c]
    L = [("A", "f1r", [cl("q")], [False], True, False), ("A", "f1r", [cl("o")], [False], False, False), ("A", "f1r", [cl("y")], [False], False, True),
         ("A", "f1r", [cl("d")], [False], False, False), ("A", "f1v", [cl("s")], [False], False, False), ("A", "f1v", [cl("q")], [False], True, False)]
    got = paragraphs(L)
    if got != [("f1r", "qoy"), ("f1r", "d"), ("f1v", "s"), ("f1v", "q")]:
        raise ValueError(f"paragraph fixture differs: {got}")
    if total_of(["yoqCd", "dqqq"]) != 4 or pair_counts(["yoqCd", "dqqq"]) != [1, 0, 1, 1, 0, 1, 0]:
        raise ValueError("count fixture differs")
    rb = Random(2)
    if abs(sum(binomial(100, .3, rb) for _ in range(2000)) / 2000 - 30) > .5:
        raise ValueError("binomial fixture differs")
    s = sorted([1, 3, 3, 5, 9])
    if tail(s, 3) != 5 / 6 or tail(s, 10) != 1 / 6:
        raise ValueError("tail fixture differs")
    rows = [(f"p{k}", c, d) for k in range(12) for c, d in zip("yoqdsyqdyoqs"[k % 5:], "qyqqoqCoqyoq"[:12 - k % 5])]
    by = B.strata(rows)
    if boot(T.page_totals(by), 752) != T.bootstrap(by, 752):
        raise ValueError("bootstrap differs from T721's")
    rng = Random(3)
    base = draw(["yoqdsyoqdsq", "ysoqdyoqCdq", "yoyoqdqdsq", "qoyoyqq"] * 5, rng)
    goal = total_of(base) + 25
    text, ok = plant(base, goal, rng)
    check_plant(base, text)
    if not ok or total_of(text) != goal:
        raise ValueError(f"plant fixture differs: {total_of(text)} vs {goal}")
    down, ok = plant(base, total_of(base) - 3, rng)
    check_plant(base, down)
    if not ok or total_of(down) != total_of(base) - 3:
        raise ValueError("downward plant fixture differs")
    ex = ["ysoqCdq", "yoooqq", "qdd"]
    e_exact = 0.0
    for p in ex:
        orders = [p[:2] + "".join(o) + p[-1] for o in permutations(p[2:-1])] if len(p) >= 5 else [p]
        e_exact += sum(total_of([q]) for q in orders) / len(orders)
    if abs(sum(expected_of(ex)) - e_exact) > 1e-9:
        raise ValueError(f"exact expectation differs from enumeration: {sum(expected_of(ex))} vs {e_exact}")


def reproduce():
    """ZL3b through this code against T658's own loader and published table."""
    paras = reading_paras("ZL3b")
    texts = [p for _, p in paras]
    ref = S.load(DL / "ivtff/ZL3b-n.txt", False)
    same = Counter(texts) == Counter(ref)
    counts = dict(zip((f"{a}>{b}" for a, b in SEVEN_NAMES), pair_counts(texts)))
    exp = dict(zip(counts, expected_of(texts)))
    pub = table_values()
    ok_counts = counts == {k: v for k, v in PUBLISHED_COUNTS.items() if k in counts} and all(counts[k] == pub[k][0] for k in counts)
    ok_exp = all(abs(exp[k] - pub[k][1]) < 5e-7 for k in counts)
    o, e = sum(counts.values()), sum(exp.values())
    rng = Random(1)
    null = null_of(texts, rng, 2000)
    mean, sd = null_check(null, e)
    res = dict(same_paragraphs=same, paragraphs=len(texts), counts=counts, expected=exp, published={k: list(v) for k, v in pub.items()}, total=o, exp_total=e,
               oe=o / e, null_mean_2000=mean, passed=same and ok_counts and ok_exp and o == 647 and round(o / e, 2) == 1.37)
    return res


def run_fixture():
    fixture_toy()
    res = reproduce()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fixture.json").write_text(json.dumps(res, indent=1))
    print("fixture", {k: v for k, v in res.items() if k not in ("expected", "published")}, flush=True)
    if not res["passed"]:
        raise SystemExit("ZL3b does not reproduce T658; stop")


def need_fixture():
    f = OUT / "fixture.json"
    if not f.exists() or not json.loads(f.read_text())["passed"]:
        raise SystemExit("fixture has not passed; nothing further is run")


def run_gate(name):
    need_fixture()
    paras = reading_paras(name)
    texts = [p for _, p in paras]
    e = sum(expected_of(texts))
    n = sum(len(p) - 1 for p in texts)
    rng = Random(SEED)
    null = null_of(texts, rng)
    mean, sd = null_check(null, e)
    cut = next((x for x in range(n + 2) if tail(null, x) < LEVEL), None)
    pb = min(1.0, RATIO * e / n)
    det = done = false = 0
    plants = []
    for _ in range(TRIALS):
        fresh = draw(texts, rng)
        false += cut is not None and total_of(fresh) >= cut
        goal = binomial(n, pb, rng)
        text, ok = plant(fresh, goal, rng)
        check_plant(fresh, text)
        done += ok
        hit = bool(ok and cut is not None and total_of(text) >= cut)
        det += hit
        plants.append(dict(goal=goal, planted=total_of(text), completed=bool(ok), detected=hit))
    res = dict(reading=name, pairs=n, paragraphs=len(texts), pages=len({pg for pg, _ in paras}), expected=e, null_sd=sd, cut=cut,
               mean_goal=sum(p["goal"] for p in plants) / TRIALS, completed=done, detected=det, false=false, testable=det >= HITS, trials=plants)
    (OUT / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
    print("gate", name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


def run_score(name):
    need_fixture()
    gate = OUT / f"gate_{name}.json"
    if not gate.exists():
        raise SystemExit(f"gate for {name} has not run; scoring refused")
    paras = reading_paras(name)
    texts = [p for _, p in paras]
    o, e = total_of(texts), sum(expected_of(texts))
    null = null_of(texts, Random(SEED))
    mean, sd = null_check(null, e)
    pg = page_totals(paras)
    if abs(sum(v[1] for v in pg.values()) - e) > 1e-6 or sum(v[0] for v in pg.values()) != o:
        raise ValueError("page totals differ from the whole")
    lo, hi = boot(pg, SEED)
    res = dict(reading=name, pairs=sum(len(p) - 1 for p in texts), paragraphs=len(texts), pages=len(pg), total=o, expected=e, oe=o / e, p=tail(null, o), lo=lo, hi=hi,
               null_mean=mean, null_sd=sd, counts=pair_counts(texts), exp_by_pair=expected_of(texts))
    (OUT / f"score_{name}.json").write_text(json.dumps(res, indent=1))
    print("score", name, o, round(e, 1), round(o / e, 3), res["p"], round(lo, 3), round(hi, 3), flush=True)


def judge(gates, scores):
    point = scores["ZL3b"]["oe"]
    rows, failing, untestable = {}, [], []
    for n in READINGS:
        s, g = scores[n], gates[n]
        contains, above = s["lo"] <= point <= s["hi"], s["lo"] > 1
        rows[n] = dict(testable=g["testable"], contains_zl=contains, above_one=above)
        if not g["testable"]:
            untestable.append(n)
        elif not (contains and above):
            failing.append((n, "interval misses ZL's point" if not contains else "lower bound at or below 1"))
    overall = "differs" if failing else "undecided" if untestable else "same habit"
    return overall, rows, failing, untestable, point


def md_table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report():
    fx = json.loads((OUT / "fixture.json").read_text())
    gates = {n: json.loads((OUT / f"gate_{n}.json").read_text()) for n in READINGS}
    scores = {n: json.loads((OUT / f"score_{n}.json").read_text()) for n in READINGS}
    t742 = json.loads((REPO / "results/t742/score.json").read_text())["readings"]
    overall, rows, failing, untestable, point = judge(gates, scores)
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    md = [f"# T752: FSG and Currier pair ratios on T658's footing\n",
          f"Overall: **{overall}**. ZL3b's point is {point:.3f}. " +
          ("Differing: " + "; ".join(f"{n} ({why})" for n, why in failing) + ". " if failing else "") +
          ("Untestable: " + ", ".join(untestable) + "." if untestable else "") + "\n",
          "Paragraph marks in FG2a and CD2a were added by the editor of the IVTFF files (F520), so the paragraph frame is the editor's.\n",
          "## Reproduction of T658's ZL3b value (run first)\n"]
    md += md_table(["Pair", "Count", "T658 count", "Expected", "T658 expected"],
                   [(k, fx["counts"][k], fx["published"][k][0], f"{fx['expected'][k]:.6f}", f"{fx['published'][k][1]:.6f}") for k in names7])
    md += ["", f"Paragraph strings equal T658's loader: {fx['same_paragraphs']} ({fx['paragraphs']} paragraphs). Total {fx['total']} against {fx['exp_total']:.3f} expected, "
           f"O/E {fx['oe']:.4f}. Passed: {fx['passed']}.\n", "## Gate (T739's binomial plant at 1.37, 20 trials; testable at 16 or more)\n"]
    md += md_table(["Reading", "Pairs", "Paragraphs", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Mean goal", "Completed", "Detected of 20", "False of 20", "Gate"],
                   [(n, g["pairs"], g["paragraphs"], g["pages"], f"{g['expected']:.1f}", f"{g['null_sd']:.2f}", g["cut"], f"{g['mean_goal']:.1f}", g["completed"],
                     g["detected"], g["false"], "testable" if g["testable"] else "untestable") for n, g in gates.items()])
    md += ["", "## Seven-pair total, within-paragraph exchange (10,000 draws, Random(752); 2,000 page bootstraps)\n"]
    md += md_table(["Reading", "Observed", "Expected", "O/E", "Interval", "p", "Contains ZL point", "Lower above 1", "Verdict"],
                   [(n, s["total"], f"{s['expected']:.1f}", f"{s['oe']:.3f}", f"{s['lo']:.3f} to {s['hi']:.3f}", f"{s['p']:.4f}", rows[n]["contains_zl"], rows[n]["above_one"],
                     "untestable" if not rows[n]["testable"] else "same" if rows[n]["contains_zl"] and rows[n]["above_one"] else "differs") for n, s in scores.items()])
    md += ["", "### O/E per pair (descriptive)\n"]
    md += md_table(["Reading", *names7], [(n, *[f"{o}/{e:.1f} = {o / e:.2f}" for o, e in zip(s["counts"], s["exp_by_pair"])]) for n, s in scores.items()])
    md += ["", "## Beside T742's page exchange (descriptive)\n"]
    md += md_table(["Reading", "Observed here", "Observed in T742", "O/E here (paragraph)", "O/E in T742 (page)"],
                   [(n, s["total"], t742[n]["total"], f"{s['oe']:.3f}", f"{t742[n]['oe']:.3f}") for n, s in scores.items()])
    md += ["", "T658 counted 629 for GC2a through its own render path; T742's native path gave 644.\n"]
    (OUT / "t752.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    phase = ARGS[6]
    reading = ARGS[7] if len(ARGS) > 7 and not ARGS[7].startswith("--") else None
    OUT.mkdir(parents=True, exist_ok=True)
    if phase == "fixture":
        run_fixture()
    elif phase == "gate":
        run_gate(reading)
    elif phase == "score":
        run_score(reading)
    else:
        run_report()
