"""T1827: the shard plan from the measured rates and each machine's free cores. Plan: results/t1827/plan.md.

Usage: t1827_shards.py   (python3.14 -B -s)
Reads results/t1827/{rates,machines}.csv and results/t1820/jobs.csv. Writes under results/t1827:
jobs.csv (the window's list with new shards), shards.csv (one row per machine) and shards_idle.csv (every machine at its cap)."""
import csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results/t1827"
CAP = {**{f"voynich-sprite{i}": 8 for i in range(1, 5)}, "dh370-fedora": 10}
WORKERS = 2  # restarts t1820_window.py solves at once


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def cost(rate, job, machine):
    return int(job["restarts"]) * int(job["words"]) * rate[machine, job["key"]]


def plan(jobs, rate, free):
    """Longest run first into the slot that would finish it earliest; a slot is one shard."""
    slots = [m for m in CAP for _ in range(free[m] // WORKERS)]
    load = [0.0] * len(slots)
    mean = {k: sum(v for (_, key), v in rate.items() if key == k) / len(CAP) for k in ("one", "two")}
    placed = {}
    for job in sorted(jobs, key=lambda j: (-int(j["restarts"]) * int(j["words"]) * mean[j["key"]], j["run_id"])):
        at = min(range(len(slots)), key=lambda i: (load[i] + cost(rate, job, slots[i]), i))
        load[at] += cost(rate, job, slots[at])
        placed[job["run_id"]] = at
    return slots, load, placed


def summary(machines, free, slots, load, placed):
    rows = []
    for m in CAP:
        mine = [i for i, s in enumerate(slots) if s == m and load[i] > 0]
        rows.append(dict(machine=m, nproc=machines[m]["nproc"], load1=machines[m]["load1"], free_cores=free[m],
                         shards=" ".join(str(i + 1) for i in mine), runs=sum(at in mine for at in placed.values()),
                         cpu_hours=round(sum(load[i] for i in mine) / 3600, 2),
                         wall_hours=round(max(load[i] for i in mine) / WORKERS / 3600, 2) if mine else ""))
    return rows


def main():
    rows = read(RESULTS / "rates.csv")
    rate = {(r["machine"], r["key"]): float(r["cpu_s"]) / int(r["words"]) for r in rows}
    machines = {r["machine"]: r for r in read(RESULTS / "machines.csv")}
    missing = [m for m in CAP for k in ("one", "two") if (m, k) not in rate]
    if missing:
        sys.exit(f"no rate for {missing}")
    jobs = read(ROOT / "results/t1820/jobs.csv")
    free = {m: min(cap, max(0, int(machines[m]["nproc"]) - round(float(machines[m]["load1"])))) for m, cap in CAP.items()}
    slots, load, placed = plan(jobs, rate, free)
    table(RESULTS / "shards.csv", summary(machines, free, slots, load, placed))
    table(RESULTS / "jobs.csv", [dict(j, cpu_s_estimate=round(cost(rate, j, slots[placed[j["run_id"]]]), 1),
                                      shard=placed[j["run_id"]] + 1, machine=slots[placed[j["run_id"]]]) for j in jobs])
    idle = plan(jobs, rate, CAP)
    table(RESULTS / "shards_idle.csv", summary(machines, CAP, *idle))
    for name in ("shards.csv", "shards_idle.csv"):
        print(name)
        print((RESULTS / name).read_text(), end="")


if __name__ == "__main__":
    main()
