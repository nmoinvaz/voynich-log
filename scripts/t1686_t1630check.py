"""Compare T1686's IT2a page sizes with T1630's committed line and word counts.

Usage: t1686_t1630check.py   (reads T1630's files from its branch with git show)
"""
import csv
import io
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = "4fd485f37ef39e59a820eec1e0a3517bccd5fc24"


def table(name, delimiter):
    text = subprocess.run(["git", "-C", str(ROOT), "show", f"{REF}:results/t1630/{name}"],
                          check=True, capture_output=True, text=True).stdout
    return list(csv.DictReader(io.StringIO(text), delimiter=delimiter))


def main():
    sizes = json.loads((ROOT / "results" / "t1686" / "sizes_IT2a.json").read_text())["sizes"]
    lines = words = 0
    wrong = []
    for row in table("eligible_it2a.csv", ","):
        lines += 1
        mine = sizes.get(row["page"], {}).get("full_lines", 0)
        if mine != int(row["full_lines"]):
            wrong.append((row["page"], "full_lines", mine, row["full_lines"]))
    for row in table("pages.tsv", "\t"):
        if row["source"] != "it2a":
            continue
        words += 1
        n = int(row["n_full"])
        theirs = 3 * float(row["word_mean_last3"]) + (n - 3) * float(row["word_mean_rest"])
        if abs(theirs - sizes[row["page"]]["words"]) > 0.01:  # their means carry 4 decimals
            wrong.append((row["page"], "words", sizes[row["page"]]["words"], theirs))
    print(f"pages with full-line counts compared: {lines}; with word totals compared: {words}; differences: {len(wrong)}")
    for item in wrong:
        print(*item)
    raise SystemExit(1 if wrong else 0)


if __name__ == "__main__":
    main()
