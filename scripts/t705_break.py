"""T705. Do the seven opening pairs cross a paragraph break? Plan: results/t705/plan.md.

Usage: t705_break.py REPO BIBLES SCRIPTS DL OUTDIR gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. A break is the last line of a paragraph and the first line of the next paragraph on the same page.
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
import t668_hands as T  # noqa: E402
from t658_screen import classify  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, FRESH, GATE_HITS, GATE_P, STOP_P = 705, 10000, 20, 16, .05, .2
SEVEN, SEVEN_SET, SEVEN_NAMES = T.SEVEN, T.SEVEN_SET, T.SEVEN_NAMES
READINGS = ("ZL3b", "IT2a")


def paragraphs(path):
    """(language, page, section, first opener class, second opener class or None, last opener class)."""
    rows, hdr = pos.study.roles.lines_from(path), pos.study.roles.headers(path)
    out = []
    for lang in "AB":
        for p in pos.study.roles.original.T.build(rows, lang, hdr):
            o = [classify(line[0][0]) for line in p["lines"]]
            out.append((lang, p["page"], p["sec"], o[0], o[1] if len(o) > 1 else None, o[-1]))
    return out


def breaks(paras):
    """(stratum, last opener above, first opener below) for each same-page break."""
    out = []
    for p, q in zip(paras, paras[1:]):
        if (p[1] == q[1] or MUTATE == "page") and p[0] == q[0]:
            out.append(((q[0], q[2]), p[5], q[3]))
    return out


def inside(paras):
    """First line above second line, on pages that have a break; same strata."""
    pages = Counter(p[1] for p in paras)
    return [((p[0], p[2]), p[3], p[4]) for p in paras if pages[p[1]] > 1 and p[4] is not None]


def strata(rows):
    by = defaultdict(lambda: ([], []))
    for k, a, b in rows:
        by[k][0].append(a)
        by[k][1].append(b)
    return dict(sorted(by.items()))


def total(by):
    return sum(1 for a, b in by.values() for e in zip(a, b) if e in SEVEN_SET)


def counts(by):
    c = Counter(e for a, b in by.values() for e in zip(a, b))
    return [c[k] for k in SEVEN]


def expected(by):
    out = [0.0] * 7
    for a, b in by.values():
        n, ca, cb = len(a), Counter(a), Counter(b)
        for i, (x, y) in enumerate(SEVEN):
            out[i] += ca[x] * cb[y] / n
    return out


def exchanged(by, rng):
    out = {}
    for k, (a, b) in by.items():
        b = list(b)
        rng.shuffle(b)
        out[k] = (a, b)
    return out


def null_of(by, rng):
    return [total(exchanged(by, rng)) for _ in range(DRAWS)]


def gains(a, b):
    out = []
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if b[i] == b[j]:
                continue
            g = ((a[i], b[j]) in SEVEN_SET) + ((a[j], b[i]) in SEVEN_SET) - ((a[i], b[i]) in SEVEN_SET) - ((a[j], b[j]) in SEVEN_SET)
            if g > 0:
                out.append((i, j, g))
    return out


def plant(by, goal, rng):
    by = {k: (list(a), list(b)) for k, (a, b) in by.items()}
    have, cache = total(by), {}
    while have < goal:
        cand = []
        for k, (a, b) in by.items():
            if k not in cache:
                cache[k] = gains(a, b)
            cand += [(k, i, j, g) for i, j, g in cache[k] if g <= goal - have]
        if not cand:
            return by, False
        k, i, j, g = cand[rng.randrange(len(cand))]
        b = by[k][1]
        b[i], b[j] = b[j], b[i]
        cache.pop(k)
        have += g
    return by, True


def check_plant(base, text):
    for k, (a, b) in base.items():
        if text[k][0] != a or sorted(text[k][1]) != sorted(b):
            raise ValueError("plant changed an above-opener or a stratum inventory")


def fixture():
    T.screen_fixture(False)
    P = [("A", "f1r", "H", "q", None, "q"), ("A", "f1r", "H", "o", "q", "y"), ("A", "f1r", "H", "q", "ch", "d"),
         ("A", "f2r", "H", "o", "o", "s"), ("B", "f2r", "H", "q", "y", "y"), ("B", "f2r", "H", "d", "d", "q"),
         ("B", "f2r", "S", "q", "q", "o")]
    got = breaks(P)
    if got != [(("A", "H"), "q", "o"), (("A", "H"), "y", "q"), (("B", "H"), "y", "d"), (("B", "S"), "q", "q")]:
        raise ValueError(f"break fixture differs: {got}")
    if inside(P) != [(("A", "H"), "o", "q"), (("A", "H"), "q", "ch"), (("A", "H"), "o", "o"), (("B", "H"), "q", "y"), (("B", "H"), "d", "d"), (("B", "S"), "q", "q")]:
        raise ValueError(f"inside fixture differs: {inside(P)}")
    rows = [(("A", "H"), "y", "o"), (("A", "H"), "o", "q"), (("A", "H"), "d", "q"), (("A", "H"), "q", "ch"), (("B", "S"), "y", "d"), (("B", "S"), "o", "q")]
    by = strata(rows)
    tot_exact = Fraction(0)
    for k, (a, b) in by.items():
        orders = list(permutations(b))
        tot_exact += Fraction(sum(sum(1 for e in zip(a, o) if e in SEVEN_SET) for o in orders), len(orders))
    if abs(float(tot_exact) - sum(expected(by))) > 1e-9:
        raise ValueError("expected total differs from enumeration")
    rng = Random(1)
    base = strata([(("A", "H"), x, y) for x, y in zip("yoqdsyqdyo", "qyqqoqCoqy")] + [(("B", "S"), x, y) for x, y in zip("ydoqsq", "doyqqy")])
    t0 = total(base)
    text, ok = plant(base, t0 + 2 + (1 if MUTATE == "plant" else 0), rng)
    check_plant(base, text)
    if not ok or total(text) != t0 + 2:
        raise ValueError("plant fixture differs")
    if counts(strata([(("A", "H"), "y", "o"), (("A", "H"), "q", "H")])) != [1, 0, 0, 0, 0, 0, 1]:
        raise ValueError("pair count fixture differs")


def run_gate(dl, out, names):
    fixture()
    ratio = T.pooled_ratio(dl / "ivtff" / "ZL3b-n.txt")
    if abs(ratio - 1.37) > .001:
        raise ValueError(f"T658 pooled ratio {ratio} is not 1.37")
    for name in names:
        by = strata(breaks(paragraphs(dl / "ivtff" / f"{name}-n.txt")))
        rng = Random(SEED)
        e = sum(expected(by))
        null = null_of(by, rng)
        mean = sum(null) / DRAWS
        sd = (sum((x - mean) ** 2 for x in null) / DRAWS) ** .5
        if abs(mean - e) > 4 * sd / DRAWS ** .5 + 1e-9:
            raise ValueError(f"{name}: null mean {mean} differs from exact {e}")
        target = int(e * ratio + .5)
        cut = next((x for x in range(sum(len(a) for a, _ in by.values()) + 1) if T.tail(null, x) < GATE_P), None)
        fresh = [exchanged(by, rng) for _ in range(FRESH)]
        false = sum(T.tail(null, total(f)) < GATE_P for f in fresh)
        done = found = 0
        for f in fresh:
            text, ok = plant(f, target, rng)
            check_plant(f, text)
            done += ok
            found += ok and T.tail(null, total(text)) < GATE_P
        res = dict(reading=name, ratio=ratio, breaks=sum(len(a) for a, _ in by.values()), strata=len(by),
                   stratum_sizes={f"{k[0]}-{k[1]}": len(v[0]) for k, v in by.items()}, expected=e, null_mean=mean, null_sd=sd,
                   target=target, cut=cut, completed=done, detected=found, false=false, testable=found >= GATE_HITS)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {k: v for k, v in res.items() if k != "stratum_sizes"}, flush=True)


def verdict(gate, p, o, e):
    if not gate["testable"]:
        return "untestable"
    if p < GATE_P and o > e:
        return "crosses"
    if p > STOP_P:
        return "stops"
    return "undecided"


def row_of(by, sub=None):
    by = {k: v for k, v in by.items() if sub is None or k[0] == sub}
    c, e = counts(by), expected(by)
    null = null_of(by, Random(SEED)) if by else []
    return dict(n=sum(len(a) for a, _ in by.values()), counts=c, expected=e, total=sum(c), exp_total=sum(e),
                p=T.tail(null, sum(c)) if null else None)


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        paras = paragraphs(dl / "ivtff" / f"{name}-n.txt")
        by, ins = strata(breaks(paras)), strata(inside(paras))
        if sum(len(a) for a, _ in by.values()) != gate["breaks"]:
            raise ValueError("breaks differ from the gate's")
        res = dict(reading=name, gate_testable=gate["testable"], break_all=row_of(by), break_A=row_of(by, "A"), break_B=row_of(by, "B"),
                   inside_all=row_of(ins), inside_A=row_of(ins, "A"), inside_B=row_of(ins, "B"))
        b = res["break_all"]
        res["verdict"] = verdict(gate, b["p"], b["total"], b["exp_total"])
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, res["verdict"], b["total"], round(b["exp_total"], 1), b["p"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    md = ["# T705: do the opening pairs cross a paragraph break?\n"]
    names = [n for n in READINGS if (out / f"gate_{n}.json").exists()]
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if "ZL3b" in scores:
        s = scores["ZL3b"]
        b = s["break_all"]
        md.append(f"ZL3b verdict: **{s['verdict']}**. {b['total']} of the seven pairs across {b['n']} breaks against {b['exp_total']:.1f} expected "
                  f"(O/E {b['total'] / b['exp_total']:.2f}, p {b['p']:.4f}).\n")
    md.append("## Power gate (exchanged data only)\n")
    md += table(["Reading", "Breaks", "Strata", "Exact E", "Null mean", "Null sd", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                [(n, g["breaks"], g["strata"], f"{g['expected']:.2f}", f"{g['null_mean']:.2f}", f"{g['null_sd']:.2f}", g["cut"], g["target"], g["completed"],
                  g["detected"], g["false"], "testable" if g["testable"] else "untestable")
                 for n in names for g in [json.loads((out / f"gate_{n}.json").read_text())]])
    md.append("")
    for n in names:
        g = json.loads((out / f"gate_{n}.json").read_text())
        md.append(f"{n} stratum sizes (language-section): " + ", ".join(f"{k} {v}" for k, v in g["stratum_sizes"].items()) + ".\n")
    for n, s in scores.items():
        md.append(f"## {n}: observed (verdict **{s['verdict']}**)\n")
        md += table(["Units", "Rows", "Total O", "Total E", "O/E", "p"],
                    [(label, s[k]["n"], s[k]["total"], f"{s[k]['exp_total']:.1f}", f"{s[k]['total'] / s[k]['exp_total']:.2f}" if s[k]["exp_total"] else "-",
                      f"{s[k]['p']:.4f}" if s[k]["p"] is not None else "-")
                     for label, k in (("Breaks, A and B", "break_all"), ("Breaks, A", "break_A"), ("Breaks, B", "break_B"),
                                      ("First above second, all", "inside_all"), ("First above second, A", "inside_A"), ("First above second, B", "inside_B"))]) + [""]
        names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Units", *names7], [(label, *((f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0") for o, e in zip(s[k]["counts"], s[k]["expected"])))
                                          for label, k in (("Breaks", "break_all"), ("Breaks A", "break_A"), ("Breaks B", "break_B"),
                                                           ("First above second", "inside_all"))]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t705.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    {"fixture": lambda: (fixture(), print("fixture ok")), "gate": lambda: run_gate(dl, out, names), "score": lambda: run_score(dl, out, names), "report": lambda: run_report(out)}[ARGS[6]]()
