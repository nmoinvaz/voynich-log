"""Compare T806's published numbers with the recount.

usage: python3.14 -I -B t1276_check.py OUT_DIR

Reads score.json, steps.json and gate.json in OUT_DIR and writes checks.csv and unstated.csv there.
"""
import csv
import json
import math
import sys
from pathlib import Path

README, SCORE = "results/t806/README.md", "results/t806/score.json"
SCORED = {  # arm: (README line, pairs, E1, pE1, E2, pE2, E3, D, pD, L, pL)
    "B ZL": (13, 12815, ".095", ".001", ".009", ".18", "-.012", ".097", ".001", "-.017", ".85"),
    "B IT2a": (14, 12540, ".096", ".001", ".008", ".19", "-.004", ".093", ".001", ".019", ".13"),
    "A ZL": (15, 4261, ".078", ".001", ".001", ".49", ".023", ".066", ".001", ".038", ".08"),
    "A IT2a": (16, 3997, ".058", ".001", "-.025", ".93", "-.009", ".075", ".004", ".008", ".38"),
}
PLACEBO = {  # arm: (E1, pE1, pD, L)
    "placebo ZL": (".011", ".12", ".52", "-.024"),
    "placebo IT2a": (".012", ".09", ".55", "-.050"),
}
LAGS = {"B ZL": (10455, 8287), "B IT2a": (10182, 8027), "A ZL": (3028, 2107), "A IT2a": (2767, 1844)}
CALLS = {  # arm: (README line, ZL, IT2a, floor, bar)
    "match-half": (24, 183, 183, True, 160),
    "match": (25, 188, 177, True, 150),
    "nothing": (26, 5, 10, False, 20),
    "drift": (27, 1, 0, False, 20),
    "line": (28, 0, 0, False, 20),
    "shorten": (29, 9, 10, False, 20),
    "split": (30, 9, 5, False, 20),
}


def half_digit(text):
    return .5 * 10 ** -len(text.split(".")[1])


def value_check(printed, got, stat, field, n):
    """(recount, tolerance, pass) for one draw-based value."""
    if field == "p":
        se = math.sqrt(got[stat]["p"] * (1 - got[stat]["p"]) / n)
    else:
        se = got[stat]["null_sd"] / math.sqrt(n)
    tol = 3 * se + half_digit(printed)
    return got[stat][field], tol, abs(got[stat][field] - float(printed)) <= tol


def scored_rows(score):
    for arm, (line, pairs, *v) in SCORED.items():
        got, b = score[arm], arm.startswith("B")
        e1, pe1, e2, pe2, e3, d, pd, ell, pl = v
        at = f"{README}:{line}"
        yield f"{arm} pairs 1 apart", pairs, got["pairs"][0], 0, got["pairs"][0] == pairs, True, at
        for stat, field, printed, decides in (
                ("E1", "value", e1, b), ("E1", "p", pe1, b), ("E2", "value", e2, b), ("E2", "p", pe2, b),
                ("E3", "value", e3, False), ("D", "value", d, True), ("D", "p", pd, True),
                ("L", "value", ell, False), ("L", "p", pl, b)):
            yield (f"{arm} {stat}{' p' if field == 'p' else ''}", printed,
                   *value_check(printed, got, stat, field, got["draws"]), decides, at)
    for arm, (e1, pe1, pd, ell) in PLACEBO.items():
        got = score[arm]
        for stat, field, printed, decides, line in (
                ("E1", "value", e1, False, 38), ("E1", "p", pe1, True, 32), ("D", "p", pd, True, 32),
                ("L", "value", ell, False, 37)):
            yield (f"{arm} {stat}{' p' if field == 'p' else ''}", printed,
                   *value_check(printed, got, stat, field, got["draws"]), decides, f"{README}:{line}")
    yield (f"placebo IT2a E2 p", ".02",
           *value_check(".02", score["placebo IT2a"], "E2", "p", 999), False, f"{README}:38")
    d = score["doubtful ZL"]
    yield "B ZL doubtful spaces", 1634, d["commas"], 0, d["commas"] == 1634, False, f"{README}:36"
    share = 100 * d["share"]
    yield "B ZL doubtful share %", "8.0", share, .05, abs(share - 8) <= .05, False, f"{README}:36"
    for arm, lags in LAGS.items():
        for k, pairs in zip((2, 3), lags):
            got = score[arm]["pairs"][k - 1]
            yield f"{arm} pairs {k} apart", pairs, got, 0, got == pairs, False, SCORE


