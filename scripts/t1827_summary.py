"""T1827: the numbers results/t1827/README.md states beyond the written files.

Usage: t1827_summary.py   (python3.14 -B -s)"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results/t1827"


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


assumed = {"one": 284 / 23000 * 18746, "two": 1.25 * 284 / 23000 * 18746}
for r in read(RESULTS / "rates.csv"):
    print(f"{r['machine']} {r['key']}: {float(r['cpu_s']):.1f} s, {float(r['cpu_s']) / assumed[r['key']] - 1:+.1%} vs assumed, "
          f"wall {float(r['wall_s']):.1f} s")
old = sum(float(j["cpu_s_estimate"]) for j in read(ROOT / "results/t1820/jobs.csv")) / 3600
print(f"T1820 estimate: {old:.2f} CPU h")
for name in ("shards.csv", "shards_idle.csv"):
    rows = read(RESULTS / name)
    total = sum(float(r["cpu_hours"]) for r in rows)
    print(f"{name}: {total:.2f} CPU h ({total / old - 1:+.1%}), {sum(int(r['runs']) for r in rows)} runs, "
          f"{sum(len(r['shards'].split()) for r in rows)} shards, longest {max(float(r['wall_hours'] or 0) for r in rows):.2f} h")
largest = max(read(RESULTS / "jobs.csv"), key=lambda j: float(j["cpu_s_estimate"]))
print(f"largest run: {largest['run_id']} {float(largest['cpu_s_estimate']) / 3600:.2f} CPU h on {largest['machine']}")
need = read(RESULTS / "needs.csv")
for where in ("dl", "repo"):
    got = [int(r["bytes"]) for r in need if r["where"] == where]
    print(f"needs {where}: {len(got)} files, {sum(got) / 1e6:.1f} MB")
