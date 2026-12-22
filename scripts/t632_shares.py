"""T632. Analytic opening counts and exhaustive short-line checks."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import permutations
from math import factorial, sqrt
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t611_openings as old
from nulls_hapax_confirm import lines_from
from t325_oddity_screen import build
from t385_common import headers

GLYPHS = ("y", "t", "ch")
TESTED = ("All", "Paragraph later")


def load(path):
    rows, hdr, info = lines_from(path), headers(path), old.page_info(path)
    for lg in "AB":
        for para in build(rows, lg, hdr):
            page = info[para["page"]]
            for j, words in enumerate(para["lines"]):
                yield (lg, "later" if j else "first", page["hand"] or "?",
                       page["section"] or "?", words)


def moments(initials, g):
    p = Fraction(initials.count(g), len(initials))
    return p, p*(1-p)


def check_line(initials, mutate=False):
    # Enumerate positions so repeated words retain their full weight.
    hits = Counter(initials[p[0]] for p in permutations(range(len(initials))))
    if mutate:
        hits["y"] -= 1
    total = factorial(len(initials))
    for g in GLYPHS:
        k = hits[g]
        avg = Fraction(k, total)
        variance = (k*(1-avg)**2 + (total-k)*avg**2)/total
        if (avg, variance) != moments(initials, g):
            raise ValueError("enumerated moments differ")


def expected(lines):
    sums = defaultdict(Counter)
    for lg, pos, _, _, words in lines:
        initials = [w[0] for w in words]
        for g in GLYPHS:
            mu, var = moments(initials, g)
            for group in ("All", "Paragraph " + pos):
                cell = sums[lg, group, g]
                cell["total"] += initials.count(g)
                cell["mu"] += mu
                cell["var"] += var
    return sums


def check(data, estimates, repo, path, mutate):
    check_line(["y", "y", "ch"], mutate)
    if moments(["y", "y", "ch"], "y") != (Fraction(2, 3), Fraction(2, 9)):
        raise ValueError("toy line")
    if data["ZL3b"] != list(old.sample(repo, path)):
        raise ValueError("ZL reader mismatch")
    print("## Short-line check\n\n| Reading | Lines checked | Orders checked |")
    print("|---|---:|---:|")
    for name, lines in data.items():
        n = orders = 0
        for *_, words in lines:
            if len(words) <= 8:
                check_line([w[0] for w in words])
                n += 1
                orders += factorial(len(words))
        print(f"| {name} | {n} | {orders} |", flush=True)

    with redirect_stdout(StringIO()):
        index, _, _, null, _ = old.simulate(data["ZL3b"])
    print("\n## ZL null check\n\n| Section | Lines | Glyph | Analytic mean | T611 mean | Relative error |")
    print("|---|---|---|---:|---:|---:|")
    worst = 0
    for lg in "AB":
        for group in TESTED:
            for g in GLYPHS:
                key = lg, group, g
                actual = float(estimates["ZL3b"][key]["mu"])
                sim = mean(null[index[key]])
                error = abs(sim/actual - 1)
                worst = max(worst, error)
                print(f"| {lg} | {group} | {g} | {actual:.5f} | {sim:.5f} | {error:.4%} |")
    if worst > .01:
        raise ValueError("T611 mean differs by more than 1%")


def measure(data, estimates):
    for name, lines in data.items():
        for lg, pos, _, _, words in lines:
            for group in ("All", "Paragraph " + pos):
                g = words[0][0]
                if g in GLYPHS:
                    estimates[name][lg, group, g]["start"] += 1
    print("\n## Opening shares\n")
    print("| Section | Lines | Initial | Reading | Open / total | Open share | Null share | z |")
    print("|---|---|---|---|---:|---:|---:|---:|")
    results = defaultdict(list)
    for lg in "AB":
        for group in (*TESTED, "Paragraph first"):
            for g in GLYPHS:
                spans = []
                for name in ("ZL3b", "IT2a"):
                    c = estimates[name][lg, group, g]
                    n, k = c["total"], c["start"]
                    delta = k - c["mu"]
                    spans.append((Fraction(k, n), delta))
                    z = f"{float(delta)/sqrt(c['var']):+.2f}" if c["var"] else "—"
                    print(f"| {lg} | {group} | {g} | {name} | {k}/{n} | {k/n:.3%} | "
                          f"{float(c['mu']/n):.3%} | {z} |")
                if group in TESTED:
                    (a, d1), (b, d2) = spans
                    results[group, g].append((lg, b/a-1, d1*d2 > 0))

    print("\n## Fixed comparisons\n\n| Lines | Initial | Section | Change | Same direction | Pass |")
    print("|---|---|---|---:|---|---|")
    hits = []
    for (group, glyph), pairs in results.items():
        count = 0
        for lg, change, same in pairs:
            passed = same and abs(change) <= Fraction(1, 5)
            count += passed
            print(f"| {group} | {glyph} | {lg} | {float(change):+.2%} | {same} | {passed} |")
        hits.append(count)
    print("\n" + ("Replicated." if min(hits) == 2 else "Not replicated." if 0 in hits else "Partial."))


if __name__ == "__main__":
    repo = Path(sys.argv[1])
    old.vx.setup(repo, sys.argv[4])
    files = {name: repo / "voynich_20261028/data" / f"{name}-n.txt" for name in ("ZL3b", "IT2a")}
    data = {name: list(load(path)) for name, path in files.items()}
    estimates = {name: expected(lines) for name, lines in data.items()}
    print("# T632 · Opening shares in two transcriptions\n")
    check(data, estimates, repo, files["ZL3b"], "--mutate=drop" in sys.argv)
    measure(data, estimates)
