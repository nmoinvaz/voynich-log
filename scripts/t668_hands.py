"""T668. Are T658's seven opening pairs shared by every hand? Plan: results/t668/plan.md.

Usage: t668_hands.py REPO BIBLES SCRIPTS DL OUTDIR gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Hand is the page's $H header.
"""
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t644_position as pos  # noqa: E402
from t658_screen import CODE, classify, means  # noqa: E402
from t658_screen import fixture as screen_fixture  # noqa: E402
from t643_order import shuffled  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
DRAWS, FRESH, GATE_HITS, GATE_P, SEED = 10000, 20, 16, .01, 668
SEVEN_NAMES = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
SEVEN = [(CODE[a], CODE[b]) for a, b in SEVEN_NAMES]
SEVEN_SET = set(SEVEN)
# T658 tables.md, ZL3b within paragraphs, same order as SEVEN_NAMES
T658_ZL_O = [94, 114, 130, 119, 75, 63, 52]
READINGS = ("ZL3b", "IT2a")
GROUPS = ("1", "2", "3", "5", "A-1")


def davis(page, hand):
    return "4" if page == "f85r2" and hand == "2" else hand


def paragraphs(path, variant=""):
    """(class string, page, hand, language) per paragraph, T658's reading of the file."""
    hdr = pos.study.roles.headers(path)
    out = []
    for initials, page, _ in pos.load(path):
        hand = hdr[page].get("H")
        if variant == "davis":
            hand = davis(page, hand)
        out.append(("".join(map(classify, initials)), page, hand, hdr[page].get("L")))
    return out


def groups(paras):
    by = defaultdict(list)
    for s, _, hand, lang in paras:
        if MUTATE == "hands":
            hand = "1"
        if hand is not None:
            by[hand].append(s)
        if lang == "A" and hand != "1" and hand is not None:
            by["A-1"].append(s)
    return by


def total(paras):
    return sum(1 for p in paras for e in zip(p, p[1:]) if e in SEVEN_SET)


def pair_counts(paras):
    c = Counter(e for p in paras for e in zip(p, p[1:]))
    return [c[k] for k in SEVEN]


def expected(paras):
    m = means(paras)
    return [m[k] for k in SEVEN]


def tail(null, x):
    return (1 + sum(1 for v in null if v >= x)) / (1 + len(null))


def null_of(paras, rng):
    return [total(shuffled(paras, rng)) for _ in range(DRAWS)]


def gains(p):
    base = sum(1 for e in zip(p, p[1:]) if e in SEVEN_SET)
    out = []
    for i in range(2, len(p) - 2):
        for j in range(i + 1, len(p) - 1):
            if p[i] == p[j]:
                continue
            q = p[:i] + p[j] + p[i + 1:j] + p[i] + p[j + 1:]
            g = sum(1 for e in zip(q, q[1:]) if e in SEVEN_SET) - base
            if g > 0:
                out.append((q, g))
    return out


def plant(paras, goal, rng):
    text = list(paras)
    cache = {}
    have = total(text)
    while have < goal:
        cand = []
        for i, p in enumerate(text):
            if i not in cache:
                cache[i] = gains(p)
            cand += [(i, q, g) for q, g in cache[i] if g <= goal - have]
        if not cand:
            return text, False
        i, q, g = cand[rng.randrange(len(cand))]
        text[i] = q
        cache.pop(i)
        have += g
    return text, True


def check_plant(base, text):
    for p, q in zip(base, text, strict=True):
        if p[:2] != q[:2] or p[-1] != q[-1] or sorted(p[2:-1]) != sorted(q[2:-1]):
            raise ValueError("plant moved a fixed line or changed an inventory")


