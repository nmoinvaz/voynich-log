"""Redo the length comparison using the exact SD of each text's shuffled mean."""
from math import fsum, isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t663_length as old
from t663_length import row, table

N = 200
REF = (Path(__file__).resolve().parents[1] / "results/t663/tables.md").read_text()


def check_old(values):
    record = "| " + " | ".join(map(str, values)) + " |"
    if record not in REF.splitlines():
        raise ValueError(f"T663 mismatch {record}")


def exact(rows, scale, mutation):
    sigma = old.noise(rows, scale)
    if mutation == "variance":
        sigma *= 2
    total = fsum((len(w)*sum(x*x for x in w) - sum(w)**2)/(len(w)-1)**2 for w in rows)
    independent = sqrt(total)/len(rows)/scale
    if not isclose(sigma, independent, rel_tol=1e-12):
        raise ValueError("exact null SD mismatch")
    return sigma


def passes(center, variance, worst):
    return abs(center) <= .05 and .9 <= variance <= 1.1 and worst <= 3.5


def fixtures(mutation):
    old.fixture(mutation)
    exact([[3, 1, 2, 6], [2, 2, 2, 1, 4]], 1.5, mutation)
    tests = [(.05, .9, 3.5), (-.05, 1.1, 3.5), (.051, 1, 0), (0, .89, 0), (0, 1.11, 0), (0, 1, 3.51)]
    if mutation == "limit":
        tests[-1] = (0, 1, 3.5)
    if [passes(*case) for case in tests] != [True, True, False, False, False, False]:
        raise ValueError("calibration boundaries failed")


def shuffled(rows, scale, sigma):
    rng = Random(663)
    for _ in range(N):
        values = []
        for source in rows:
            w = source.copy()
            rng.shuffle(w)
            values.append(old.d(w, scale))
        yield fmean(values)/sigma


def screen(repo, dl, mutation):
    data, samples, control = {}, {}, {}
    table("Line inventory", "Text Physical No-last Split Unknown Short Final Main")
    for key, main, last, c in old.lines.texts(repo, dl, mutation):
        inventory = (key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(last), len(main))
        check_old(inventory)
        row(*inventory)
        scale = pstdev(x for r in main for x in r[1])
        data[key] = main, last, scale
        samples[key] = [sorted(r[1]) for r in main]
        control[key] = old.controls(key, main, scale, mutation)
    table("Rerun shortening plants", "Text Units Feasible Min-drop Min-clearance Passes")
    plants = []
    for prior, trial in control.values():
        check_old(prior)
        if trial:
            check_old(trial)
            row(*trial)
            plants.append(trial[-1])
    if plants != [20]*9:
        raise SystemExit("shortening plant failed")
    pooled, individual, scales = [], [], {}
    table("Standardized shuffles", "Text Pages Lines Word-SD Null-SD Draws Mean Variance Mean-in-SE")
    for key, (main, last, scale) in data.items():
        check, _ = control[key]
        sigma = scales[key] = exact(samples[key], scale, mutation)
        values = list(shuffled(samples[key], scale, sigma))
        initial = [v*sigma for v in values[:20]]
        if [f"{f(initial):+.5f}" for f in (min, max)] != list(check[5:7]):
            raise ValueError(f"T663 random stream mismatch for {key}")
        pooled.extend(values)
        z = fmean(values)*sqrt(N)
        individual.append(abs(z))
        row(*check[:4], f"{sigma:.7f}", len(values), f"{fmean(values):+.6f}",
            f"{pvariance(values):.6f}", f"{z:+.5f}")
        sys.stdout.flush()
    center, spread, worst = fmean(pooled), pvariance(pooled), max(individual)
    print(f"\n{len(pooled)} draws. Mean {center:+.6f}, variance {spread:.6f}, maximum absolute text mean in SE {worst:.5f}.")
    if len(pooled) != 5400 or not passes(center, spread, worst):
        raise SystemExit("shuffle calibration failed")
    print("\nAll controls passed.")
    return data, scales


def report(data, scales):
    table("Main comparisons", "Text Pages Lines Mean Low High Null-SD Mean/null-SD")
    for key, (main, _, scale) in data.items():
        pages = [r[0] for r in main]
        values = [old.d(r[1], scale) for r in main]
        avg, low, high = old.page_ci(pages, values)
        row(key, len(set(pages)), len(main), f"{avg:+.6f}", f"{low:+.6f}", f"{high:+.6f}",
            f"{scales[key]:.7f}", f"{avg/scales[key]:+.4f}")
    old.measure(data)


if __name__ == "__main__":
    mutation = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--mutate=")), "")
    fixtures(mutation)
    print("# T667 · Length contrasts with exact shuffle calibration")
    data, scales = screen(Path(sys.argv[1]), Path(sys.argv[4]), mutation)
    if "--controls" not in sys.argv:
        report(data, scales)
