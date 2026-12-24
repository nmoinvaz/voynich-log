"""T1798 gate and verdict tables from results/t1798/*.jsonl.

gate: the gate's readings, its bars, and its rows against results/heldout_junction_forecast.jsonl.
manuscript: every candidate's gap, D, D seed by seed and the verdict.
Usage: python3.14 -B -s scripts/t1798_report.py gate|manuscript"""
import json, sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
OUT = RESULTS / "t1798"
SECTIONS = "AB"
NAMES = {"1e-09": "redraw only", "1": "beta 1", "2": "beta 2", "0": "beta 0, no step", "1.25": "beta 1.25"}


def rows(path):
    return [json.loads(l) for l in path.read_text().splitlines()]


def reading(a, b):
    if a >= .015 and b >= .015: return "supported"
    if a <= .005 and b <= .005: return "refuted"
    return "undecided"


def gate():
    got = {(r["section"], r["beta"], r["seed"]): r for s in SECTIONS for r in rows(OUT / f"gate_{s}.jsonl")}
    old = {(r["section"], r["beta"], r["seed"]): r for r in rows(RESULTS / "heldout_junction_forecast.jsonl")}
    moved = [(k, name) for k, r in got.items()
             for name, a, b in [("D", r["D"], old[k]["D"])] +
             [(f"gap {c}", r["gaps"][c][f], old[k]["gaps"][c][i]) for c in r["gaps"] for i, f in enumerate(("mean", "spread"))]
             if abs(a - b) > .5e-5 + 1e-9]
    print("| target beta | seed | D, A | D, B | reading | bar | result |\n|---:|---:|---:|---:|---|---|---|")
    passed = []
    for bt, ts in ((2, 98), (2, 100), (0, 98), (0, 100)):
        a, b = (got[s, bt, ts]["D"] for s in SECTIONS)
        r = reading(a, b)
        ok = (r == "supported") == (bt == 2)
        passed.append(ok)
        print(f"| {bt} | {ts} | {a:+.4f} | {b:+.4f} | {r} | {'supported' if bt == 2 else 'not supported'} | "
              f"{'passed' if ok else 'missed'} |")
    print(f"\nRows checked against the forecast: {len(got)}. Values off at 5 decimals: {len(moved)}.")
    for m in moved: print("moved:", m)
    print(f"Gate: {'passed' if all(passed) else 'missed'}, {sum(passed)} of {len(passed)}.")
    return 0 if all(passed) and not moved else 1


def manuscript():
    got = {s: rows(OUT / f"manuscript_{s}.jsonl")[0] for s in SECTIONS}
    print("| section | candidate | decides | gap | spread | seed 11 | 12 | 13 | 14 | 15 |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for s, r in got.items():
        for c in ("0", "1e-09", "1", "1.25", "2"):
            if c not in r["gaps"]: continue
            g = r["gaps"][c]
            print(f"| {s} | {NAMES[c]} | {'yes' if c in ('1e-09', '1', '2') else 'no'} | {g['mean']:.4f} | {g['spread']:.4f} | "
                  + " | ".join(f"{v:.4f}" for v in g["seeds"]) + " |")
    print("\n| section | D | D, seed 11 | 12 | 13 | 14 | 15 | lowest gap | reference bits |\n|---|---:|---:|---:|---:|---:|---:|---|---:|")
    for s, r in got.items():
        g = r["gaps"]
        each = [g["1e-09"]["seeds"][i] - min(g["1"]["seeds"][i], g["2"]["seeds"][i]) for i in range(5)]
        best = min(g, key=lambda c: g[c]["mean"])
        print(f"| {s} | {r['D']:+.4f} | " + " | ".join(f"{v:+.4f}" for v in each) +
              f" | {g[best]['mean']:.4f}, {NAMES[best]} | {r['ref_bits']:.4f} |")
    print(f"\nVerdict: {reading(got['A']['D'], got['B']['D'])}.")
    return 0


if __name__ == "__main__":
    sys.exit({"gate": gate, "manuscript": manuscript}[sys.argv[1]]())
