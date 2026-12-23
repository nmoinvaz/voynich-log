"""T725. Which closing units rise on line-opening words, against T632's exact within-line null.
Usage: t725_units.py REPO BIBLES SCRIPTS DL fixture|gate|score [--mutate=]"""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import json
from math import floor, isclose
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
ARGV, sys.argv = sys.argv, sys.argv[:5]
import t685_shares as exact
import t715_parts as parts
from t414_bh import bh
from t636_roles import row, table
sys.argv = ARGV

check, lines, ROOT = parts.check, parts.lines, parts.ROOT
READINGS, SAMPLES = ("ZL3b", "IT2a", "GC2a"), ("First", "Final")
TRIALS, NEED, FLOOR, Q, SEED = 20, 16, 30, .05, 725


def unit(word, fault=""):
    glyphs = tuple(lines.glyphs(word))
    _, ending = parts.units.split_voy(glyphs if fault == "unit" else glyphs[1:])
    check(size(ending) == parts.parts(word)[2][2], "T715 closer differs")
    return ending


def size(u):
    return 0 if u == "-" else len(lines.glyphs(u))


def kind(u):
    return {1: "short", 2: "middle"}.get(size(u), "long")


class Cell:
    def __init__(self, rows):
        self.pages = [p for p, _ in rows]
        self.words = [w for _, w in rows]
        self.lines = [[unit(x) for x in w] for w in self.words]
        self.cache = {}

    def dist(self, u):
        if u not in self.cache:
            self.cache[u] = exact.distribution(self.lines, u)
        return self.cache[u]

    def p(self, u, count, fault=""):
        _, _, _, tails, n = self.dist(u)
        upper = tails[count]
        lower = n - (tails[count+1] if count+1 < len(tails) else 0)
        return min(1., (1 if fault == "tail" else 2)*min(upper, lower)/n)

    def test(self, openers):
        tested = sorted(u for u, c in openers.items() if u != "-" and c >= FLOOR)
        ps = [self.p(u, openers[u]) for u in tested]
        passed, adjusted = bh(ps, Q)
        return {u: dict(p=ps[i], adj=adjusted[i],
                        call=("rise" if openers[u] > self.dist(u)[1] else "fall") if i in passed else "—")
                for i, u in enumerate(tested)}


def swap_in(base, u, shift, rng, fault=""):
    """T685's upward plant, returning the lines as well."""
    eligible = [i for i, line in enumerate(base) if line[0] != u and u in line[1:]]
    if len(eligible) < shift:
        return None
    changed = list(base)
    for i in rng.sample(eligible, shift):
        w = list(base[i])
        j = rng.choice([j for j in range(1, len(w)) if w[j] == u])
        w[j], w[0] = w[0], w[j]
        if fault == "plant":
            w.pop()
        check(sorted(w) == sorted(base[i]), "line inventory changed")
        changed[i] = w
    return changed


def gate_cell(cell):
    totals = Counter(u for line in cell.lines for u in line)
    target = min((u for u in totals if u != "-" and kind(u) == "long"), key=lambda u: (-totals[u], u))
    expected = float(cell.dist(target)[1])
    shift = floor(.5*expected + .5)
    inventory = [[unit(x) for x in sorted(w)] for w in cell.words]
    rng = Random(SEED)
    completed = found = noisy = others = 0
    for _ in range(TRIALS):
        base = []
        for source in inventory:
            line = source.copy()
            i = rng.randrange(len(line))
            line[0], line[i] = line[i], line[0]
            base.append(line)
        noisy += any(v["call"] != "—" for v in cell.test(Counter(x[0] for x in base)).values())
        twin = Random()
        twin.setstate(rng.getstate())
        planted = swap_in(base, target, shift, rng)
        if planted is None:
            continue
        check(exact.plant(base, target, shift, twin) == sum(x[0] == target for x in planted), "T685 plant differs")
        completed += 1
        result = cell.test(Counter(x[0] for x in planted))
        found += result.get(target, {}).get("call") == "rise"
        others += sum(v["call"] == "rise" for u, v in result.items() if u != target)
    return dict(unit=target, words=totals[target], expected=expected, shift=shift, completed=completed,
                found=found, noisy=noisy, others=others, ok=found >= NEED)


def observe(cell):
    openers = Counter(x[0] for x in cell.lines)
    tests = cell.test(openers)
    total = len(cell.lines)
    excess = defaultdict(float)
    words = Counter(u for line in cell.lines for u in line)
    for line in cell.lines:
        n = len(line)
        for u in set(line) - {"-"}:
            excess[u] += size(u)*((line[0] == u) - line.count(u)/n)*n/(n-1)/total
    units = {}
    for u in words:
        expected = sum(line.count(u)/len(line) for line in cell.lines)
        if u in tests:
            check(isclose(expected, float(cell.dist(u)[1]), rel_tol=1e-9), "expected count")
        units[u] = dict(kind="none" if u == "-" else kind(u), words=words[u], openers=openers[u],
                        expected=expected, excess=excess[u], **tests.get(u, dict(p=None, adj=None, call="untested")))
    return dict(lines=total, pages=len(set(cell.pages)), units=units, length=sum(excess.values()))


