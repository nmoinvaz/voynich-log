"""T1237: time the ledger parse T804 starts with, and count its scope. Prints no T804 result.

Usage: python3.14 -I -B t1237_time.py ROOT
"""
import csv
import os
import sys
import time

t = time.perf_counter()
root = sys.argv[1]
with open(os.path.join(root, "findings.csv"), encoding="utf-8") as f:
    findings = list(csv.DictReader(f))
with open(os.path.join(root, "tasks.csv"), encoding="utf-8") as f:
    tasks = list(csv.DictReader(f))
und = [int(r["id"][1:]) for r in findings if int(r["id"][1:]) >= 705 and r["verdict"] == "undecided"]
print(f"findings {len(findings)}, tasks {len(tasks)}")
print(f"undecided from F705: {len(und)}; F705-F894: {sum(n <= 894 for n in und)}; above F894: {sum(n > 894 for n in und)}")
print(f"seconds {time.perf_counter() - t:.3f}")