def gate_rows(gate):
    runs = gate["runs"]
    for label, (line, zl, it, floor, bar) in CALLS.items():
        for name, printed in (("ZL", zl), ("IT2a", it)):
            arm = gate[name][label]
            judged = arm["judged"]
            mine = arm["calls"][judged]
            q = (mine + 1) / (runs + 2)
            tol = 3 * math.sqrt(runs * q * (1 - q))
            at = f"{README}:{line}"
            yield f"gate {name} {label} {judged} calls", printed, mine, tol, abs(mine - printed) <= tol, False, at
            within = mine >= bar if floor else mine <= bar
            yield (f"gate {name} {label} within bar", f"{'>=' if floor else '<='}{bar}", mine, 0, within,
                   False, at)
    for name, e1, shorten in (("ZL", ".064", "-.036"), ("IT2a", ".075", "-.024")):
        for label, stat, printed, line in (("split", "E1", e1, 36), ("shorten", "L", shorten, 37)):
            arm = gate[name][label]
            tol = 3 * arm["sd"][stat] / math.sqrt(runs) + half_digit(printed)
            yield (f"gate {name} {label} mean {stat}", printed, arm["mean"][stat], tol,
                   abs(arm["mean"][stat] - float(printed)) <= tol, False, f"{README}:{line}")
        arm = gate[name]["split"]
        mine = arm["calls"]["D"]
        q = (mine + 1) / (runs + 2)
        tol = 3 * math.sqrt(runs * q * (1 - q))
        yield f"gate {name} split D calls", 200, mine, tol, abs(mine - 200) <= tol, False, f"{README}:36"


def fmt(x):
    return f"{x:.5f}" if isinstance(x, float) else x


def effect(steps, name):
    """What one convention alone changes against my first pass."""
    first, alone = steps["first"], steps[name]
    out = []
    for arm in SCORED:
        for stat in ("E1", "E2", "D", "L"):
            a, b = first[arm][stat]["value"], alone[arm][stat]["value"]
            if abs(a - b) >= .0005:
                out.append(f"{arm} {stat} {a:.4f} to {b:.4f}")
        a, b = first[arm]["L"]["p"], alone[arm]["L"]["p"]
        if abs(a - b) >= .005:
            out.append(f"{arm} L p {a:.3f} to {b:.3f}")
        a, b = first[arm]["pairs"], alone[arm]["pairs"]
        if a != b:
            out.append(f"{arm} pairs 3 apart {a[2]} to {b[2]}")
    return "; ".join(out) or "no scored value moves by .0005"


def unstated(steps):
    yield ("Exchange cells: page x first glyph x line opens a paragraph", "page x first glyph",
           "scripts/t806_tie.py:80; issue #409", effect(steps, "para"))
    yield ("Pairs two or three apart never straddle a drawing gap", "they may",
           "scripts/t806_tie.py:88; issue #409", effect(steps, "nogap"))
    yield ("V comes from the observed arrangement and also divides every draw", "each draw's own V",
           "scripts/t806_tie.py:136", effect(steps, "obsv"))
    yield ("Position means pool one language's pages (plan.md:16 says the file)", "same as T806",
           "scripts/t806_tie.py:96", "none against my first pass")
    yield ("Gate: one set of 999 exchanges serves every run of an arm",
           "same for plants that only permute in cells; own draws (199) for shorten and split",
           "scripts/t806_tie.py:281", "gate only")
    yield ("Gate: weight from 14 bisections of 40 plants, null mean from the first 200 draws",
           "not guessed", "scripts/t806_tie.py:188, 203", "gate only; recount uses all 999 draws")
    yield ("Gate: matching plant adds adjacent normals along the running word index", "not guessed",
           "scripts/t806_tie.py:155", "gate only")
    yield ("Gate: split cuts every word of 2+ units after one exchange, ineligible ones too",
           "not guessed", "scripts/t806_tie.py:215", "gate only")


def write(path, header, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(out):
    load = lambda name: json.loads((out / f"{name}.json").read_text())
    score, steps, gate = load("score"), load("steps"), load("gate")
    first = {row[0]: row for row in scored_rows(steps["first"])}
    rows = []
    for name, printed, mine, tol, ok, decides, source in [*scored_rows(score), *gate_rows(gate)]:
        old = first.get(name)
        rows.append((name, printed, fmt(mine), fmt(tol), "yes" if ok else "NO", "yes" if decides else "no", source,
                     fmt(old[2]) if old else "", ("yes" if old[4] else "NO") if old else ""))
    write(out / "checks.csv",
          ("name", "T806", "recount", "tolerance", "pass", "deciding", "source", "first_pass", "first_pass_ok"),
          rows)
    write(out / "unstated.csv", ("step", "my_first_pass", "source", "effect_alone"), unstated(steps))
    for label, column in (("recount", 4), ("first pass", 8)):
        for decides in ("yes", "no"):
            tested = [r for r in rows if r[5] == decides and r[column]]
            failed = [r[0] for r in tested if r[column] == "NO"]
            print(f"{label}, deciding={decides}: {len(tested) - len(failed)} of {len(tested)} pass", failed)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
