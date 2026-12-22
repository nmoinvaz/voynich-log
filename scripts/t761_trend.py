"""T761. Does the line-end tie fall as the two ends move apart? Plan: results/t761/plan.md.

Usage: t761_trend.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [VARIANT] [--graded] [--mutate=NAME]
READING is ZL3b or IT2a. VARIANT is glyph (primary), word or last. Units are T759's line-end pairs, binned by line-length difference.
"""
import json
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t759_ends as E  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

T, B, G, H, classify = E.T, E.B, E.G, E.H, E.classify
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, LEVEL, RATIO, DRAWS = 761, 20, .05, 1.37, 10000
HITS = 15 if MUTATE == "cut" else 16
READINGS, VARIANTS = ("ZL3b", "IT2a"), ("glyph", "word", "last")
EDGES = {"glyph": [(0, 3 if MUTATE == "edge" else 2), (3, 5), (6, 9), (10, 14), (15, None)], "word": [(0, 0), (1, 1), (2, 2), (3, 3), (4, None)]}
GRADED = [1.37, 1.28, 1.19, 1.10]


def units(L):
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]:
            continue
        out.append(dict(page=b[1], up=a[2][-1], lo=b[2][-1], nu=len(a[2]), nl=len(b[2]), gu=sum(map(len, a[2])), gl=sum(map(len, b[2]))))
    return out


def bin_of(d, edges):
    return next(i for i, (lo, hi) in enumerate(edges) if d >= lo and (hi is None or d <= hi))


def prep(us, variant):
    edges = EDGES["word" if variant == "word" else "glyph"]
    dist = (lambda u: abs(u["nu"] - u["nl"])) if variant == "word" else (lambda u: abs(u["gu"] - u["gl"]))
    pick = (lambda w: w[-1]) if variant == "last" else (lambda w: w[0])
    return B.strata([((bin_of(dist(u), edges), u["page"]), classify(pick(u["up"])), classify(pick(u["lo"]))) for u in us]), len(edges)


def bin_totals(by, nb):
    o = [0] * nb
    for (b, _), (a, l) in by.items():
        o[b] += sum(1 for e in zip(a, l) if e in B.SEVEN_SET)
    return o


def bin_expected(by, nb):
    e = [0.0] * nb
    for k, v in by.items():
        e[k[0]] += sum(B.expected({k: v}))
    return e


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sx, sy = sum((a - mx) ** 2 for a in rx) ** .5, sum((b - my) ** 2 for b in ry) ** .5
    return 0.0 if not sx or not sy else sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy)


def trend(o, e):
    use = [i for i in range(len(e)) if e[i] > 0]
    if len(use) < 3:
        raise ValueError("fewer than three bins with an expectation")
    return spearman(use, [o[i] / e[i] for i in use])


def tail(null, x, up=False):
    return (1 + sum((n >= x - 1e-12) if up else (n <= x + 1e-12) for n in null)) / (1 + len(null))


def null_draws(by, nb, e, rng):
    o = [bin_totals(B.exchanged(by, rng), nb) for _ in range(DRAWS)]
    for b in range(nb):
        col = [x[b] for x in o]
        mean = sum(col) / DRAWS
        sd = (sum((x - mean) ** 2 for x in col) / DRAWS) ** .5
        if abs(mean - e[b]) > 4 * sd / DRAWS ** .5 + 1e-9:
            raise ValueError(f"null mean {mean} differs from exact {e[b]} in bin {b}")
    return o, [trend(x, e) for x in o]


def verdict(gates, rhos, ps):
    neg = [(r < 0 or MUTATE == "sign") and p < LEVEL for r, p in zip(rhos, ps)]
    if all(neg):
        return "nearby-glance"
    if (all(gates) or MUTATE == "ungated") and all(p >= LEVEL for p in ps):
        return "no trend"
    return "mixed"


def enough(h):
    return h >= HITS


