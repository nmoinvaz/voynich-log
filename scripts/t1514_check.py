"""Compare T685's printed values with the recount (T1514). Writes checks.csv and unstated.csv."""
import csv
import sys
from decimal import Decimal
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1514_recount as recount

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "results/t685"
OUT = ROOT / "results/t1514"
ROUNDING_SLACK = Decimal("1e-12")


def table_rows(path):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("|"):
            yield f"{path.relative_to(ROOT)}:{number}", [v.strip() for v in line.strip("|").split("|")]


def number(text):
    return Decimal(text.replace(",", "").replace("%", "").replace("*", ""))


def close(target, mine):
    """Within half a unit of the target's last printed digit."""
    t = number(target)
    half = Decimal(1).scaleb(t.as_tuple().exponent) / 2
    value = Decimal(mine) * (100 if "%" in target else 1)
    return abs(value - t) <= half + half * ROUNDING_SLACK


def count_tolerance(target, mine, draws=20):
    a, b = target / draws, mine / draws
    if a in (0, 1) or b in (0, 1):
        a = b = (target + mine + 1) / (2 * draws + 2)
    return draws * 4 * sqrt(a * (1 - a) / draws + b * (1 - b) / draws) + 0.5


def cells(result):
    return {(r, c["hand"], c["glyph"]): c
            for r, o in result["readings"].items() for c in o["cells"]}


class Checks:
    def __init__(self, code, blind):
        self.runs = code, blind
        self.cells = cells(code), cells(blind)
        self.rows = []

    def add(self, name, source, target, get, kind="exact", deciding=True):
        """get(result, cells) returns this run's value, or None where it has none."""
        values, passes, tolerance = [], [], "half last digit"
        for result, found in zip(self.runs, self.cells):
            mine = get(result, found)
            if target in ("—", "") or mine is None:
                ok = mine is None and target in ("—", "")
                tolerance = "equal"
            elif kind == "count":
                tol = count_tolerance(int(target), mine)
                ok = abs(mine - int(target)) <= tol
                tolerance = f"{tol:.2f}"
            elif kind == "equal":
                ok, tolerance = str(mine) == target, "equal"
            elif kind == "below":
                ok, tolerance = mine < float(target), "bound"
            else:
                ok = close(target, mine)
            values.append("—" if mine is None else mine)
            passes.append("yes" if ok else "no")
        self.rows.append([name, source, "yes" if deciding else "no", target,
                          values[0], tolerance, passes[0], values[1], passes[1]])


def of(key, field):
    return lambda result, found: found[key].get(field)


def hand_table(checks):
    for source, f in table_rows(REPORTS / "tables.md"):
        if f[0] not in recount.READINGS:
            continue
        key = tuple(f[:3])
        if len(f) == 12:
            fields = ["later", "opens", "tokens", "share", "mean", "expected_share", "z", "p"]
            for field, target in zip(fields, f[3:11]):
                checks.add(f"tables {' '.join(key)} {field}", source, target, of(key, field))
            checks.add(f"tables {' '.join(key)} testable", source, f[11],
                       lambda r, c, k=key: "yes" if c[k]["testable"] else "no", "equal")
        else:
            reading, glyph = f[:2]

            def listed(result, found, hits, reading=reading, glyph=glyph):
                return ", ".join(h for h in recount.HANDS
                                 if found[reading, h, glyph]["testable"]
                                 and (not hits or found[reading, h, glyph]["p"] < 0.01)) or "—"

            for label, target, hits in (("testable", f[2], False), ("at .01", f[3], True)):
                checks.add(f"verdict {reading} {glyph} {label}", source, target,
                           lambda r, c, h=hits, g=listed: g(r, c, h), "equal")
            checks.add(f"verdict {reading} {glyph}", source, f[4],
                       lambda r, c, a=reading, g=glyph: r["readings"][a]["verdicts"][g], "equal")


