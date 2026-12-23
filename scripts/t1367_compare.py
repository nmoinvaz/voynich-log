"""Check the recount against the logged T168 values.

Usage: t1367_compare.py DATA_DIR RUN_DIR   (run from the repository root)
Writes checks.csv, first_pass_checks.csv and unstated_checks.csv into RUN_DIR.
"""
import csv
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1367_recount as mine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TARGET_DRAWS = 2000


def targets():
    report = (ROOT / "results/t162_169.md").read_text(encoding="utf-8").split("\n")
    start = next(i for i, line in enumerate(report) if line.startswith("## T168"))
    out = {}
    for number, line in enumerate(report[start:start + 7], start + 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] in ("A", "B"):
            source = f"results/t162_169.md:{number}"
            for name, cell in zip(("lines", "before", "other", "change_pct", "p"), cells[1:]):
                out[(cells[0], name)] = (cell.strip("%"), source)
    with open(ROOT / "findings.csv", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.reader(handle), 1):
            if row and row[0] == "F170":
                found = re.findall(r"([AB]) ([+-][\d.]+)% \(p ([\d.]+), (\d+) lines\)", row[5])
                for lang, change, p, count in found:
                    for name, cell in (("change_pct", change), ("p", p), ("lines", count)):
                        out[(lang, "F170 " + name)] = (cell, f"findings.csv:{number}")
                out[("both", "call")] = (row[3], f"findings.csv:{number}")
    return out


def half_digit(text):
    places = len(text.split(".")[1]) if "." in text else 0
    return Fraction(1, 2 * 10 ** places)


def p_tolerance(target, own, draws):
    n_t, hits_t = TARGET_DRAWS, max(0, round(float(target) * (TARGET_DRAWS + 1)) - 1)
    hits_o = round(own * (draws + 1)) - 1
    if min(hits_o, hits_t) == 0 or max(own, float(target)) >= 1:
        pbar = (hits_t + hits_o + 1) / (n_t + draws + 2)
        se_o, se_t = math.sqrt(pbar * (1 - pbar) / draws), math.sqrt(pbar * (1 - pbar) / n_t)
    else:
        se_o = math.sqrt(own * (1 - own) / draws)
        se_t = se_o * math.sqrt(draws / n_t)
    return 4 * math.hypot(se_t, se_o) + float(half_digit(target))


def call(result):
    if any(r["change_pct"] <= -10 and r["p"] < 0.01 for r in result.values()):
        return "filler"
    if any(r["change_pct"] >= 10 for r in result.values()):
        return "squeeze"
    return "refuted"


def checks(result, wanted):
    rows = []
    for (lang, name), (target, source) in wanted.items():
        if name == "call":
            own, tolerance, ok = call(result), "same", call(result) == target
        else:
            key = name.split()[-1]
            r = result[lang]
            if key == "lines":
                own, tolerance, ok = r[key], "exact", r[key] == int(target)
            elif key == "p":
                own = "%.6f" % r[key]
                limit = p_tolerance(target, r[key], r["draws"])
                tolerance, ok = "%.6f" % limit, abs(r[key] - float(target)) <= limit
            else:
                exact = (100 * Fraction(r["change_exact"]) if key == "change_pct"
                         else Fraction(r[key + "_exact"]))
                limit = half_digit(target)
                own, tolerance = "%.4f" % float(exact), str(float(limit))
                ok = abs(exact - Fraction(target)) <= limit
        rows.append([lang, name, source, target, own, tolerance, "pass" if ok else "FAIL"])
    return rows


def changed_lines(a, b):
    """file:line of every candidate line that is in one run only or differs between them."""
    out = []
    for lang in "AB":
        left = {r["number"]: (r["before"], r["other"]) for r in a[lang]}
        right = {r["number"]: (r["before"], r["other"]) for r in b[lang]}
        for number in sorted(set(left) | set(right)):
            if left.get(number) != right.get(number):
                out.append((lang, f"ZL3b-n.txt:{number}"))
    return out


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def negative_control(result, wanted):
    """Every target moved by three times its allowance must fail."""
    moved = {}
    for (lang, name), (target, source) in wanted.items():
        if name == "call":
            moved[(lang, name)] = ("squeeze", source)
            continue
        step = 6 * half_digit(target)
        if name.split()[-1] == "lines":
            moved[(lang, name)] = (str(int(target) + 1), source)
        elif name.split()[-1] == "p":
            limit = p_tolerance(target, result[lang]["p"], result[lang]["draws"])
            moved[(lang, name)] = ("%.6f" % (result[lang]["p"] + 3 * limit), source)
        else:
            moved[(lang, name)] = (str(float(Fraction(target) + step)), source)
    return all(row[-1] == "FAIL" for row in checks(result, moved))


def main(data, out):
    mine.low_priority()
    out = Path(out)
    path = Path(data) / "ZL3b-n.txt"
    wanted = targets()
    assert len(wanted) == 17, sorted(wanted)
    judged, judged_rows = mine.run(path, mine.CODE)
    saved = json.loads((out / "recount.json").read_text())
    assert all(saved[k][f] == judged[k][f] for k in judged for f in judged[k])

    rows = checks(judged, wanted)
    header = ["language", "value", "source", "target", "own", "tolerance", "result"]
    write(out / "checks.csv", header + ["cases"], [row + [""] for row in rows])

    blind, blind_rows = mine.run(path, mine.BLIND)
    first = json.loads((out / "first_pass/recount.json").read_text())
    assert all(first[k][f] == blind[k][f] for k in first
               for f in ("lines", "before_exact", "other_exact", "change_exact", "p"))
    moved = changed_lines(blind_rows, judged_rows)
    write(out / "first_pass_checks.csv", header + ["cases"],
          [row + [" ".join(c for lang, c in moved if lang == row[0]) if row[-1] == "FAIL" else ""]
           for row in checks(blind, wanted)])

    table = []
    for step, value, text in mine.VARIANTS:
        got, got_rows = mine.run(path, dict(mine.CODE, **{step: value}))
        failed = [row for row in checks(got, wanted) if row[-1] == "FAIL"]
        cases = changed_lines(got_rows, judged_rows) if failed else []
        status = "stated" if step == "other_last_word" else "unstated"
        table.append([step, value, status, text, len(failed),
                      "; ".join(f"{row[0]} {row[1]} {row[4]}" for row in failed), call(got),
                      " ".join(c for _, c in cases)])
    write(out / "unstated_checks.csv",
          ["step", "undone_to", "status", "code_reading", "failing_rows", "failures", "call",
           "cases"], table)

    control = negative_control(judged, wanted)
    failing = [row for row in rows if row[-1] == "FAIL"]
    print(f"checks {len(rows)}, failing {len(failing)}; call {call(judged)}")
    print(f"first pass failing {sum(r[-1] == 'FAIL' for r in checks(blind, wanted))}")
    for row in table:
        print(f"  {row[0]}={row[1]}: {row[4]} failing, call {row[6]} | {row[5]}")
    print("negative control", "fails every moved row" if control else "DID NOT FAIL")
    sys.exit(0 if control and not failing else 1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
