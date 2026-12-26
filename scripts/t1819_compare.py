"""Post hoc report on the clean plants: each score against T1813's and the true-pairs table's, and the best score after
each search phase (results/t1819/plan.md). Usage: python3.14 -B -s scripts/t1819_compare.py"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def table(path):
    with open(ROOT / path, encoding="utf-8") as f:
        return {(r["book"], int(r["seed"])): r for r in csv.DictReader(f)}


def main():
    old, told = table("results/t1813/clean_trials.csv"), table("results/t1805/diag_clean.csv")
    new = table("results/t1819/clean_trials.csv")
    header = ("book", "seed", "t1813_score", "score", "true_table_score", "p", "found_01", "t1813_found_01",
              "entries_right", "t1813_entries_right", "true_table_right", "after_diagonals", "after_old_starts",
              "after_block_shifts")
    rows = [(b, s, old[b, s]["score"], r["score"], told[b, s]["told_score"], r["p"], r["found_01"],
             old[b, s]["found_01"], r["entries_right"], old[b, s]["entries_right"], told[b, s]["told_right"],
             r["after_diagonals"], r["after_old_starts"], r["after_block_shifts"]) for (b, s), r in new.items()]
    with open(ROOT / "results/t1819/compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    for book in ("antidotarium", "circa"):
        r = [dict(zip(header, x)) for x in rows if x[0] == book]
        score = lambda x: float(x["score"])
        reach = [score(x) >= float(x["true_table_score"]) - 1e-3 for x in r]
        counts = (
            ("plants", len(r)),
            ("found", sum(int(x["found_01"]) for x in r)),
            ("found by T1813", sum(int(x["t1813_found_01"]) for x in r)),
            ("below T1813", sum(score(x) < float(x["t1813_score"]) - 1e-6 for x in r)),
            ("above T1813", sum(score(x) > float(x["t1813_score"]) + 1e-6 for x in r)),
            ("reach true table", sum(reach)),
            ("reach true table after the diagonals",
             sum(float(x["after_diagonals"]) >= float(x["true_table_score"]) - 1e-3 for x in r)),
            ("T1813 reaches true table",
             sum(float(x["t1813_score"]) >= float(x["true_table_score"]) - 1e-3 for x in r)),
            ("not found, reach true table", sum(t and x["found_01"] == "0" for t, x in zip(reach, r))),
            ("not found, below true table", sum(not t and x["found_01"] == "0" for t, x in zip(reach, r))),
            ("raised by old starts",
             sum(float(x["after_old_starts"]) > float(x["after_diagonals"]) + 1e-6 for x in r)),
            ("raised by block shifts",
             sum(float(x["after_block_shifts"]) > float(x["after_old_starts"]) + 1e-6 for x in r)),
            ("entries right", sum(int(x["entries_right"]) for x in r)),
            ("T1813 entries right", sum(int(x["t1813_entries_right"]) for x in r)),
            ("true table entries right", sum(int(x["true_table_right"]) for x in r)),
        )
        print(book, *(f"{k}: {v}" for k, v in counts), sep="\n  ")
    for x in rows:
        if x[6] == "0":
            print("missed", x[0], x[1], "p", x[5], "over T1813", f"{float(x[3]) - float(x[2]):+.2f}",
                  "over true table", f"{float(x[3]) - float(x[4]):+.2f}", "T1813 found", x[7])


if __name__ == "__main__":
    main()