def gate_tables(checks):
    path = REPORTS / "gate.md"
    for source, f in table_rows(path):
        if f[0] in recount.GLYPHS:
            g = f[0]
            for field, target in zip(["tokens", "opens", "mean", "delta"], f[1:]):
                checks.add(f"pooled {g} {field}", source, target,
                           lambda r, c, g=g, k=field: r["pooled"][g][k])
        elif f[0] in recount.READINGS and len(f) == 14:
            key = tuple(f[:3])
            name = f"gate {' '.join(key)}"
            checks.add(f"{name} lines", source, f[3], of(key, "later"))
            checks.add(f"{name} tokens", source, f[4], of(key, "tokens"))
            for field, target in zip(["mean", "sd", "shift"], f[5:8]):
                checks.add(f"{name} {field}", source, target, of(key, field))
            for field, target in zip(["completed", "detected", "false"], f[8:11]):
                checks.add(f"{name} {field}", source, target, of(key, field), "count")
            for field, target in zip(["exact_false", "exact_detection"], f[11:13]):
                checks.add(f"{name} {field}", source, target, of(key, field))
            checks.add(f"{name} outcome", source, f[13],
                       lambda r, c, k=key: "testable" if c[k]["testable"] else "untestable", "equal")
    for number_, line in enumerate(path.read_text().splitlines(), 1):
        if " excludes " in line:
            words = line.split()
            checks.add(f"excluded {words[0]}", f"results/t685/gate.md:{number_}", words[2],
                       lambda r, c, a=words[0]: r["readings"][a]["excluded_later_lines"])


def trial_table(checks):
    for source, f in table_rows(REPORTS / "gate.md"):
        if f[0] in recount.READINGS and len(f) == 8:
            key, i = tuple(f[:3]), int(f[3]) - 1
            for j, label in enumerate(["base", "base-p", "planted", "planted-p"]):
                checks.add(f"trial {' '.join(key)} {f[3]} {label}", source, f[4 + j],
                           lambda r, c, k=key, i=i, j=j: c[k]["trials"][i][j], deciding=False)


def readme_tables(checks):
    for source, f in table_rows(REPORTS / "README.md"):
        if len(f) == 5 and f[0] in recount.HANDS:
            hand = f[0]
            checks.add(f"readme hand {hand} lines", source, f[1].replace(",", ""),
                       of(("ZL3b", hand, "y"), "later"))
            for glyph, pair in zip(recount.GLYPHS, f[2:]):
                key = "ZL3b", hand, glyph
                if pair == "—":
                    checks.add(f"readme hand {hand} {glyph}", source, pair, of(key, "share"))
                    continue
                seen, expected = pair.replace("*", "").split(" / ")
                checks.add(f"readme hand {hand} {glyph} share", source, seen, of(key, "share"))
                checks.add(f"readme hand {hand} {glyph} expected", source, expected,
                           of(key, "expected_share"))
                checks.add(f"readme hand {hand} {glyph} decides", source,
                           "untestable" if "*" in pair else "testable",
                           lambda r, c, k=key: "testable" if c[k]["testable"] else "untestable",
                           "equal")
        elif f[0] in ("ZL3b", "IT2a") and len(f) == 6:
            key = f[0], "5", "y"
            detected, false = f[1].split("/")[0], f[3].split("/")[0]
            checks.add(f"readme {f[0]} 5 y detected", source, detected, of(key, "detected"), "count")
            checks.add(f"readme {f[0]} 5 y exact detection", source, f[2], of(key, "exact_detection"))
            checks.add(f"readme {f[0]} 5 y false", source, false, of(key, "false"), "count")
            checks.add(f"readme {f[0]} 5 y exact false", source, f[4], of(key, "exact_false"))
            checks.add(f"readme {f[0]} 5 y use", source, f[5],
                       lambda r, c, k=key: "Included" if c[k]["testable"] else "Excluded", "equal")