def riser_words(cell, u):
    openers = Counter(w[0] for w, line in zip(cell.words, cell.lines) if line[0] == u)
    top = sorted(openers.items(), key=lambda t: (-t[1], t[0]))[:5]
    return [(word, n, sum(w.count(word)/len(w) for w in cell.words)) for word, n in top]


def later_rows(blocks):
    """T715's First selection with the paragraph-first flag kept."""
    for page, block, vocab in blocks:
        flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            w = words[bool(flags[i][1]):]
            if not w or not w[-1] or i+1 == len(block) or flags[i+1][0]:
                continue
            if not w[0] or flags[i+1][1] or not block[i+1][1] or not block[i+1][1][0]:
                continue
            readable = tuple(x for x in w if x)
            if len(readable) >= 4:
                yield page, readable, flags[i][0]


def verdict(testable, zl, risers, wide=False):
    """testable and risers cover the three B readings; zl holds the calls of ZL3b B."""
    if not all(testable):
        return "untestable, no verdict"
    if all(call not in ("rise", "fall") for call in zl):
        return "no habit"
    common = set.intersection(*risers)
    long = {u for u in common if kind(u) == "long" or (wide and kind(u) == "middle")}
    short = {u for u in common if kind(u) == "short"}
    return "long-unit habit" if long and not short else "mixed"


def fixture(fault):
    exact.fixtures("")
    for word, u, k in (("daiin", "aiin", "long"), ("sain", "ain", "long"), ("dar", "ar", "middle"),
                       ("qokal", "al", "middle"), ("or", "r", "short"), ("chy", "y", "short")):
        got = unit(word, fault)
        check(got == u and kind(got) == k, "unit fixture")
    check(unit("ch") == "-", "bare glyph fixture")
    toy = Cell.__new__(Cell)
    toy.lines, toy.cache = [["y", "y", "n"], ["n", "n"], ["n", "y", "r"], ["r"], ["y", "n"]], {}
    for u in ("y", "n", "r"):
        brute = [choice.count(u) for choice in product(*toy.lines)]
        for x in range(sum(u in line for line in toy.lines) + 1):
            tail = min(sum(v >= x for v in brute), sum(v <= x for v in brute))
            check(isclose(toy.p(u, x, fault), min(1, 2*tail/len(brute))), "two-sided p")
    passed, _ = bh([.001, .02, .04, .5], .5 if fault == "bh" else Q)
    check(passed == {0, 1}, "BH fixture")
    moved = swap_in([["n", "y"], ["y", "n"]], "y", 1, Random(0), fault)
    check(moved == [["y", "n"], ["y", "n"]], "plant fixture")
    check(swap_in([["y", "n"]], "y", 1, Random(0)) is None, "impossible plant")
    yes, calls = [True]*3, ["rise"]
    cases = [(yes, calls, [{"aiin"}]*3, "long-unit habit"),
             (yes, calls, [{"aiin", "y"}]*3, "mixed"),
             (yes, calls, [{"al"}]*3, "mixed"),
             (yes, calls, [{"aiin"}, {"ain"}, {"aiin"}], "mixed"),
             (yes, ["—"], [set()]*3, "no habit"),
             ([True, True, fault == "verdict"], calls, [{"aiin"}]*3, "untestable, no verdict")]
    for testable, zl, risers, expected in cases:
        check(verdict(testable, zl, risers) == expected, "verdict fixture")
    check(verdict(yes, calls, [{"al"}]*3, True) == "long-unit habit", "wide verdict fixture")


def load(repo, dl):
    data = parts.baseline(repo, dl, "")
    # Cell tests the word in slot 0, so final lines are reversed to put the last word there.
    cells = {(key, s): Cell([(p, w[::-1] if s == "Final" else w) for p, w in data[key][s]])
             for key in data for s in SAMPLES}
    later = {}
    for key, blocks in lines.voynich(repo, dl):
        rows = list(later_rows(blocks))
        check([r[:2] for r in rows] == data[key]["First"], "paragraph flags lost the sample")
        later[key] = Cell([r[:2] for r in rows if not r[2]])
    return cells, later


def keys():
    return [f"{name}-{section}" for section in "BA" for name in READINGS]


def gate(cells):
    results = {(k, s): gate_cell(cells[k, s]) for s in SAMPLES for k in keys()}
    print("# T725 · Power gate")
    print(f"\nA rise of 1.5 times in the commonest long unit, {TRIALS} within-line shuffles per cell. Found means the "
          f"unit is a riser after BH; testable needs {NEED}.\nOther risers counts further units called rising over "
          "the planted trials. Noisy is the number of unplanted shuffles with any unit passing.")
    for sample in SAMPLES:
        table(f"{sample} sample", "Cell Lines Unit Words Expected-openers Added Completed Found "
                                  "Other-risers Noisy Gate")
        for k in keys():
            r = results[k, sample]
            row(k, len(cells[k, sample].lines), r["unit"], r["words"], f"{r['expected']:.2f}", r["shift"],
                r["completed"], r["found"], r["others"], r["noisy"], "testable" if r["ok"] else "untestable")
    return results


