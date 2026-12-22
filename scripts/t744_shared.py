"""Compare reader uncertainty at shared word boundaries."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from functools import lru_cache
from io import StringIO
from itertools import combinations
from math import comb, exp, fsum, isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t711_gaps as groups
import t727_joins as reader
import t728_gaps as offsets
import t735_lines as stats
from t727_joins import check, row, table

OUT = reader.ROOT / "t744"


@dataclass
class Line:
    key: tuple
    sec: str
    size: int
    common: tuple
    z: dict
    g: dict
    it: dict | None

    def margins(self):
        return len(self.common), sum(self.z[x] == "," for x in self.common), sum(self.g[x] == "," for x in self.common)


def parse(record, drawing):
    if not record or not record[0] or not all(record[0]) or drawing or "-" in record[1]:
        return None
    words, seps, _ = record
    atomic = offsets.map_words(words)
    letters, _ = offsets.flatten(atomic)
    joined = groups.joined(words, seps)
    check(tuple(x for w, _ in joined for x in w) == letters, "glyph sequence")
    marks = offsets.gaps(atomic, seps)
    check(sum(len(m) for w, m in joined) == sum(s == "," for s in seps[1:]), "comma chain")
    return letters, marks


def load(repo, dl):
    reader.lines.gc.shares.old.vx.setup(repo, dl)
    readers = {}
    for name in reader.lines.READINGS:
        gc = name == "GC2a"
        path = dl / "ivtff/GC2a-n.txt" if gc else repo / f"voynich_20261028/data/{name}-n.txt"
        raw = reader.ref.stream(path, reader.lines.gc.mapping.tables()["GC"] if gc else None)
        _, loci = reader.iv.read(path)
        drawings = {(r["page"], r["num"]) for r in loci if "<->" in r["raw"] or "<~>" in r["raw"]}
        count = sum(s.count(",") for _, s, _ in raw.values())
        check(count == {"ZL3b": 2460, "GC2a": 2242, "IT2a": 0}[name], "separator inventory "+name)
        readers[name] = {k: (parse(v, k in drawings), v[2]) for k, v in raw.items()}
    data, audit = [], Counter()
    for key, (zl, sec) in readers["ZL3b"].items():
        audit["Frame"] += 1
        gc = readers["GC2a"].get(key, (None,))[0]
        if not zl or not gc or zl[0] != gc[0]:
            continue
        audit["Identical"] += 1
        common = tuple(sorted(zl[1].keys() & gc[1].keys()))
        if not common:
            continue
        audit["Shared"] += 1
        line = Line(key, sec, len(zl[0]), common, zl[1], gc[1], None)
        if min(line.margins()) == 0:
            continue
        audit["Qualified"] += 1
        third = readers["IT2a"].get(key, (None,))[0]
        if third and third[0] == zl[0]:
            line.it = third[1]
        data.append(line)
    return data, audit


@lru_cache(maxsize=None)
def law(n, z, g):
    return [(k, comb(z, k)*comb(n-z, g-k)) for k in range(max(0, z+g-n), min(z, g)+1)]


def tilt(margins, beta):
    weights = law(*margins)
    top = weights[-1][0]
    probs = [(k, w*exp(beta*(k-top))) for k, w in weights]
    norm = fsum(p for k, p in probs)
    return [(k, p/norm) for k, p in probs]


def expectation(m):
    n, z, g = m
    return z*g/n


def fit(margins):
    counts = Counter(margins)
    target = 1.3*fsum(map(expectation, margins))
    maximum = sum(min(z, g) for n, z, g in margins)
    if maximum < target:
        return None
    lo, hi = 0., 60.
    for _ in range(60):
        mid = (lo+hi)/2
        value = fsum(n*k*p for m, n in counts.items() for k, p in tilt(m, mid))
        if value < target:
            lo = mid
        else:
            hi = mid
    check(isclose(value, target, abs_tol=1e-10), "plant calibration")
    return mid


def bootstrap(lines, hits):
    pages = defaultdict(lambda: [0, 0.])
    for line, k in zip(lines, hits, strict=True):
        p = pages[line.key[0]]
        p[0] += k
        p[1] += expectation(line.margins())
    values = list(pages.values())
    n = len(pages)
    rng = Random(744)
    idx = np.array([rng.choices(range(n), k=n) for _ in range(2000)])
    draws = np.asarray(values)[idx].sum(axis=1)
    check(np.allclose(draws[0], [sum(values[i][j] for i in idx[0]) for j in range(2)]), "page weights")
    return sum(hits)/fsum(p[1] for p in values), *np.percentile(draws[:, 0]/draws[:, 1], [2.5, 97.5])


def gate(lines, audit):
    print("# T744 · Gate from line margins")
    table("Selection", "Frame Identical Shared Qualified")
    row(*(audit[k] for k in ("Frame", "Identical", "Shared", "Qualified")))
    margins = [line.margins() for line in lines]
    mu = fsum(map(expectation, margins))
    beta = fit(margins)
    table("Plant", "Expected Target Maximum Beta")
    row(f"{mu:.6f}", f"{mu*1.3:.6f}", sum(min(z, g) for n, z, g in margins),
        "infeasible" if beta is None else f"{beta:.6f}")
    if beta is None:
        return False
    table("Synthetic overlaps", "Trial Planted Ratio Low High Hit")
    rng = Random(1744)
    laws = [list(zip(*tilt(m, beta))) for m in margins]
    detected = 0
    for trial in range(20):
        hits = [rng.choices(values, weights=probs)[0] for values, probs in laws]
        sample = bootstrap(lines, hits)
        passed = sample[1] > 1
        detected += int(passed)
        row(trial+1, sum(hits), *reader.fmt(sample), "yes" if passed else "no")
    print(f"\nDetected {detected}/20. Required 16/20. Gate {'passed' if detected >= 16 else 'failed'}.")
    return detected >= 16


def outcome(cuts, site, left, right, reference):
    join = site not in cuts
    return join, join or any(left < p < right and p not in reference for p in cuts)


def call(passed, ci):
    if not passed:
        return "untestable"
    if ci[1] > 1:
        return "same gap"
    return "line only" if ci[2] >= 1 else "mixed"


def fixture(fault):
    rec = (("ch", "y", "dar"), ("", ",", "."), "A")
    check(parse(rec, False)[1] == {1: ",", 2: "."} and parse(rec, True) is None
          and parse(((None,), ("",), "A"), False) is None, "atomic offsets")
    check(outcome({2: ".", 4: "."}, 2, 0, 5, {2}) == (False, True)
          and outcome({}, 2, 0, 5, {2}) == (True, True)
          and outcome({2: ".", 5: "."}, 2, 0, 5, {2}) == (False, False), "local division")
    options = list(combinations(range(5), 2))
    exact = Counter(len(set(a) & set(b)) for a in options for b in options)
    for k, p in tilt((5, 2, 2), int(fault == "mass")):
        check(isclose(p, exact[k]/100), "enumeration")
    check(fit([(5, 2, 2)]) > 0 and fit([(1, 1, 1)]) is None, "plant feasibility")
    z = {1: ",", 2: "."}
    toy = [Line((page, j), "A", 3, (1, 2), z, z, {}) for j, page in enumerate("ppq")]
    check(np.allclose(bootstrap(toy, [0, 0, 0 if fault == "page" else 1]), (2/3, 0, 2)), "page check")
    ci = (1.1, 1.01 if fault == "tie" else 1, 1.5)
    check(call(True, ci) == "line only" and call(False, ci) == "untestable"
          and call(True, (2, 1.1, 3)) == "same gap" and call(True, (.7, .5, .9)) == "mixed", "call boundary")


def simulate(lines):
    rnd = Random(744)
    null = np.zeros((len(lines), 10000), dtype=int)
    for i, line in enumerate(lines):
        n, z, g = line.margins()
        positions = range(n)
        for j in range(null.shape[1]):
            left = set(rnd.sample(positions, z))
            null[i, j] = len(left.intersection(rnd.sample(positions, g)))
    return null


def compare(lines, draws):
    hits = []
    var = expected = 0.
    gc = 0
    for line in lines:
        n, z, g = line.margins()
        both = sum(line.z[x] == line.g[x] == "," for x in line.common)
        check(both == len({x for x in line.z if line.z[x] == ","} &
                          {x for x in line.g if line.g[x] == ","}), "joint count")
        hits.append(both)
        gc += g
        expected += z*g/n
        if n > 1:
            var += g*z*(n-z)*(n-g)/(n*n*(n-1))
    sim = draws.sum(axis=0)
    check(abs(sim.mean()-expected) <= 6*sqrt(var/len(sim))+1e-10, "exchange mean")
    ci = bootstrap(lines, hits)
    p = (1+np.count_nonzero(sim >= sum(hits)))/(len(sim)+1)
    return ci, [len(lines), len({r.key[0] for r in lines}), sum(len(r.common) for r in lines),
                gc, sum(hits), f"{sum(hits)/gc:.6f}", f"{expected/gc:.6f}", f"{expected:.6f}",
                f"{sim.mean():.6f}", f"{p:.6f}", *map(stats.fmt, ci)]


def it_table(lines, group, kind):
    pages = defaultdict(list)
    used = 0
    for line in lines:
        if line.it is None:
            continue
        bounds = (0, *line.common, line.size)
        exposed, plain = [], []
        for i, p in enumerate(line.common, 1):
            z, g = line.z[p] == ",", line.g[p] == ","
            selected = {"ZL": z, "GC": g, "Both": z and g}[group]
            if not selected and (z or g):
                continue
            cuts = {"ZL": line.z.keys(), "GC": line.g.keys(), "Both": line.z.keys() | line.g.keys()}[group]
            changed = outcome(line.it, p, bounds[i-1], bounds[i+1], cuts)[kind]
            (exposed if selected else plain).append(changed)
        if exposed and plain:
            used += 1
            pages[line.key[0]].append((sum(exposed), len(exposed)-sum(exposed), sum(plain), len(plain)-sum(plain)))
    if not pages:
        return [0, 0]+["—"]*10
    cells = [tuple(map(sum, zip(*v))) for v in pages.values()]
    contributions = np.array([(a*d/sum(t), b*c/sum(t)) for t in cells for a, b, c, d in [t]])
    n = len(cells)
    rng = Random(744)
    draws = [rng.choices(range(n), k=n) for _ in range(2000)]
    sums = contributions[draws].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        estimates = sums[:, 0]/sums[:, 1]
    valid = np.sort(estimates[~np.isnan(estimates)])
    bounds = [stats.percentile(valid, p) if len(valid) else np.nan for p in (.025, .975)]
    ratio = groups.gaps.mh(cells) if contributions.sum() else np.nan
    return [used, n, *stats.shares(cells)[:6], *stats.show((ratio, *bounds, 2000-len(valid)))]


def report(lines, passed):
    draws = simulate(lines)
    outcomes, comparisons = [], []
    for equal in (False, True):
        for sec in ("All", "A", "B"):
            mode = "Identical" if equal else "Shared"
            take = [i for i, v in enumerate(lines) if (not equal or v.z.keys() == v.g.keys())
                    and (sec == "All" or v.sec == sec)]
            subset = [lines[i] for i in take]
            ci, rowdata = compare(subset, draws[take])
            outcomes.append((mode, sec, *rowdata))
            if not equal and sec == "All":
                decision = call(passed, ci)
            available = sum(line.it is not None for line in subset)
            for label in ("ZL", "GC", "Both"):
                for j, kind in enumerate(("Join", "Local")):
                    comparisons.append((mode, sec, label, kind, available, *it_table(subset, label, j)))
    print("# T744 · Reader agreement at individual gaps")
    print(f"\nDecision — {decision}.", "Gate passed." if passed else "Gate failed. Every estimate is descriptive.")
    table("Overlap", "Mode Section Lines Pages Gaps GC Both Share Expected-share Expected Simulated Upper-p Ratio Low High")
    for record in outcomes:
        row(*record)
    table("IT2a", "Mode Section Reader Change Available Used Pages Changed Marked Rate Reference-changed Unmarked Reference-rate MH Low High Empty")
    for record in comparisons:
        row(*record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fixture", "gate", "score"))
    parser.add_argument("--mutate", choices=("mass", "page", "tie", "gate"))
    args = parser.parse_args(ARGS)
    fixture(args.mutate)
    if args.mode != "fixture":
        lines, counts = load(Path(sys.argv[1]), Path(sys.argv[4]))
        with redirect_stdout(StringIO()) as output:
            passed = gate(lines, counts)
        if args.mode == "gate":
            print(output.getvalue(), end="")
        else:
            check((OUT / "gate.md").read_text() == output.getvalue()+("!" if args.mutate == "gate" else ""),
                  "gate changed")
            report(lines, passed)
