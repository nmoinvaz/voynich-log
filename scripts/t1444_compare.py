"""T1444: judge the recount against T671's printed Voynich row.

usage: python3 -I -B t1444_compare.py REPO_ROOT RUN_DIR
Writes RUN_DIR/checks.csv.
"""
import csv
import json
import sys
from fractions import Fraction
from pathlib import Path

REPORT = "scripts/coords_result.md"
RHYTHM = range(2, 11)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def targets(root):
    """Printed rows of the report, each cell with its file:line."""
    out = {}
    for number, line in enumerate((root / REPORT).read_text(encoding="utf-8").splitlines(), 1):
        for key, start in (("voynich", "| Voynich"), ("macer", "| Latin"), ("gazetteer", "| Gazetteer")):
            if line.startswith(start):
                row = cells(line)
                where = f"{REPORT}:{number}"
                if len(row) == 12:
                    out[key, "T1"] = ({k: row[k] for k in range(1, 11)}, where)
                else:
                    out[key, "T2"] = ({"tokens": row[1].replace(",", ""), "types": row[2],
                                       "share": row[3].rstrip("%"), "overlap": row[4].rstrip("x")}, where)
    assert len(out) == 6, sorted(out)
    return out


def half_digit(text):
    digits = len(text.split(".")[1]) if "." in text else 0
    return Fraction(1, 2 * 10 ** digits) if digits else Fraction(0)


def check(reading, ident, quantity, target, where, exact, deciding, drawn=None, se=None):
    half = half_digit(target)
    exact_ok = abs(exact - Fraction(target)) <= half
    ok, tol = exact_ok, half
    if drawn is not None:
        tol = 4 * se + float(half)
        ok = abs(drawn - float(Fraction(target))) <= tol
    return {"reading": reading, "id": ident, "quantity": quantity, "deciding": deciding,
            "target": target, "exact": "%.6f" % exact,
            "drawn": "" if drawn is None else "%.6f" % drawn,
            "se": "" if se is None else "%.6f" % se,
            "tolerance": "%.6f" % tol, "match": ok, "exact_match": exact_ok, "where": where}


def judge(reading, run, want):
    drawn = run["draws"] > 0
    t1 = {int(k): v for k, v in run["T1"].items()}
    exact = {k: Fraction(v["exact_fraction"]) for k, v in t1.items()}
    own = {k: v["ratio"] for k, v in t1.items()} if drawn else exact
    printed, where1 = want["voynich", "T1"]
    printed2, where2 = want["voynich", "T2"]
    macer, gazetteer = want["macer", "T2"][0], want["gazetteer", "T2"][0]
    rows = []
    for k in range(1, 11):
        rows.append(check(reading, f"L{k}", f"same-word ratio, lag {k}", printed[k], where1, exact[k],
                          k in RHYTHM, t1[k]["ratio"] if drawn else None,
                          t1[k]["se"] if drawn else None))

    top = max(RHYTHM, key=lambda k: exact[k])
    drawn_top = max(RHYTHM, key=lambda k: own[k])
    row = check(reading, "MAX", f"highest ratio, lags 2-10 (lag {top})", "1.41", "findings.csv:750",
                exact[top], True, t1[drawn_top]["ratio"] if drawn else None,
                t1[drawn_top]["se"] if drawn else None)
    row["exact_match"] = row["exact_match"] and top == 2
    row["match"] = row["match"] and drawn_top == 2
    rows.append(row)

    t2, t3 = run["T2"], run["T3"]
    share = Fraction(100 * t2["covered"], t2["tokens"])
    overlap = Fraction(t3["ratio_fraction"])
    for ident, name, value in (("N", "tokens", Fraction(t2["tokens"])),
                               ("TYPES", "types", Fraction(t2["types"])),
                               ("SHARE", "share", share), ("OVL", "overlap", overlap)):
        key = {"N": "tokens", "TYPES": "types", "SHARE": "share", "OVL": "overlap"}[ident]
        rows.append(check(reading, ident, name, printed2[key], where2, value, True))

    def call(ident, quantity, holds):
        rows.append({"reading": reading, "id": ident, "quantity": quantity, "deciding": True,
                     "target": "holds", "exact": holds, "drawn": "", "se": "", "tolerance": "",
                     "match": holds, "exact_match": holds, "where": "findings.csv:750"})

    def peak(r, k, two, half):
        return r[k] >= two and r[k] >= half * r[k - 1] and (k == 10 or r[k] >= half * r[k + 1])

    call("C1", "no lag 2-10 is a peak", not any(peak(exact, k, 2, Fraction(3, 2)) for k in RHYTHM)
         and not any(peak(own, k, 2, 1.5) for k in RHYTHM))

    def nearer_latin(value, key):
        return abs(value - Fraction(macer[key])) < abs(value - Fraction(gazetteer[key]))

    call("C2", "types and share both nearer Macer",
         nearer_latin(t2["types"], "types") and nearer_latin(share, "share"))
    call("C3", "overlap nearer Macer", nearer_latin(overlap, "overlap"))
    return rows


def main():
    root, run_dir = Path(sys.argv[1]), Path(sys.argv[2])
    result = json.loads((run_dir / "recount.json").read_text(encoding="utf-8"))
    want = targets(root)
    rows = judge("judged", result["judged"], want)
    for name, variant in result["variants"].items():
        rows += judge(name, variant, want)

    with open(run_dir / "checks.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    for name in ["judged"] + list(result["variants"]):
        mine = [r for r in rows if r["reading"] == name and r["deciding"]]
        bad = [r["id"] for r in mine if not (r["match"] and r["exact_match"])]
        print("%-18s %2d deciding rows, %2d fail %s" % (name, len(mine), len(bad), " ".join(bad)))


if __name__ == "__main__":
    main()
