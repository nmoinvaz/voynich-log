"""T1712: do the run-length twins lean together against a null that keeps each twin's own page lean?

Method: results/t1712/plan.md. Cells, z, statistic and plants are T1696's, imported unedited.

Usage: t1712.py check | calibration|forecast|control|score|size FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from operator import itemgetter, mul
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402
import t1696  # noqa: E402

SHA = {
    "scripts/t1696.py": "2fd19feb3fc109669358e652b5eaddcf0c568fed9a869760475a0dad35207f9a",
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "results/t1696/cells_IT2a.json": "b312c4b86561a5e6b1deeb76903d2698ff6aff4a5fc42fe3e51dc86f9a8e6c73",
    "results/t1696/cells_GC2a.json": "f40126e1512aacefe1f2b5ac54040b1fa337f187412c6f756e466697d959a695",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}
NULL_SEED, CALIBRATION_SEED, FORECAST_SEED, CONTROL_SEED, SIZE_SEED = 1712, 17121, 17122, 17123, 17124
SD, ALPHA, BETA = 0.6, 0.01, 0.05
DRAWS, NEED_DRAWS, MOST_FALSE = 20, 18, 1
COPIES, NEED_COPIES = 1000, 970


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def setup():
    for name in SHA:
        checked(name)
    t1696.setup()


def blocks(design, extra=lambda cell: ()):
    """Cell ids of one twin in one Currier language (and `extra`), in a fixed order."""
    out = {}
    for i, c in enumerate(design["cells"]):
        out.setdefault((*c["pair"], c["language"], *extra(c)), []).append(i)
    return [out[k] for k in sorted(out)]


class Null:
    """The same permutations of z among the cells of each block, applied to any manuscript."""

    def __init__(self, design, grouped, moved_blocks):
        self.units = grouped["all"]
        positions = [i for ids in self.units for i in ids]
        self.slices, start = [], 0
        for ids in self.units:
            self.slices.append((start, start + len(ids)))
            start += len(ids)
        self.count = t1696.products(self.units)
        rng = random.Random(NULL_SEED)
        source = list(range(len(design["cells"])))
        self.identity = itemgetter(*positions)
        self.getters = []
        for _ in range(t1663.PERMS):
            for ids in moved_blocks:
                moved = ids[:]
                rng.shuffle(moved)
                for i, j in zip(ids, moved):
                    source[i] = j
            self.getters.append(itemgetter(*[source[i] for i in positions]))

    def values(self, z):
        """Sorted mean products of all pooled twin pairs, one per permutation."""
        squares = [x * x for x in z]
        out = []
        for get in self.getters:
            v = get(z)
            total = 0.0
            for a, b in self.slices:
                s = sum(v[a:b])
                total += s * s
            out.append((total - sum(get(squares))) / 2 / self.count)
        out.sort()
        return out

    def group_values(self, grouped, z):
        """group -> sorted mean products, for groups made of whole units of `all`."""
        where = {tuple(ids): k for k, ids in enumerate(self.units)}
        members = {name: [where[tuple(ids)] for ids in units] for name, units in grouped.items()}
        counts = {name: t1696.products(units) for name, units in grouped.items()}
        squares = [x * x for x in z]
        out = {name: [] for name in grouped}
        for get in self.getters:
            v, q = get(z), get(squares)
            cross = [(sum(v[a:b]) ** 2 - sum(q[a:b])) / 2 for a, b in self.slices]
            for name, ks in members.items():
                out[name].append(sum(map(cross.__getitem__, ks)) / counts[name])
        for values in out.values():
            values.sort()
        return out

    def at_identity(self, z):
        v = self.identity(z)
        return (sum(sum(v[a:b]) ** 2 for a, b in self.slices) - sum(map(mul, v, v))) / 2 / self.count


def observed_of(design, grouped, a_counts):
    return {k: v[0] for k, v in t1696.statistics(design, grouped, a_counts).items()}


def arm(design, seed, copies, leans):
    """Pooled statistic and p of `copies` made-up manuscripts, each against its own permutations."""
    grouped = t1696.groups(design)
    one = {"all": grouped["all"]}
    null = Null(design, grouped, blocks(design))
    rng = random.Random(seed)
    rows = []
    for _ in range(copies):
        counts = t1696.planted(design, rng, leans(design, rng, SD))
        value = observed_of(design, one, counts)["all"]
        if abs(null.at_identity(t1696.z_scores(design, counts)) - value) > 1e-9:
            raise ValueError("the fast statistic differs from T1696's")
        rows.append((value, t1696.judge(value, null.values(t1696.z_scores(design, counts)))["p"]))
    return rows


def committed_design(dl, name):
    return t1696.committed_design(dl, name, ROOT / "results" / "t1696")


def require(out, kind, name):
    """A phase of `name` runs only when IT2a and `name` passed the gate before it."""
    for gate in sorted({"IT2a", name}):
        if not t1663.load_json(out, f"{kind}_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: {kind} failed, so this phase of {name} is not run")


def record(rows):
    return {**t1696.summary(rows), "draws": [{"value": v, "p": p} for v, p in rows]}


def run_calibration(dl, name, out):
    rows = record(arm(committed_design(dl, name), CALIBRATION_SEED, DRAWS, t1696.independent_leans))
    t1696.dump(out, f"calibration_{name}.json",
               {**rows, "most": MOST_FALSE, "pass": rows["below_alpha"] <= MOST_FALSE})


def run_forecast(dl, name, out):
    require(out, "calibration", name)
    rows = t1696.summary(arm(committed_design(dl, name), FORECAST_SEED, COPIES, t1696.coin_leans))
    t1696.dump(out, f"forecast_{name}.json",
               {**rows, "need": NEED_COPIES, "pass": rows["below_alpha"] >= NEED_COPIES})


def run_control(dl, name, out):
    require(out, "forecast", name)
    rows = record(arm(committed_design(dl, name), CONTROL_SEED, DRAWS, t1696.coin_leans))
    t1696.dump(out, f"control_{name}.json",
               {**rows, "need": NEED_DRAWS, "pass": rows["below_alpha"] >= NEED_DRAWS})


def run_size(dl, name, out):
    rows = t1696.summary(arm(committed_design(dl, name), SIZE_SEED, COPIES, t1696.independent_leans))
    t1696.dump(out, f"size_{name}.json", rows)


def section_design(dl, name):
    """T1696's cells with T1679's section-and-hand strata."""
    words = t1679.used(t1679.twin_lists(name))
    units = [(cls, k) for cls in t1696.CLASSES for k in range(len(words[cls]))]
    pages = t1663.read_pages(dl, name)
    index = t1679.twin_index(t1679.twin_lists(name))
    stream = [(page, (cls, key[-2]), key, label)
              for page, cls, key, label in t1663.tokens(pages, index, True)]
    design = t1696.build(pages, stream, units)
    design["words"] = words
    return design


def judged(design, moved_blocks):
    grouped = t1696.groups(design)
    null = Null(design, grouped, moved_blocks).group_values(grouped, t1696.z_scores(design, design["observed"]))
    observed = observed_of(design, grouped, design["observed"])
    return {k: t1696.judge(observed[k], null[k]) for k in grouped}


def run_score(dl, name, out):
    require(out, "control", name)
    design = committed_design(dl, name)
    result = judged(design, blocks(design))
    stored = json.loads((ROOT / "results" / "t1696" / f"score_{name}.json").read_text(encoding="utf-8"))
    for k, row in result.items():
        if abs(row["observed"] - stored["groups"][k]["observed"]) > 1e-12:
            raise ValueError(f"{k}: the observed value differs from T1696's")
    fields = {page: f for page, f, _ in t1663.read_pages(dl, name)}
    in_products = {i for ids in t1696.groups(design)["all"] for i in ids}
    paired = [[i for i in ids if i in in_products] for ids in blocks(design)]
    by_section = blocks(design, lambda c: (fields[c["page"]].get("I", "?"), fields[c["page"]].get("H", "?")))
    strict = section_design(dl, name)
    p = result["all"]["p"]
    t1696.dump(out, f"score_{name}.json", {
        "groups": result,
        "verdict": "supported" if p < ALPHA else "refuted" if p > BETA else "mixed",
        "not_deciding": {
            "section_hand_strata": judged(strict, blocks(strict)),
            "permuted_within_section_hand": judged(design, by_section),
            "permuted_within_paired_cells": judged(design, [ids for ids in paired if ids])}})


def check():
    t1696.check()
    units = [("e", 0), ("e", 1), ("e", 2), ("i", 0), ("i", 1)]
    pages = [(str(p), {"L": "AB"[p % 2]}, []) for p in range(40)]
    stream = [(p, (cls, k), ("AB"[p % 2], cls, k, 0), int(t < 6))
              for cls, k in units for p in range(40) for t in range(12)]
    design = t1696.build(pages, stream, units)
    grouped = t1696.groups(design)
    moved = blocks(design)
    assert len(moved) == 10 and all(len(ids) == 20 for ids in moved)
    null = Null(design, grouped, moved)
    rng = random.Random(5)
    counts = t1696.planted(design, rng, t1696.coin_leans(design, rng, 1.0))
    z = t1696.z_scores(design, counts)
    assert abs(null.at_identity(z) - observed_of(design, grouped, counts)["all"]) < 1e-9
    home = {i: n for n, ids in enumerate(moved) for i in ids}
    positions = [i for ids in grouped["all"] for i in ids]
    labels = list(range(len(design["cells"])))
    for get in null.getters[:50]:
        taken = get(labels)
        assert sorted(taken) == sorted(positions)
        assert all(home[i] == home[j] for i, j in zip(positions, taken))
    values = null.values(z)
    split = null.group_values(grouped, z)
    assert all(abs(a - b) < 1e-9 for a, b in zip(values, split["all"]))
    assert sorted(split) == sorted(grouped) and len(split["class i"]) == t1663.PERMS
    shared = t1696.judge(observed_of(design, grouped, counts)["all"], values)
    assert shared["p"] < ALPHA, shared
    apart = []
    for _ in range(20):
        counts = t1696.planted(design, rng, t1696.independent_leans(design, rng, 1.0))
        value = observed_of(design, grouped, counts)["all"]
        apart.append(t1696.judge(value, null.values(t1696.z_scores(design, counts)))["p"])
    assert sum(p < ALPHA for p in apart) <= 2 and sum(p > 0.2 for p in apart) >= 10, apart
    print("t1712 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1712"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    setup()
    {"calibration": run_calibration, "forecast": run_forecast, "control": run_control,
     "score": run_score, "size": run_size}[phase](dl, name, out)


if __name__ == "__main__":
    main()
