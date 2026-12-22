"""T733. Whether B's line openers favor a closing unit or the first glyph before it.
Usage: t733_strata.py REPO BIBLES SCRIPTS DL fixture|gate|score [--mutate=]"""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from itertools import product
import json
from math import floor, isclose
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t725_units as T
from t636_roles import row, table

check, lines, ROOT = T.check, T.lines, T.ROOT
TARGETS = ("aiin", "or", "ol")
TRIALS, NEED, FLOOR, DRAWS, SEED = 20, 16, 30, 2000, 733
GLYPH, UNIT = 0, 1


def records(cell):
    """(page, [(first glyph, unit), ...]) per line, the opener first."""
    return [(page, [(lines.glyphs(w)[0], u) for w, u in zip(words, found, strict=True)])
            for page, words, found in zip(cell.pages, cell.words, cell.lines, strict=True)]


def strata(recs, hold, floor_=FLOOR, fault=""):
    """Kept lines as (page, stratum, values of the opener and its stratum-mates), opener first."""
    counts = Counter(line[0][hold] for _, line in recs)
    eligible = {s for s, n in counts.items() if n >= floor_}
    kept, alone = [], Counter()
    for page, line in recs:
        s = line[0][hold]
        if s not in eligible:
            continue
        mates = [w[1-hold] for w in line if w[hold] == s or fault == "mate"]
        if len(mates) < 2:
            alone[s] += 1
            continue
        kept.append((page, s, mates))
    return kept, {s: counts[s] for s in sorted(eligible)}, alone


@lru_cache(maxsize=None)
def draws(n):
    rng = Random(SEED)
    return np.array([rng.choices(range(n), k=n) for _ in range(DRAWS)])


def ratio(pages, num, den, fault=""):
    """sum num / sum den over lines, with the whole-page bootstrap interval."""
    index = {}
    at = [index.setdefault(p, len(index)) for p in pages]
    totals = np.zeros((len(index), 2))
    np.add.at(totals, at, np.column_stack([num, den]))
    picked = draws(len(index))
    if fault == "page":
        picked = np.zeros_like(picked)
    boot = totals[picked].sum(axis=1)
    check(bool((boot[:, 1] > 0).all()), "a draw has no expected count")
    lo, hi = np.percentile(boot[:, 0]/boot[:, 1], [2.5, 97.5])
    return float(totals[:, 0].sum()/totals[:, 1].sum()), float(lo), float(hi)


def terms(kept, target):
    opens = np.array([mates[0] == target for _, _, mates in kept], float)
    share = np.array([mates.count(target)/len(mates) for _, _, mates in kept])
    size = np.array([len(mates) for _, _, mates in kept], float)
    return [p for p, _, _ in kept], opens, share, size


def pooled(kept, target):
    pages, opens, share, _ = terms(kept, target)
    return ratio(pages, opens, share)


def matched_terms(opens, share, size, fault=""):
    others = share*size - opens
    return opens*(1 if fault == "matched" else (size-1)/size), others/size


def matched(kept, target):
    pages, opens, share, size = terms(kept, target)
    return ratio(pages, *matched_terms(opens, share, size))


def exact_p(kept, target):
    cell = T.Cell.__new__(T.Cell)
    cell.lines = [["x" if v == target else "." for v in mates] for _, _, mates in kept]
    cell.cache = {}
    return cell.p("x", sum(mates[0] == target for _, _, mates in kept))


def plant(base, target, shifts, rng, fault=""):
    changed = list(base)
    for s in sorted(shifts):
        eligible = [i for i, (_, own, m) in enumerate(base) if own == s and m[0] != target and target in m[1:]]
        if len(eligible) < shifts[s]:
            return None
        for i in rng.sample(eligible, shifts[s]):
            page, own, mates = base[i]
            w = list(mates)
            j = rng.choice([j for j in range(1, len(w)) if w[j] == target])
            w[j], w[0] = w[0], w[j]
            if fault == "plant":
                w.pop()
            check(sorted(w) == sorted(mates), "line inventory changed")
            changed[i] = page, own, w
    return changed


