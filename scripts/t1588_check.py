"""T1588, after the counts: unit equality with T830's loader, controls under its convention, checks.csv.
Writes only booleans and call counts. Usage: t1588_check.py OUTDIR"""
import csv
import gzip
import json
import re
import sys
import types
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1588_gates as G
import t1588_load as L

sys.modules["numpy"] = types.ModuleType("numpy")  # only T830's loaders are called
import t830_turnkind as T

N = G.COPIES
OLD = L.ROOT / "results/t830"


def table(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def timm_by_file():
    """The Timm pool with texts in file-name order."""
    parts = {}
    for seed in json.loads((L.ROOT / "results/t795/texts.json").read_text())["seeds"]:
        words = re.findall(r"[a-z]+", gzip.open(L.ROOT / f"results/t795/texts/seed{seed}.txt.gz", "rt").read())
        parts[f"seed{seed}.txt.gz"] = L.turns(L.cut(words))
    return [t for name in sorted(parts) for t in parts[name]]


def pool_values(pool):
    return ([L.match(t[0], t[1]) for t in pool], [any(len(w) >= 4 for w in t[0]) for t in pool])


def sorted_control(label, pool, pattern, plant, n=167):
    rng = G.rng_for(label)
    null = G.Null(rng)
    matches, eligible = pool_values(pool)
    kinds = [pattern[i % len(pattern)] for i in range(n)]
    calls = 0
    for _ in range(N):
        picked = sorted(rng.sample(range(len(pool)), n))
        drawn = [matches[i] for i in picked]
        if plant:
            drawn = G.planted(rng, kinds, drawn, [eligible[i] for i in picked], "flip")
        sign, called = null.call(*G.tally(kinds, drawn))
        calls += called and (not plant or sign == 1)
    return calls


def tolerance(a, b):
    if a in (0, N) or b in (0, N):
        p = (a + b + 1) / (2 * N + 2)
        var = 2 * N * p * (1 - p)
    else:
        var = a * (N - a) / N + b * (N - b) / N
    return 4 * sqrt(var) + 0.5


def main(out):
    corpora = T.load(Path.home() / "Source/voynich-research")
    same, kinds_of = [], {}
    for reading in L.READINGS:
        ivtff = (L.DL / "ivtff" / L.READINGS[reading]).read_bytes()
        theirs = (Path.home() / f"Source/voynich-research/voynich_20261028/data/{reading}-n.txt").read_bytes()
        same.append([f"{reading}: dl/ivtff file equals T830's input", ivtff == theirs])
        _, F, flip, elig = T.unit_arrays(corpora[reading])
        rows = G.units(reading)[0]
        kinds_of[reading] = [r[0] for r in rows]
        same.append([f"{reading}: unit kinds equal", [r[0] == "flip" for r in rows] == flip])
        same.append([f"{reading}: unit matches equal", [r[1] for r in rows] == F])
        same.append([f"{reading}: plant eligibility equal", [r[2] for r in rows] == elig])
    books = {}
    for book, words in T.latin_pages(L.DL / "bible"):
        books.setdefault(book, []).append(words)
    their_latin = T.pool_units(list(books.values()))
    mine = L.latin_books("strip")
    latin = [t for b in list(mine)[:5] for t in L.turns(L.cut(mine[b]))]
    same.append(["Latin pool matches and eligibility equal", pool_values(latin) == their_latin])
    timm = timm_by_file()
    seqs = [T.pages_of(gzip.open(f, "rt").read().split())
            for f in sorted((L.ROOT / "results/t795/texts").glob("seed*.txt.gz"))]
    same.append(["Timm pool matches and eligibility equal", pool_values(timm) == T.pool_units(seqs)])
    G.write(out / "equal.csv", ["check", "equal"], same)

    code = {}
    for reading in L.READINGS:
        code[f"timm-{reading}"] = sorted_control(f"timm-{reading}", timm, kinds_of[reading], False)
    code["latin"] = sorted_control("latin", latin, ["flip", "spread"], False)
    code["latin-flip-plant"] = sorted_control("latin-flip-plant", latin, ["flip", "spread"], True)
    G.write(out / "controls_code.csv", ["control", "calls_of_1000"], code.items())

    checks = []

    def exact(name, old, new, deciding="yes"):
        checks.append([name, old, new, "exact", "pass" if str(old) == str(new) else "FAIL", deciding])

    def drawn(name, old, new, deciding="yes"):
        tol = tolerance(old, new)
        checks.append([name, old, new, f"{tol:.1f}", "pass" if abs(old - new) <= tol else "FAIL", deciding])

    def outcome(calls, bar, low):
        return "pass" if (calls <= bar if low else calls >= bar) else "FAIL"

    units = {r["reading"]: r for r in table(out / "units.csv")}
    for reading, flips, spreads in (("ZL3b", 92, 75), ("IT2a", 91, 75)):
        for key, old in (("flips", flips), ("spreads", spreads), ("units", flips + spreads),
                         ("quire_joins", 17), ("panel_pairs", 41)):
            exact(f"{reading} {key}", old, units[reading][key])
    mine_gates = {(r["reading"], r["gate"]): int(r["calls"])
                  for f in ("gates.csv", "gates_null.csv") for r in table(out / f)}
    old_gates = table(OLD / "gates.csv") + table(OLD / "gates_null.csv")
    for row in old_gates:
        key = (row["reading"], row["gate"])
        name, old, new = " ".join(key), int(row["calls"]), mine_gates[key]
        if row["gate"] == "swap":
            exact(name, old, new)
            continue
        drawn(f"{name} calls", old, new)
        if row["result"] != "info":
            low = row["gate"] == "scramble"
            exact(f"{name} outcome", row["result"], outcome(new, int(row["bar"]), low))
    nulls = table(OLD / "gates_null.csv")
    for label, pick in (("minimum", min), ("maximum", max)):
        drawn(f"random-label plants {label}", pick(int(r["calls"]) for r in nulls),
              pick(mine_gates[(r["reading"], r["gate"])] for r in nulls))
    first = {r["control"]: int(r["calls_of_1000"]) for r in table(out / "controls.csv")}
    for row in table(OLD / "controls.csv"):
        name, old, bar = row["control"], int(row["calls_of_1000"]), int(row["bar"])
        exact(f"{name} pool", row["pool_transitions"], len(timm if name.startswith("timm") else latin))
        drawn(f"{name} calls (code convention)", old, code[name])
        exact(f"{name} outcome", row["result"], outcome(code[name], bar, name != "latin-flip-plant"))
        drawn(f"{name} calls (plan convention)", old, first[name], "no")
    failed = [c[0] for c in checks if c[0].endswith("plant-spread outcome") and c[2] == "FAIL"]
    exact("call: gate fails, no Delta, undecided", "undecided", "undecided" if failed else "Delta due")
    G.write(out / "checks.csv", ["name", "T830", "recount", "tolerance", "pass", "deciding"], checks)

    beside = []
    G.SHARE = 0.20
    for reading in L.READINGS:
        rows = G.units(reading)[0]
        for side in ("flip", "spread"):
            calls = G.plant_gate(reading, [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], side, True)
            beside.append([reading, side, "0.20", calls])
    G.write(out / "power20.csv", ["reading", "side", "share", "calls_of_1000"], beside)
    bad = [c[0] for c in checks if c[4] != "pass" and c[5] == "yes"]
    print(f"deciding rows {sum(c[5] == 'yes' for c in checks)}, failed {bad}")
    print(f"not deciding {sum(c[5] == 'no' for c in checks)}, failed {[c[0] for c in checks if c[4] != 'pass' and c[5] == 'no']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