def finding(checks):
    lines = (ROOT / "findings.csv").read_text().splitlines()
    source = f"findings.csv:{next(i for i, s in enumerate(lines, 1) if s.startswith('F770,'))}"
    printed = {
        ("y", "share"): ["37.9%", "33.7%", "50.0%"],
        ("y", "expected_share"): ["15.6%", "12.2%", "11.0%"],
        ("t", "share"): ["29.3%", "36.3%", "32.8%"],
        ("t", "expected_share"): ["14.8%", "11.1%", "11.0%"],
        ("ch", "share"): ["4.4%", "2.0%", "1.8%"],
        ("ch", "expected_share"): ["14.5%", "11.2%", "10.6%"],
    }
    for (glyph, field), targets in printed.items():
        for hand, target in zip("123", targets):
            checks.add(f"F770 hand {hand} {glyph} {field}", source, target,
                       of(("ZL3b", hand, glyph), field))
    for name, target, hand, glyph, field, kind in (
            ("hand 5 y opens", "14", "5", "y", "opens", "exact"),
            ("hand 5 y tokens", "59", "5", "y", "tokens", "exact"),
            ("hand 5 y expected", "6.45", "5", "y", "mean", "exact"),
            ("hand 5 y p", "0.002", "5", "y", "p", "exact"),
            ("hand 3 y opens", "192", "3", "y", "opens", "exact"),
            ("hand 3 y tokens", "384", "3", "y", "tokens", "exact"),
            ("hand 4 later lines", "0", "4", "y", "later", "exact"),
            ("ZL hand 5 y detected", "16", "5", "y", "detected", "count"),
            ("ZL hand 5 y exact detection", "0.80", "5", "y", "exact_detection", "exact"),
            ("ZL hand 5 y exact false", "0.006", "5", "y", "exact_false", "exact")):
        checks.add(f"F770 {name}", source, target, of(("ZL3b", hand, glyph), field), kind)
    checks.add("F770 IT2a hand 5 y detected", source, "15", of(("IT2a", "5", "y"), "detected"),
               "count")
    for key, found in checks.cells[0].items():
        if found["testable"]:
            checks.add(f"F770 p<.01 {' '.join(key)}", source, "0.01", of(key, "p"), "below")
    for reading in recount.READINGS:
        for glyph in recount.GLYPHS:
            checks.add(f"F770 {reading} {glyph} shared", source, "shared",
                       lambda r, c, a=reading, g=glyph: r["readings"][a]["verdicts"][g], "equal")


def prose(checks):
    lines = (ROOT / "findings.csv").read_text().splitlines()
    source = f"findings.csv:{next(i for i, s in enumerate(lines, 1) if s.startswith('F770,'))}"
    checks.add("F770 hand 3 later lines opened by y ('half')", source, "50%",
               lambda r, c: c["ZL3b", "3", "y"]["opens"] / c["ZL3b", "3", "y"]["later"])
    for line, name, target, key, field, kind in (
            (30, "hand 5 y opens", "14", ("ZL3b", "5", "y"), "opens", "exact"),
            (31, "hand 5 y tokens", "59", ("ZL3b", "5", "y"), "tokens", "exact"),
            (31, "hand 5 y expected", "6.45", ("ZL3b", "5", "y"), "mean", "exact"),
            (31, "hand 5 y p", "0.00213", ("ZL3b", "5", "y"), "p", "exact"),
            (73, "ZL hand 3 y unplanted calls", "2", ("ZL3b", "3", "y"), "false", "count"),
            (74, "IT2a hand 5 t unplanted calls", "2", ("IT2a", "5", "t"), "false", "count"),
            (74, "ZL hand 3 y exact false", "0.6684%", ("ZL3b", "3", "y"), "exact_false", "exact"),
            (75, "IT2a hand 5 t exact false", "0.9946%", ("IT2a", "5", "t"), "exact_false",
             "exact")):
        checks.add(f"readme text {name}", f"results/t685/README.md:{line}", target, of(key, field),
                   kind, deciding=False)
    for reading in recount.READINGS:
        checks.add(f"readme text {reading} excluded lines", "results/t685/README.md:54", "32",
                   lambda r, c, a=reading: r["readings"][a]["excluded_later_lines"], deciding=False)