def fixture():
    E.fixture()
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d", "n")], [False, False, True], True, False),
         ("A", "f1r", [("y",), ("o", "x"), ("s", "r")], [False, False, True], False, False),
         ("A", "f1r", [("o",), ("s",), ("d",), ("q", "y")], [False, False, False, False], False, True),
         ("A", "f2r", [("d",), ("y",), ("y",)], [False, False, True], True, False),
         ("A", "f2r", [("q",), ("d",), ("o",)], [False, True, False], False, True)]
    got = units(L)
    if [(u["page"], u["up"], u["lo"], u["nu"], u["nl"]) for u in got] != [(u["page"], u["up"], u["lo"], u["nu"], u["nl"]) for u in E.units(L)]:
        raise ValueError("units differ from T759's")
    if [(u["gu"], u["gl"]) for u in got] != [(6, 5), (5, 5), (3, 3)]:
        raise ValueError(f"glyph counts differ: {[(u['gu'], u['gl']) for u in got]}")
    g = [bin_of(d, EDGES["glyph"]) for d in (0, 2, 3, 5, 6, 9, 10, 14, 15, 99)]
    w = [bin_of(d, EDGES["word"]) for d in (0, 1, 2, 3, 4, 9)]
    if g != [0, 0, 1, 1, 2, 2, 3, 3, 4, 4] or w != [0, 1, 2, 3, 4, 4]:
        raise ValueError(f"bin edges differ: {g} {w}")
    by = B.strata([((b, "p1"), x, y) for b, x, y in zip([0, 0, 1, 1, 2, 2, 2, 0], "yoqdsyqd", "qyqqoqCo")] + [((b, "p2"), x, y) for b, x, y in zip([1, 2, 2, 0], "ydoq", "doyq")])
    if sum(bin_totals(by, 3)) != B.total(by) or abs(sum(bin_expected(by, 3)) - sum(B.expected(by))) > 1e-9:
        raise ValueError("bin sums differ from the stratum totals")
    two = bin_totals(by, 3)
    if bin_totals(B.exchanged(by, Random(4)), 3) == two and bin_totals(B.exchanged(by, Random(5)), 3) == two and bin_totals(B.exchanged(by, Random(6)), 3) == two:
        raise ValueError("exchange left the bins unchanged")
    if abs(spearman([0, 1, 2, 3, 4], [5, 4, 3, 2, 1]) + 1) > 1e-12 or abs(spearman([0, 1, 2], [1, 3, 2]) - .5) > 1e-12 or spearman([0, 1, 2], [2, 2, 2]) != 0:
        raise ValueError("spearman fixture differs")
    if abs(spearman([0, 1, 2, 3], [1, 1, 2, 0]) - spearman([0, 1, 2, 3], [1.5, 1.5, 3, 0])) > 1e-12 or ranks([3, 1, 3, 2]) != [3.5, 1.0, 3.5, 2.0]:
        raise ValueError("rank ties differ")
    if abs(trend([5, 4, 3, 2], [1, 1, 1, 1]) + 1) > 1e-12 or abs(trend([1, 2, 3, 4], [1, 1, 1, 1]) - 1) > 1e-12 or abs(trend([9, 4, 1, 0], [3, 2, 1, 0]) + 1) > 1e-12:
        raise ValueError("trend fixture differs")
    if tail([1, 2, 3, 4], 2) != 3 / 5 or tail([1, 2, 3, 4], 2, True) != 4 / 5 or tail([1, 2, 3, 4], 0) != 1 / 5:
        raise ValueError("tail fixture differs")
    cases = [((True, True), (-.9, -.8), (.01, .03), "nearby-glance"), ((True, True), (-.9, .2), (.01, .6), "mixed"), ((True, True), (.9, .2), (.9, .6), "no trend"),
             ((True, False), (.1, .2), (.3, .6), "mixed"), ((True, True), (-.5, -.5), (.05, .2), "no trend"), ((True, True), (.9, -.9), (.01, .04), "mixed"),
             ((True, True), (-.6, -.7), (.049, .049), "nearby-glance"), ((False, False), (.1, .2), (.3, .6), "mixed")]
    got = [verdict(*a) for *a, _ in cases]
    if got != [c[-1] for c in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16) or enough(14):
        raise ValueError("gate threshold fixture differs")


def load(dl, name):
    return units(lines(dl / "ivtff" / f"{name}-n.txt"))


def plant_bins(copy, ratios, e, n, rng):
    ok = True
    for b, r in enumerate(ratios):
        if r <= 1:
            continue
        sub = {k: v for k, v in copy.items() if k[0] == b}
        goal = H.binomial(n[b], min(1.0, r * e[b] / n[b]), rng)
        text, done = G.plant(sub, goal, rng)
        B.check_plant(sub, text)
        copy.update(text)
        ok &= done
    return ok


def run_gate(dl, out, names, graded):
    fixture()
    ratios = GRADED if graded else [RATIO]
    tag = "graded" if graded else "gate"
    for name in names:
        us = load(dl, name)
        if [(u["page"], u["up"], u["lo"], u["nu"], u["nl"]) for u in us] != [(u["page"], u["up"], u["lo"], u["nu"], u["nl"]) for u in E.units(lines(dl / "ivtff" / f"{name}-n.txt"))]:
            raise ValueError("units differ from T759's")
        by, nb = prep(us, "glyph")
        e = bin_expected(by, nb)
        n = [sum(len(v[0]) for k, v in by.items() if k[0] == b) for b in range(nb)]
        rng = Random(SEED)
        o_null, null = null_draws(by, nb, e, rng)
        fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
        false = sum(tail(null, trend(bin_totals(f, nb), e)) < LEVEL for f in fresh)
        done = found = 0
        trials = []
        for f in fresh:
            ok = plant_bins(f, ratios, e, n, rng)
            t = bin_totals(f, nb)
            rho = trend(t, e)
            p = tail(null, rho)
            done += ok
            found += bool(ok and p < LEVEL)
            trials.append(dict(completed=bool(ok), planted=t, rho=rho, p=p, detected=bool(ok and p < LEVEL)))
        cut = max((r for r in null if tail(null, r) < LEVEL), default=None)
        res = dict(reading=name, ratios=ratios, pairs=sum(n), pages=len({k[1] for k in by}), bin_units=n, bin_expected=e, null_rho_mean=sum(null) / DRAWS,
                   cut_rho=cut, completed=done, detected=found, false=false, testable=enough(found), trials=trials)
        (out / f"{tag}_{name}.json").write_text(json.dumps(res, indent=1))
        print(name, {k: v for k, v in res.items() if k != "trials"}, flush=True)


