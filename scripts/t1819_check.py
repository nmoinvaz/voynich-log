"""T1819: fail if a written trial scores below T1813's (results/t1819/plan.md, Checks).
Usage: python3.14 -B -s scripts/t1819_check.py TRIALS"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def scores(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["book"], r["arm"], r["seed"]): float(r["score"]) for r in csv.DictReader(f)}


old, new = scores(ROOT / "results/t1813/clean_trials.csv"), scores(sys.argv[1])
lower = [k for k, s in new.items() if s < old[k]]
print(len(new), "trials,", len(lower), "below T1813", *lower)
sys.exit(bool(lower))