def gate_cell(kept, target):
    inventory = [(page, s, sorted(mates)) for page, s, mates in kept]
    expected = defaultdict(float)
    for _, s, mates in inventory:
        expected[s] += mates.count(target)/len(mates)
    shifts = {s: floor(.5*e + .5) for s, e in expected.items()}
    rng = Random(SEED)
    completed = found = noisy = 0
    planted_ratios = []
    for _ in range(TRIALS):
        base = []
        for page, s, source in inventory:
            w = source.copy()
            i = rng.randrange(len(w))
            w[0], w[i] = w[i], w[0]
            base.append((page, s, w))
        noisy += pooled(base, target)[1] > 1
        planted = plant(base, target, shifts, rng)
        if planted is None:
            continue
        completed += 1
        point, lo, _ = pooled(planted, target)
        planted_ratios.append(point)
        found += lo > 1
    return dict(lines=len(kept), expected=sum(expected.values()), added=sum(shifts.values()), completed=completed,
                found=found, noisy=noisy, mean=float(np.mean(planted_ratios)) if planted_ratios else None,
                ok=found >= NEED)


def keys():
    return [f"{name}-{section}" for section in "BA" for name in T.READINGS]


def fmt(x):
    return "—" if x is None else f"{x:.3f}"


def gate(data):
    print("# T733 · Power gate")
    print(f"\nA rise of 1.5 times within each first-glyph stratum, {TRIALS} redraws per cell. Found means the pooled "
          f"ratio's page interval lies above 1; testable needs {NEED}.\nNoisy counts unplanted redraws found.")
    results = {}
    table("Gate", "Cell Unit Kept-lines Expected Added Completed Found Mean-planted-ratio Noisy Gate")
    for target in TARGETS:
        for k in keys():
            r = results[k, target] = gate_cell(strata(data[k], GLYPH)[0], target)
            row(k, target, r["lines"], f"{r['expected']:.2f}", r["added"], r["completed"], r["found"],
                fmt(r["mean"]), r["noisy"], "testable" if r["ok"] else "untestable")
    return results


def verdict(cells):
    """cells holds (testable, point, low, high) for the three B readings."""
    live = [c for c in cells if c[0]]
    if not live:
        return "no verdict"
    if all(lo > 1 for _, _, lo, _ in cells):
        return "unit habit"
    if all(lo <= 1 <= hi and point < 1.2 for _, point, lo, hi in live):
        return "first-glyph habit"
    return "mixed"


def whole_line(recs, keep, target):
    """T725's opener and whole-line share of a unit on the chosen lines."""
    chosen = [(page, [w[UNIT] for w in line]) for (page, line), use in zip(recs, keep, strict=True) if use]
    opens = [found[0] == target for _, found in chosen]
    share = [found.count(target)/len(found) for _, found in chosen]
    return [p for p, _ in chosen], np.array(opens, float), np.array(share)


def kept_mask(recs, hold):
    eligible = strata(recs, hold)[1]
    return [line[0][hold] in eligible and sum(w[hold] == line[0][hold] for w in line) > 1 for _, line in recs]


def forward(recs, target, saved):
    kept, counts, alone = strata(recs, GLYPH)
    point, lo, hi = pooled(kept, target)
    rows = []
    for s, openers in counts.items():
        part = [r for r in kept if r[1] == s]
        opens = sum(m[0] == target for _, _, m in part)
        expected = sum(m.count(target)/len(m) for _, _, m in part)
        rows.append(dict(stratum=s, openers=openers, alone=alone[s], kept=len(part), opens=opens, expected=expected,
                         p=exact_p(part, target) if part else None))

    everything = whole_line(recs, [True]*len(recs), target)
    merged = strata([(p, [("*", u) for _, u in line]) for p, line in recs], GLYPH)[0]
    _, opens, share, _ = terms(merged, target)
    check(len(merged) == len(recs) and opens.sum() == saved["openers"]
          and isclose(share.sum(), saved["expected"], rel_tol=1e-9), "one stratum does not give T725")
    on_kept = whole_line(recs, kept_mask(recs, GLYPH), target)
    check(len(on_kept[0]) == len(kept), "coverage mask differs")
    return dict(point=point, lo=lo, hi=hi, matched=matched(kept, target), p=exact_p(kept, target),
                lines=len(recs), kept=len(kept), strata=rows,
                opens=int(sum(r["opens"] for r in rows)), expected=sum(r["expected"] for r in rows),
                all_opens=int(everything[1].sum()), all_expected=float(everything[2].sum()),
                kept_whole_opens=int(on_kept[1].sum()), kept_whole_expected=float(on_kept[2].sum()),
                kept_whole=ratio(*on_kept))


