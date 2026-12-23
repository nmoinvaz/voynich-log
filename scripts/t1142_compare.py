"""T1142: check a t1142_recount.py output folder against results/t430/t430.md.

usage: t1142_compare.py RUN_DIR OUT_CSV
"""
import csv
import sys
from pathlib import Path

PUBLISHED = Path("results/t430/t430.md")
PARTITIONS = {"pen strokes": "pen", "Stolfi classes": "stolfi"}
# column of the Voynich table, my quantity, half a printed digit, counts toward the verdict
COLUMNS = ((3, "excess", .00005, True), (4, "S", .0005, True), (5, "median", .0005, False),
           (6, "q995", .0005, False), (7, "p", .00005, True))


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    pairs = {r["transcription"]: r for r in read(run / "counts.csv")}
    values = {(r["transcription"], r["partition"], r["quantity"]):
              (float(r["value"]), float(r["se"])) for r in read(run / "values.csv")}
    rows = [("file_line", "partition", "transcription", "quantity", "published", "mine", "se",
             "tolerance", "in_verdict", "result")]
    for number, line in enumerate(PUBLISHED.read_text(encoding="utf-8").splitlines(), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 8 or cells[0] not in PARTITIONS:
            continue
        label, name = PARTITIONS[cells[0]], cells[1]
        where = f"{PUBLISHED.as_posix()}:{number}"

        def check(quantity, published, mine, se, tol, counts, ok):
            rows.append((where, label, name, quantity, published, mine, se, tol,
                         "yes" if counts else "no", "match" if ok else "FAIL"))

        published = int(cells[2].replace(",", ""))
        mine = int(pairs[name]["pairs"])
        check("pairs", published, mine, "", 0, True, mine == published)
        for column, quantity, half, counts in COLUMNS:
            key = (name, "glyph" if quantity == "excess" else label, quantity)
            value, se = values[key]
            tol = 3 * se + half
            check(quantity, cells[column], f"{value:.5f}", f"{se:.5f}", f"{tol:.5f}", counts,
                  abs(value - float(cells[column])) <= tol)
            if quantity == "excess":
                check("excess_4_decimals", cells[column], f"{value:.4f}", "", "", False,
                      f"{value:.4f}" == cells[column])
    assert len(rows) == 1 + 4 * 7, len(rows)
    with out.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    for row in rows[1:]:
        print(*row[1:], sep="  ")
    for label in ("pen", "stolfi"):
        above = [values[n, label, "S"][0] > values[n, label, "q995"][0] for n in ("ZL", "IT2a")]
        below = [values[n, label, "S"][0] <= values[n, label, "median"][0] for n in ("ZL", "IT2a")]
        verdict = "class-led" if all(above) else "refuted" if all(below) else "undecided"
        print(f"{label}: rule gives {verdict}")
    print("failures in verdict:", sum(r[8] == "yes" and r[9] == "FAIL" for r in rows[1:]))


if __name__ == "__main__":
    main()
