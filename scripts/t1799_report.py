"""T1799 gate and verdict tables from results/t1799/*.jsonl.

gate: the gate's readings and bars, and its rows against results/heldout_junction_swap_forecast.jsonl, line for line.
manuscript: every candidate's gap, D, D seed by seed, the verdict, and T1798 beside.
Usage: python3.14 -B -s scripts/t1799_report.py gate|manuscript"""
import json, sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
OUT = RESULTS / "t1799"
SECTIONS = "AB"
CANDS = ("1e-09", "1", "2")
NAMES = {"1e-09": "redraw only", "1": "beta 1", "2": "beta 2"}
SEEDS = range(21, 26)


def rows(path):
    return [json.loads(l) for l in path.read_text().splitlines()]


def reading(a, b):
    if a >= .015 and b >= .015: return "supported"
    if a <= .005 and b <= .005: return "refuted"
    return "undecided"


def gate():
    new = [l for s in SECTIONS for l in (OUT / f"gate_{s}.jsonl").read_text().splitlines()]
    old = (RESULTS / "heldout_junction_swap_forecast.jsonl").read_text().splitlines()
    key = lambda l: (lambda r: (r["section"], r["beta"], r["seed"]))(json.loads(l))
    a, b = {key(l): l for l in new}, {key(l): l for l in old}
    moved = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    got = {k: json.loads(l) for k, l in a.items()}
    print("| target beta | seed | D, A | D, B | reading | bar | result |\n|---:|---:|---:|---:|---|---|---|")
    passed = []
    for bt, ts in ((2, 98), (2, 100), (0, 98), (0, 100)):
        da, db = (got[s, bt, ts]["D"] for s in SECTIONS)
        r = reading(da, db)
        ok = (r == "supported") == (bt == 2)
        passed.append(ok)
        print(f"| {bt} | {ts} | {da:+.4f} | {db:+.4f} | {r} | {'supported' if bt == 2 else 'not supported'} | "
              f"{'passed' if ok else 'missed'} |")
    print(f"\nRows run: {len(new)}, in the forecast: {len(old)}. Rows that differ: {len(moved)}.")
    for k in moved: print("moved:", k)
    print(f"Gate: {'passed' if all(passed) else 'missed'}, {sum(passed)} of {len(passed)}.")
    return 0 if all(passed) and not moved else 1


def manuscript():
    got = {s: rows(OUT / f"manuscript_{s}.jsonl")[0] for s in SECTIONS}
    before = {s: rows(RESULTS / "t1798" / f"manuscript_{s}.jsonl")[0] for s in SECTIONS}
    print("| section | candidate | gap | spread | " + " | ".join(f"seed {s}" for s in SEEDS) + " | T1798 gap |")
    print("|---|---|---:|---:|" + "---:|" * 6)
    for s, r in got.items():
        for c in CANDS:
            g = r["gaps"][c]
            print(f"| {s} | {NAMES[c]} | {g['mean']:.4f} | {g['spread']:.4f} | "
                  + " | ".join(f"{v:.4f}" for v in g["seeds"]) + f" | {before[s]['gaps'][c]['mean']:.4f} |")
    print("\n| section | D | " + " | ".join(f"seed {s}" for s in SEEDS) + " | reference bits | T1798 D |")
    print("|---|---:|" + "---:|" * 7)
    for s, r in got.items():
        g = r["gaps"]
        each = [g["1e-09"]["seeds"][i] - min(g["1"]["seeds"][i], g["2"]["seeds"][i]) for i in range(5)]
        print(f"| {s} | {r['D']:+.4f} | " + " | ".join(f"{v:+.4f}" for v in each)
              + f" | {r['ref_bits']:.4f} | {before[s]['D']:+.4f} |")
    print(f"\nD unrounded: A {got['A']['D']:+.9f}, B {got['B']['D']:+.9f}.")
    print(f"Verdict: {reading(got['A']['D'], got['B']['D'])}.")
    return 0


if __name__ == "__main__":
    sys.exit({"gate": gate, "manuscript": manuscript}[sys.argv[1]]())
