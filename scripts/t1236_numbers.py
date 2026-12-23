"""List each number in the replayed audit.csv that is not literally in the cited folder or ledger rows.

usage: python3 -I -B scripts/t1236_numbers.py <audit.csv>   (from the repo root)
"""
import csv
import re
import sys
from pathlib import Path

NUM = re.compile(r"(?<![A-Za-z\d.])[+-]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)")
findings = {r["id"]: r for r in csv.DictReader(open("findings.csv"))}
tasks = {r["id"]: r for r in csv.DictReader(open("tasks.csv"))}
total = 0
for r in csv.DictReader(open(sys.argv[1], newline="")):
    paths = {m for m in re.findall(r"((?:results|scripts)/[\w./-]+):\d+", r["refs"])}
    folders = {Path(*Path(p).parts[:2]) for p in paths if p.startswith("results/")}
    files = {f for d in folders for f in d.rglob("*") if f.suffix in (".md", ".json", ".txt", ".csv") and f.stat().st_size < 2e6}
    files |= {Path(p) for p in paths}
    text = " ".join(f.read_text(errors="replace") for f in sorted(files))
    text += " ".join(findings[r["finding"]].values()) + " ".join(tasks.get(r["task"], {}).values())
    for col in ("plant_size", "claimed_size", "detection", "bar", "note"):
        for n in NUM.findall(r[col]):
            total += 1
            forms = {n, n.lstrip("+-"), "0" + n if n.startswith(".") else n}
            if not any(f in text for f in forms):
                print(r["finding"], col, n, "|", r[col])
print("numbers checked", total)