def reverse(recs):
    kept, counts, alone = strata(recs, UNIT)
    heads = Counter(line[0][GLYPH] for _, line in recs)
    targets = {}
    for g in sorted((g for g, n in heads.items() if n >= FLOOR), key=lambda g: (-heads[g], g)):
        pages, opens, share, _ = terms(kept, g)
        point, lo, hi = ratio(pages, opens, share)
        chosen = [(p, [w[GLYPH] for w in line]) for p, line in recs]
        expected = sum(found.count(g)/len(found) for _, found in chosen)
        targets[g] = dict(openers=heads[g], kept=int(opens.sum()), expected=float(share.sum()), point=point,
                          lo=lo, hi=hi, p=exact_p(kept, g), whole=heads[g]/expected)
    return dict(lines=len(recs), kept=len(kept), strata=counts, alone=sum(alone.values()), targets=targets)


def interval(triple):
    return f"{triple[1]:.3f} to {triple[2]:.3f}"


def score(data, gates):
    saved = json.loads((ROOT / "t725/observed.json").read_text())["cells"]
    ahead = {(k, t): forward(data[k], t, saved[f"{k} First"]["units"][t]) for t in TARGETS for k in keys()}
    calls = {t: verdict([(gates[k, t]["ok"], ahead[k, t]["point"], ahead[k, t]["lo"], ahead[k, t]["hi"])
                         for k in keys() if k.endswith("-B")]) for t in TARGETS}
    back = {k: reverse(data[k]) for k in keys()}

    print("# T733 · Closing unit or first glyph")
    print(f"\nVerdict for aiin: **{calls['aiin']}**. The same rule gives {calls['or']} for or and {calls['ol']} "
          "for ol.")
    print("\nRatio is opens over expected. Whole-line is T725's null, stratum the null with the first glyph held "
          "fixed. Intervals are 95% page draws.")
    for t in TARGETS:
        table(f"{t}: first glyph held fixed", "Cell Lines Kept Opens Expected Ratio Interval p Gate Line-matched "
                                              "Line-matched-interval")
        for k in keys():
            r = ahead[k, t]
            row(k, r["lines"], r["kept"], r["opens"], f"{r['expected']:.2f}", f"{r['point']:.3f}",
                interval((0, r["lo"], r["hi"])), f"{r['p']:.3g}", f"{gates[k, t]['found']} of {TRIALS}",
                f"{r['matched'][0]:.3f}", interval(r["matched"]))
        table(f"{t}: coverage", "Cell All-opens All-expected All-ratio Kept-opens Kept-whole-line-expected "
                                "Kept-whole-line-ratio Interval")
        for k in keys():
            r = ahead[k, t]
            row(k, r["all_opens"], f"{r['all_expected']:.2f}", f"{r['all_opens']/r['all_expected']:.3f}",
                r["kept_whole_opens"], f"{r['kept_whole_expected']:.2f}", f"{r['kept_whole'][0]:.3f}",
                interval(r["kept_whole"]))
    for t in TARGETS:
        table(f"{t}: strata", "Cell Glyph Openers No-mate Kept Opens Expected Ratio p")
        for k in keys():
            for s in ahead[k, t]["strata"]:
                row(k, s["stratum"], s["openers"], s["alone"], s["kept"], s["opens"], f"{s['expected']:.2f}",
                    fmt(s["opens"]/s["expected"] if s["expected"] else None),
                    "—" if s["p"] is None else f"{s['p']:.3g}")
    table("Reverse: closing unit held fixed", "Cell Glyph Openers Whole-line-ratio Kept-opens Expected Ratio "
                                              "Interval p")
    for k in keys():
        for g, r in back[k]["targets"].items():
            row(k, g, r["openers"], f"{r['whole']:.3f}", r["kept"], f"{r['expected']:.2f}", f"{r['point']:.3f}",
                interval((0, r["lo"], r["hi"])), f"{r['p']:.3g}")
    table("Reverse: unit strata", "Cell Lines Kept No-mate Strata")
    for k in keys():
        r = back[k]
        row(k, r["lines"], r["kept"], r["alone"], ", ".join(f"{s} {n}" for s, n in r["strata"].items()))

    return dict(verdict=calls, forward={f"{k} {t}": r for (k, t), r in ahead.items()}, reverse=back,
                gate={f"{k} {t}": r for (k, t), r in gates.items()})