def fixture():
    screen_fixture(False)
    paras = [("qoyqo", "f1r", "1", "A"), ("yoqdq", "f2r", "2", "B"), ("yoqdq", "f85r2", "2", "B"),
             ("qqqqq", "f3r", None, "A"), ("sqqqq", "f4r", "3", "A")]
    g = groups(paras)
    if (sorted(g) != ["1", "2", "3", "A-1"] or len(g["2"]) != 2 or g["A-1"] != ["sqqqq"]):
        raise ValueError(f"hand grouping fixture differs: {dict(g)}")
    moved = groups([(s, pg, davis(pg, h), lg) for s, pg, h, lg in paras])
    if sorted(moved) != ["1", "2", "3", "4", "A-1"] or len(moved["4"]) != 1 or len(moved["2"]) != 1:
        raise ValueError("Davis variant fixture differs")
    if total(["yoqdq", "sqqCH"]) != 5:
        raise ValueError("total fixture differs")
    rng = Random(1)
    base = ["CqCoqdyHk", "qoyqdqdsk", "yoqqk"]
    text, ok = plant(base, total(base) + 3, rng)
    check_plant(base, text)
    goal = total(base) + 3 + (1 if MUTATE == "plant" else 0)
    if not ok or total(text) != goal:
        raise ValueError("plant fixture differs")
    toy_p = ["Cyoqdsq"]
    orders = [p[:2] + "".join(m) + p[-1] for p in toy_p for m in permutations(p[2:-1])]
    exact = Fraction(sum(total([o]) for o in orders), len(orders))
    if sum(means(toy_p)[k] for k in SEVEN) != exact:
        raise ValueError("expected total differs from enumeration")


def gate_group(name, paras, pooled_e):
    rng = Random(SEED)
    e_h = sum(expected(paras))
    null = null_of(paras, rng)
    mean = sum(null) / DRAWS
    sd = (sum((x - mean) ** 2 for x in null) / DRAWS) ** .5
    if abs(mean - float(e_h)) > 4 * sd / DRAWS ** .5 + 1e-9:
        raise ValueError(f"{name}: null mean {mean} differs from exact {float(e_h)}")
    target = int(float(e_h) * pooled_e + .5)
    cut = next((x for x in range(len(paras) * 10) if tail(null, x) < GATE_P), None)
    fresh = [shuffled(paras, rng) for _ in range(FRESH)]
    false = sum(tail(null, total(f)) < GATE_P for f in fresh)
    done = found = 0
    for f in fresh:
        text, ok = plant(f, target, rng)
        check_plant(f, text)
        done += ok
        found += ok and tail(null, total(text)) < GATE_P
    return dict(paragraphs=len(paras), lines=sum(map(len, paras)), adjacent=sum(len(p) - 1 for p in paras),
                expected=float(e_h), null_mean=mean, null_sd=sd, cut=cut, target=target,
                completed=done, detected=found, false=false, testable=found >= GATE_HITS)


def pooled_ratio(path):
    paras = [s for s, *_ in paragraphs(path)]
    return sum(T658_ZL_O) / float(sum(expected(paras)))


def run_gate(repo, dl, out, names, variant):
    fixture()
    for name in names:
        path = dl / "ivtff" / f"{name}-n.txt"
        zl = dl / "ivtff" / "ZL3b-n.txt"
        r = pooled_ratio(zl)
        by = groups(paragraphs(path, variant))
        res = dict(reading=name, variant=variant, ratio=r, groups={})
        for g in sorted(by):
            if sum(map(len, by[g])) < 50:
                res["groups"][g] = dict(paragraphs=len(by[g]), lines=sum(map(len, by[g])), testable=False, skipped=True)
                continue
            res["groups"][g] = gate_group(g, by[g], r)
        tag = f"{name}{'_' + variant if variant else ''}"
        (out / f"gate_{tag}.json").write_text(json.dumps(res, indent=1))
        print(tag, {g: (v.get("detected"), v["testable"]) for g, v in res["groups"].items()}, flush=True)


def call(rows):
    ok = {g: r for g, r in rows.items() if r["testable"]}
    if len(ok) < 2:
        return "untestable"
    low = [g for g, r in ok.items() if r["p"] < .01]
    if len(low) == len(ok):
        return "shared"
    if len(low) == 1 and all(r["p"] > .05 for g, r in ok.items() if g != low[0]):
        return "one hand's"
    return "mixed"


