"""Apply a sample and recovery gate before measuring interior slopes."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from math import sqrt
from pathlib import Path
from statistics import fmean, pstdev, pvariance
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t687_slope as old
from t687_slope import table, row

ROOT = Path(__file__).resolve().parents[1] / "results/t688"
EXPECTED = set("F1 B2 B3 V06 VA VC D1 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13".split())
DECIDING = {"ZL3b-A", "ZL3b-B"}
BESIDE = {"IT2a-A", "IT2a-B", "GC2a-A", "GC2a-B"}


def candidate(name, count):
    return count >= 500 or name == "GC2a-A"


def recovered(hits):
    return hits >= 18


def enough(names):
    return DECIDING <= set(names) and len(set(names) & EXPECTED) >= 12


def fixtures(mutation):
    old.fixtures(mutation)
    if (not candidate("A", 499 if mutation == "count" else 500)
            or candidate("A", 499) or not candidate("GC2a-A", 486)):
        raise ValueError("count boundary failed")
    if not recovered(17 if mutation == "hits" else 18) or recovered(17):
        raise ValueError("plant boundary failed")
    panel = sorted(EXPECTED)[:12]
    if (not enough(panel + sorted(DECIDING)) or enough(panel + ["ZL3b-B"])
            or enough(panel[:12 if mutation == "panel" else 11] + sorted(DECIDING | BESIDE))):
        raise ValueError("panel boundary failed")


def screen(repo, dl, mutation):
    previous = set((ROOT.parent / "t687/tables.md").read_text().splitlines())

    def verify(*cells):
        if "| " + " | ".join(map(str, cells)) + " |" not in previous:
            raise ValueError(f"T687 mismatch in {cells[0]}")

    with redirect_stdout(StringIO()):
        data = dict(old.samples(repo, dl, mutation))
    names = {k for k, (_, _, _, sample) in data.items() if candidate(k, len(sample))}
    if names != EXPECTED | DECIDING | BESIDE or len(data) != 27:
        raise ValueError("candidate list changed")
    # The imported calibration reads this set to choose which samples get plants.
    old.PLANTS = names
    table("Frozen recovery list", "Text Eligible Trials Passes Status")
    checks, ready, pool, means = [], {}, [], []
    for key, (n, readable, later, sample) in data.items():
        count = len(sample)
        verify(key, n, n-readable, readable-later, later-count, count)
        if key not in names:
            row(key, count, "—", "—", "Below minimum")
            continue
        sd = pstdev(x for _, w in sample for x in w)
        sigma, z, plant = old.calibrate(key, sample, sd, mutation)
        pool.extend(z)
        means.append(abs(fmean(z))*sqrt(len(z)))
        verify(key, len(set(p for p, _ in sample)), count, f"{sd:.5f}", f"{sigma:.7f}", len(z),
               f"{fmean(z):+.6f}", f"{pvariance(z):.6f}", f"{fmean(z)*sqrt(len(z)):+.5f}")
        if key in ("B3", "H1", "ZL3b-B"):
            verify(*plant)
        if plant[1] != 20:
            raise ValueError("incomplete trials")
        if recovered(plant[-1]):
            ready[key] = sample, sd, sigma
            status = "Secondary" if key in BESIDE else "Kept"
        else:
            status = "Below recovery"
        row(key, count, plant[1], plant[-1], status)
        checks.append(plant)
    center, spread, worst = fmean(pool), pvariance(pool), max(means)
    print(f"\n{len(pool)} draws. Mean {center:+.6f}, variance {spread:.6f}, maximum absolute text mean in SE {worst:.5f}.")
    passed = len(pool) == 200*len(names) and old.prior.passes(center, spread, worst) and enough(ready)
    print(f"\nOverall gate {'passed' if passed else 'failed'}.")
    return ready, checks, passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--mutate", choices=("count", "hits", "panel", "freeze", "noise", "sign", "touch", "third"))
    args = parser.parse_args(sys.argv[5:])
    fixtures(args.mutate)
    buf = StringIO()
    with redirect_stdout(buf):
        ready, checks, passed = screen(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    frozen = buf.getvalue()
    if args.gate:
        print(frozen, end="")
    else:
        if args.mutate == "freeze":
            frozen += "changed"
        if not (ROOT / "plan.md").read_text().endswith(frozen):
            raise ValueError("gate list differs from plan")
        if not passed:
            raise SystemExit("control gate failed")
        print("# T688 · Interior length slopes")
        table("Planted slopes", "Text Trials Minimum Maximum Highest-upper Passes")
        for record in checks:
            row(*record)
        old.measure(ready)