def fixture(fault):
    T.fixture("")
    recs = [("p", [("d", "aiin"), ("d", "y"), ("s", "aiin")]),
            ("p", [("s", "y"), ("s", "aiin"), ("d", "y")]),
            ("q", [("d", "y"), ("s", "aiin")]),
            ("q", [("k", "aiin"), ("k", "aiin")])]
    kept, counts, alone = strata(recs, GLYPH, 1, fault)
    check(counts == {"d": 2, "k": 1, "s": 1} and alone == {"d": 1}, "stratum inventory")
    check([(s, m) for _, s, m in kept] == [("d", ["aiin", "y"]), ("s", ["y", "aiin"]), ("k", ["aiin", "aiin"])],
          "stratum-mates")
    check(set(strata(recs, GLYPH, 2)[1]) == {"d"}, "floor")

    toy = [("p", "d", ["x", "y", "y"]), ("p", "d", ["x", "x"]), ("r", "s", ["y", "x", "y", "x"])]
    num, den, hits = [], [], []
    for choice in product(*(range(len(m)) for _, _, m in toy)):
        drawn = [(p, s, [m[i]] + m[:i] + m[i+1:]) for (p, s, m), i in zip(toy, choice)]
        _, opens, share, size = terms(drawn, "x")
        top, bottom = matched_terms(opens, share, size, fault)
        num.append(top.sum())
        den.append(bottom.sum())
        hits.append(opens.sum())
    check(isclose(np.mean(num), np.mean(den)), "line-matched null")
    check(isclose(np.mean(hits), terms(toy, "x")[2].sum()), "expected opens")
    seen = terms(toy, "x")[1].sum()
    tail = min(sum(h >= seen for h in hits), sum(h <= seen for h in hits))
    check(isclose(exact_p(toy, "x"), min(1, 2*tail/len(hits))), "exact p")
    check(isclose(exact_p([(p, s, ["ch" if v == "x" else v for v in m]) for p, s, m in toy], "ch"),
                  exact_p(toy, "x")), "ch target")

    point, lo, hi = ratio(["p", "p", "r"], [1, 1, 0], [.5, .5, 1], fault)
    check(point == 1 and lo == 0 and hi == 2, "page weighting")

    base = [("p", "d", ["y", "aiin"]), ("p", "d", ["aiin", "y"]), ("r", "s", ["y", "aiin"])]
    moved = plant(base, "aiin", {"d": 1, "s": 1}, Random(0), fault)
    check([m for _, _, m in moved] == [["aiin", "y"], ["aiin", "y"], ["aiin", "y"]], "plant")
    check(plant(base, "aiin", {"d": 2}, Random(0)) is None, "impossible plant")

    up, level, high = (True, 1.6, 1.3, 1.9), (True, 1.05, .9, 1.2), (True, 1.25, .95, 1.5)
    weak = (False, 1.4, .8, 2.) if fault != "verdict" else (True, 1.4, .8, 2.)
    for cells, expected in (([up]*3, "unit habit"), ([level]*3, "first-glyph habit"), ([up, level, up], "mixed"),
                            ([level, level, high], "mixed"), ([level, level, weak], "first-glyph habit"),
                            ([(False, 1., .5, 2.)]*3, "no verdict")):
        check(verdict(cells) == expected, "verdict fixture")


def load(repo, dl):
    cells, _ = T.load(repo, dl)
    return {k: records(cells[k, "First"]) for k in keys()}


def main(argv):
    repo, dl, mode = Path(argv[1]), Path(argv[4]), argv[5]
    fault = next((v[9:] for v in argv if v.startswith("--mutate=")), "")
    fixture(fault)
    if mode == "fixture":
        print("fixtures pass")
        return
    T.exact.shares.old.vx.setup(repo, str(dl))
    data = load(repo, dl)
    output = StringIO()
    with redirect_stdout(output):
        gates = gate(data)
    if mode == "gate":
        print(output.getvalue(), end="")
        return
    check(mode == "score", "unknown mode")
    check(output.getvalue() == (ROOT / "t733/gate.md").read_text(), "committed gate differs")
    saved = score(data, gates)
    (ROOT / "t733/observed.json").write_text(json.dumps(saved, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv)