def stat(by, nb):
    e = bin_expected(by, nb)
    rng = Random(SEED)
    o_null, null = null_draws(by, nb, e, rng)
    o = bin_totals(by, nb)
    rho = trend(o, e)
    bins = []
    for b in range(nb):
        sub = {k: v for k, v in by.items() if k[0] == b}
        lo, hi = T.bootstrap(sub, SEED) if sub and e[b] > 0 else (None, None)
        bins.append(dict(units=sum(len(v[0]) for v in sub.values()), pages=len(sub), O=o[b], E=e[b], oe=o[b] / e[b] if e[b] else None, lo=lo, hi=hi,
                         p=tail([x[b] for x in o_null], o[b], True)))
    return dict(bins=bins, rho=rho, p=tail(null, rho), p_up=tail(null, rho, True), null_rho_sd=(sum(x * x for x in null) / DRAWS) ** .5)


def run_score(dl, out, names, variants):
    for name in names:
        us = load(dl, name)
        for v in variants:
            by, nb = prep(us, v)
            res = dict(reading=name, variant=v, **stat(by, nb))
            (out / f"score_{name}_{v}.json").write_text(json.dumps(res, indent=1))
            print(name, v, round(res["rho"], 3), res["p"], [round(b["oe"], 2) if b["oe"] is not None else None for b in res["bins"]], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


BIN_NAMES = {"glyph": ["0 to 2", "3 to 5", "6 to 9", "10 to 14", "15 or more"], "word": ["0", "1", "2", "3", "4 or more"]}
VLABEL = {"glyph": "Glyph-count difference, first glyphs (primary)", "word": "Word-count difference, first glyphs (beside)", "last": "Glyph-count difference, last glyphs (beside)"}


def final(out):
    gates = [json.loads((out / f"gate_{n}.json").read_text())["testable"] for n in READINGS]
    sc = [json.loads((out / f"score_{n}_glyph.json").read_text()) for n in READINGS]
    return gates, sc, verdict(gates, [s["rho"] for s in sc], [s["p"] for s in sc])


def run_report(out):
    md = ["# T761: does the line-end tie fall as the two ends move apart?\n"]
    gates, sc, v = final(out)
    md.append(f"Verdict: **{v}**. Primary Spearman between bin rank and O/E: " + "; ".join(f"{n} {s['rho']:+.2f} (p {s['p']:.4f})" for n, s in zip(READINGS, sc))
              + f". Gate (nearest-bin plant): {'passed in both readings' if all(gates) else 'not passed in both readings'}.\n")
    for tag, title in (("gate", "Power gate: tie 1.37 planted in the nearest bin only (exchanged data only)"), ("graded", "Beside, post hoc: tie planted in four bins falling 1.37, 1.28, 1.19, 1.10")):
        files = [out / f"{tag}_{n}.json" for n in READINGS]
        if not all(f.exists() for f in files):
            continue
        gs = [json.loads(f.read_text()) for f in files]
        md.append(f"## {title}\n")
        md += table(["Reading", "Line pairs", "Pages", "Bin units", "Bin E", "Rho cut (p < .05)", "Completed", "Detected of 20", "False of 20", "Gate"],
                    [(g["reading"], g["pairs"], g["pages"], " / ".join(map(str, g["bin_units"])), " / ".join(f"{x:.1f}" for x in g["bin_expected"]), f"{g['cut_rho']:+.2f}", g["completed"],
                      g["detected"], g["false"], "testable" if g["testable"] else "untestable") for g in gs]) + [""]
    for n in READINGS:
        for var in VARIANTS:
            f = out / f"score_{n}_{var}.json"
            if not f.exists():
                continue
            s = json.loads(f.read_text())
            md.append(f"## {n}: {VLABEL[var]}\n")
            md += table(["Bin", "Line pairs", "Pages", "O", "E", "O/E", "Interval", "p (upper)"],
                        [(BIN_NAMES["word" if var == "word" else "glyph"][i], b["units"], b["pages"], b["O"], f"{b['E']:.1f}", f"{b['oe']:.2f}" if b["oe"] is not None else "-",
                          f"{b['lo']:.2f} to {b['hi']:.2f}" if b["lo"] is not None else "-", f"{b['p']:.4f}") for i, b in enumerate(s["bins"])]) + [""]
            md.append(f"Spearman {s['rho']:+.3f}, p (negative trend) {s['p']:.4f}, p (positive trend) {s['p_up']:.4f}.\n")
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t761.md").write_text("\n".join(md) + "\n")
    (out / "verdict.json").write_text(json.dumps(dict(verdict=v, gates=gates, rho=[s["rho"] for s in sc], p=[s["p"] for s in sc])))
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
        run_gate(dl, out, names, "--graded" in ARGS)
    elif phase == "score":
        run_score(dl, out, names, rest[1].split(",") if len(rest) > 1 else list(VARIANTS))
    else:
        run_report(out)