def run_score(repo, dl, out, names, variant):
    for name in names:
        tag = f"{name}{'_' + variant if variant else ''}"
        gate = json.loads((out / f"gate_{tag}.json").read_text())
        path = dl / "ivtff" / f"{name}-n.txt"
        paras = paragraphs(path, variant)
        if name == "ZL3b" and not variant:
            counts = pair_counts([s for s, *_ in paras])
            if counts != T658_ZL_O:
                raise ValueError(f"pooled ZL pair counts differ from T658: {counts}")
        by = groups(paras)
        rows = {}
        for g, gg in gate["groups"].items():
            data = by[g]
            counts, exp = pair_counts(data), expected(data)
            row = dict(testable=gg["testable"], paragraphs=gg["paragraphs"], lines=gg["lines"],
                       counts=counts, expected=[float(x) for x in exp], total=sum(counts), exp_total=float(sum(exp)))
            if gg["testable"]:
                null = null_of(data, Random(SEED))
                row["p"] = tail(null, row["total"])
            rows[g] = row
        (out / f"score_{tag}.json").write_text(json.dumps(dict(verdict=call(rows), groups=rows), indent=1))
        print(tag, call(rows), flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    md = ["# T668 · One hand's habit or shared by every hand?\n"]
    tags = [t for t in ("ZL3b", "IT2a", "ZL3b_davis") if (out / f"gate_{t}.json").exists()]
    scores = {t: json.loads((out / f"score_{t}.json").read_text()) for t in tags if (out / f"score_{t}.json").exists()}
    md.append(f"ZL3b verdict: **{scores['ZL3b']['verdict'] if 'ZL3b' in scores else 'not scored'}**.\n")
    for t in tags:
        gate = json.loads((out / f"gate_{t}.json").read_text())
        md.append(f"## {t}: pairs per hand and power gate\n")
        md.append(f"Planted ratio {gate['ratio']:.4f} (T658's pooled ZL count of 647 over its exact expectation).\n")
        md += table("Hand Paragraphs Lines Adjacent-pairs Exact-E Planted Cut Completed Detected False Gate".split(),
                    [(g, v["paragraphs"], v["lines"], v.get("adjacent", "—"),
                      f"{v['expected']:.1f}" if "expected" in v else "—", v.get("target", "—"), v.get("cut", "—"),
                      v.get("completed", "—"), v.get("detected", "—"), v.get("false", "—"),
                      "testable" if v["testable"] else "untestable") for g, v in gate["groups"].items()])
        if t in scores:
            s = scores[t]
            md.append(f"\n### {t}: observed (verdict **{s['verdict']}**)\n")
            md += table(["Hand", "Testable", "Total O", "Total E", "O/E", "p"],
                        [(g, "yes" if v["testable"] else "no", v["total"], f"{v['exp_total']:.1f}",
                          f"{v['total'] / v['exp_total']:.3f}", f"{v['p']:.5f}" if "p" in v else "—")
                         for g, v in s["groups"].items()])
            md.append(f"\n### {t}: O/E per pair and hand (descriptive)\n")
            names = [f"{a}>{b}" for a, b in SEVEN_NAMES]
            md += table(["Hand", *names],
                        [(g, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["expected"])))
                         for g, v in s["groups"].items()])
        md.append("")
    md += ["## Notes\n",
           "- p = .0001 is the floor of 10,000 draws: no shuffled total reached the observed total.",
           "- Hand 1 against Currier A without hand 1: the rest of A is 7 paragraphs and 80 lines in ZL3b, 9 and 80 in IT2a. It fails the gate (0 of 20), so no comparison is drawn.",
           "- Hand 5 (94 lines) and hand 4 (f85r2 under Davis's map, 22 lines) are untestable.",
           "- Per-pair counts in a hand are descriptive. Hand 3's y>o (1.00) and s>q (0.99) sit at expectation.",
           "- The released Davis map is not on the Mac mini. The Davis reading moves only f85r2, the disagreement T656 recorded.\n"]
    (out / "t668.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    variant = "davis" if "--davis" in ARGS else ""
    if ARGS[6] == "gate":
        run_gate(repo, dl, out, names, variant)
    elif ARGS[6] == "score":
        run_score(repo, dl, out, names, variant)
    else:
        run_report(out)