def brief(value):
    return f"{value:.4g}" if isinstance(value, float) else str(value)


def unstated(data, code):
    """One toggle at a time away from the code's convention; lists the values that move."""
    steps = [
        ("tilde", "split", "<~> joins words (its tag is removed)", "<~> separates words",
         "scripts/nulls_hapax_confirm.py:24"),
        ("pages", "all", "only pages named f<n>r or f<n>v are read, so fRos is left out",
         "every page with $L A or B, fRos included",
         "scripts/nulls_hapax_confirm.py:18-20"),
        ("lang", "any", "only pages with $L A or B", "same as the code (not a difference)",
         "scripts/t325_oddity_screen.py:29"),
        ("nonalpha", "keep", "only all a-z words count", "same as the code",
         "scripts/nulls_hapax_confirm.py:25"),
        ("arrow", "join", "<-> separates words", "same as the code",
         "scripts/nulls_hapax_confirm.py:22"),
        ("wordless", "break", "a line with no readable word starts no paragraph",
         "its paragraph mark starts one", "scripts/nulls_hapax_confirm.py:26"),
        ("inventory", "words", "gate draws start from sorted initial glyphs",
         "gate draws start from sorted words", "scripts/t685_shares.py:56,157"),
    ]
    rows = []
    for option, other, taken, blind, where in steps:
        alt = recount.run(data, dict(recount.CODE, **{option: other}))
        moved = []
        base, new = cells(code), cells(alt)
        for key in base:
            for field in ("later", "tokens", "opens", "share", "mean", "detected", "false",
                          "testable"):
                a, b = base[key].get(field), new[key].get(field)
                if a != b:
                    moved.append((key, field, a, b))
        calls = [f"{r} {g} {o['verdicts'][g]} to {alt['readings'][r]['verdicts'][g]}"
                 for r, o in code["readings"].items() for g in recount.GLYPHS
                 if o["verdicts"][g] != alt["readings"][r]["verdicts"][g]]
        shown = [f"{' '.join(key)} {field} {brief(a)} to {brief(b)}" for key, field, a, b in moved]
        effect = f"{len(moved)} cell values move" + (": " + "; ".join(shown[:6]) if shown else "")
        rows.append([option, where, taken, blind, other, effect,
                     "; ".join(calls) or "no verdict changes"])
    return rows


def write(path, header, rows):
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(data):
    code, blind = recount.run(data, recount.CODE), recount.run(data, recount.BASE)
    checks = Checks(code, blind)
    for part in (hand_table, gate_tables, readme_tables, finding, prose, trial_table):
        part(checks)
    write(OUT / "checks.csv",
          ["name", "source", "deciding", "T685", "recount", "tolerance", "pass", "blind",
           "blind_pass"], checks.rows)
    write(OUT / "unstated.csv",
          ["step", "code", "T685_code_takes", "blind_recount", "toggle", "effect", "verdicts"],
          unstated(data, code))
    for label, deciding in (("deciding", "yes"), ("other", "no")):
        rows = [r for r in checks.rows if r[2] == deciding]
        print(f"{label}: {len(rows)} rows, {sum(r[6] == 'no' for r in rows)} failing "
              f"({sum(r[8] == 'no' for r in rows)} blind)")
    for r in checks.rows:
        if r[6] == "no":
            print("FAIL", r[1], r[0], "T685", r[3], "recount", r[4])
    for r in checks.rows:
        if r[2] == "yes" and r[8] == "no":
            print("blind-fail", r[1], r[0], "T685", r[3], "blind", r[7])


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser())
