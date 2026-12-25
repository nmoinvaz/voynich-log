"""Plan checks on the clean plants: every score is at least T1805's, and, post hoc, how many reach the score of the
true-pairs table. Usage: python3.14 -B -s scripts/t1813_check.py"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def table(path):
    with open(ROOT / path, encoding="utf-8") as f:
        return {(r["book"], int(r["seed"])): r for r in csv.DictReader(f)}


old, told = table("results/t1805/control_trials.csv"), table("results/t1805/diag_clean.csv")
new = table("results/t1813/clean_trials.csv")
rows = [(b, s, old[b, s]["score"], r["score"], told[b, s]["told_score"], r["found_01"], old[b, s]["found_01"],
         r["entries_right"], old[b, s]["entries_right"], told[b, s]["told_right"]) for (b, s), r in new.items()]
with open(ROOT / "results/t1813/compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("book", "seed", "t1805_score", "score", "true_table_score", "found_01", "t1805_found_01",
                "entries_right", "t1805_entries_right", "true_table_right"))
    w.writerows(rows)
for book in ("antidotarium", "circa"):
    r = [x for x in rows if x[0] == book]
    print(book, "plants", len(r),
          "| below T1805", sum(float(x[3]) < float(x[2]) - 1e-6 for x in r),
          "| reach true-table score", sum(float(x[3]) >= float(x[4]) - 1e-3 for x in r),
          "| found", sum(int(x[5]) for x in r), "T1805", sum(int(x[6]) for x in r),
          "| reach true table but not found", sum(float(x[3]) >= float(x[4]) - 1e-3 and x[5] == "0" for x in r),
          "| not found, below true table", sum(float(x[3]) < float(x[4]) - 1e-3 and x[5] == "0" for x in r),
          "| right", sum(int(x[7]) for x in r), "T1805", sum(int(x[8]) for x in r), "true", sum(int(x[9]) for x in r))
