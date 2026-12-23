"""T1557, exploratory and after the fact: T343's control gate over 20 seeds of the reference draws.
Usage: t1557_gate.py OUT.csv"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1557_recount import SAMPLES, Test, quantile  # noqa: E402
from t1557_reviewed import REVIEWED, adjacent, load, margin_sampler, position  # noqa: E402

SEEDS = range(20)

if __name__ == "__main__":
    rows = []
    for name in ("ZL3b-n.txt", "IT2a-n.txt"):
        joined = list(adjacent(load(name, REVIEWED), REVIEWED))
        both = [(a, b) for a, b in joined if a[3] is not None and b[3] is not None]
        post = [(a[0], a[2][a[3]], b[2][b[3]]) for a, b in both]
        draws = margin_sampler(joined, post, True), position(joined, both, REVIEWED)[0]
        for seed in SEEDS:
            zs = []
            for label, draw in zip(("margin", "position"), draws):
                rng = random.Random(f"gate {seed} {label}")
                zs.append([Test(draw(rng)).run(rng)["z"] for _ in range(SAMPLES)])
            m5, m50, s95 = quantile(zs[0], 0.05), quantile(zs[0], 0.5), quantile(zs[1], 0.95)
            rows.append([name[:4], seed, f"{m5:.4f}", f"{m50:.4f}", f"{s95:.4f}", m50 >= 3 and m5 > s95])
        print(name, sum(r[-1] for r in rows if r[0] == name[:4]), "of", len(SEEDS), "pass", flush=True)
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["transcription", "seed", "margin_z5", "margin_z50", "position_z95", "control_pass"])
        w.writerows(rows)