def length_figure(key, sample):
    prefix = f"| {key} | {sample} | Main | "
    saved = [x.split("|") for x in (ROOT / "t715/tables.md").read_text().splitlines() if x.startswith(prefix)]
    return next(float(f[6]) for f in saved if f[5].strip() == "Closer")


def unit_rows(result):
    total = result["lines"]
    units = result["units"]
    tested = sorted((u for u in units if units[u]["p"] is not None), key=lambda u: (-units[u]["openers"], u))
    rest = [u for u in units if u not in tested and u != "-"]
    pooled = {name: sum(units[u][name] for u in rest) for name in ("words", "openers", "expected", "excess")}
    shown = [(u, units[u]["kind"], units[u]) for u in tested]
    shown.append((f"{len(rest)} others", "untested", dict(pooled, p=None, adj=None, call="—")))
    if "-" in units:
        shown.append(("no unit", "none", dict(units["-"], call="—")))
    for u, k, v in shown:
        yield (u, k, v["words"], v["openers"], f"{v['openers']/total:.2%}", f"{v['expected']/total:.2%}",
               f"{v['openers']/v['expected']:.3f}" if v["expected"] else "—",
               f"{100*(v['openers']-v['expected'])/total:+.2f}", f"{v['excess']:+.4f}",
               "—" if v["p"] is None else f"{v['p']:.3g}", "—" if v["adj"] is None else f"{v['adj']:.3g}", v["call"])


def score(cells, later, gates, fault):
    results = {key: observe(cell) for key, cell in cells.items()}
    for (k, s), r in results.items():
        check(isclose(r["length"] + (1e-3 if fault == "length" else 0), length_figure(k, s), abs_tol=5e-7),
              f"T715 closing-unit excess changed for {k} {s}")

    def calls(k):
        return {u: v["call"] for u, v in results[k, "First"]["units"].items()}

    B = [f"{name}-B" for name in READINGS]
    args = ([gates[k, "First"]["ok"] for k in B], calls("ZL3b-B").values(),
            [{u for u, c in calls(k).items() if c == "rise"} for k in B])
    main, wide = verdict(*args), verdict(*args, wide=True)

    print("# T725 · Closing units on line-opening words")
    print(f"\nVerdict: **{main}**. With middle units counted as long: {wide}.")
    print("\nPoints is opens minus expected as a percentage of lines. Length is the unit's share of the closing-unit "
          "length excess in glyphs; over a cell it sums to T715's Closer figure.")
    for sample in SAMPLES:
        table(f"{sample}: closing-unit length excess, T715 reproduced", "Cell Lines Pages Closer-excess")
        for k in keys():
            r = results[k, sample]
            row(k, r["lines"], r["pages"], f"{r['length']:+.6f}")
        for k in keys():
            table(f"{sample} {k}", "Unit Class Words Opens Open-share Expected-share Ratio Points Length p BH-p Call")
            for values in unit_rows(results[k, sample]):
                row(*values)

    table("Commonest opening words with each riser", "Sample Cell Unit Word Opens Expected Ratio")
    for sample in SAMPLES:
        for k in keys():
            for u, v in sorted(results[k, sample]["units"].items(), key=lambda t: -t[1]["openers"]):
                if v["call"] == "rise":
                    for word, n, expected in riser_words(cells[k, sample], u):
                        row(sample, k, u, word, n, f"{expected:.2f}", f"{n/expected:.3f}")

    table("Without paragraph-first lines", "Cell Lines Unit Class Opens Ratio p BH-p Call")
    without = {k: observe(later[k]) for k in keys()}
    for k in keys():
        r = without[k]
        for u, v in sorted(r["units"].items(), key=lambda t: (-t[1]["openers"], t[0])):
            if v["p"] is not None:
                row(k, r["lines"], u, v["kind"], v["openers"], f"{v['openers']/v['expected']:.3f}",
                    f"{v['p']:.3g}", f"{v['adj']:.3g}", v["call"])

    return dict(verdict=main, wide=wide,
                cells={f"{k} {s}": r for (k, s), r in results.items()},
                later=without, gate={f"{k} {s}": r for (k, s), r in gates.items()})


def main(argv):
    repo, dl, mode = Path(argv[1]), Path(argv[4]), argv[5]
    fault = next((v[9:] for v in argv if v.startswith("--mutate=")), "")
    fixture(fault)
    if mode == "fixture":
        print("fixtures pass")
        return
    exact.shares.old.vx.setup(repo, str(dl))
    cells, later = load(repo, dl)
    output = StringIO()
    with redirect_stdout(output):
        gates = gate(cells)
    if mode == "gate":
        print(output.getvalue(), end="")
        return
    check(mode == "score", "unknown mode")
    check(output.getvalue() == (ROOT / "t725/gate.md").read_text(), "committed gate differs")
    saved = score(cells, later, gates, fault)
    (ROOT / "t1102/replay/observed.json").write_text(json.dumps(saved, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv)
