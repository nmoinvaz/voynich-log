"""T1688: prints the README tables from results/t1688/*.json. Reads outputs only; computes no new value.

Usage: t1688_report.py [DIR]
"""
import json
import sys
from pathlib import Path

DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "results" / "t1688"
FILES = ("ZL3b", "IT2a")


def load(kind, name):
    return json.loads((DIR / f"{kind}_{name}.json").read_text(encoding="utf-8"))


def p(v):
    return "< .0001" if v <= 1.0001e-4 else f"{v:.4f}"


def main():
    for name in FILES:
        score, cells = load("score", name), load("cells", name)
        gates = (load("forecast", name), load("control", name), load("null_arm", name), load("calibration", name))
        print(f"## {name}\n")
        print(f"verdict field: {score['verdict']}\n")
        print("| Gate | Result |\n|---|---|")
        print(f"| forecast | {gates[0]['above_q99']} of {gates[0]['copies']} (null q99 {gates[0]['null_q99']:.3f}, "
              f"plant min {gates[0]['planted_min']:.3f} median {gates[0]['planted_median']:.3f}) |")
        print(f"| control | {gates[1]['above_q99']} of 20 (min {min(gates[1]['draws']):.3f}, max {max(gates[1]['draws']):.3f}) |")
        print(f"| null arm | {gates[2]['above_q99']} of 20 (min {min(gates[2]['draws']):.3f}, max {max(gates[2]['draws']):.3f}) |")
        c = gates[3]
        print(f"| calibration | ratio of means {c['ratio_of_means']:.3f}, q05 {c['ratio_q05']:.3f}, q95 {c['ratio_q95']:.3f} |\n")
        for variant, rows in score["variants"].items():
            shape = score["shape"][variant]
            print(f"### {variant}: {shape['cells']} cells, V {shape['V_sum']:.1f} keyed, "
                  f"{shape['V_sum_without_keys']:.1f} without\n")
            print("| Group | Cells | Mean z² keyed | x | p | Mean z² without | x0 | p0 | x / x0 | Keyed null q99 |")
            print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for k, r in rows.items():
                ratio = "" if r["ratio"] is None else f"{r['ratio']:.3f}"
                print(f"| {k} | {r['cells']} | {r['with_keys']['observed']:.3f} | {r['excess']:.3f} | "
                      f"{p(r['with_keys']['p'])} | {r['without_keys']['observed']:.3f} | {r['excess_without']:.3f} | "
                      f"{p(r['without_keys']['p'])} | {ratio} | {r['with_keys']['null_q99']:.3f} |")
            print()
        print("### neighbors alone (statistic without keys on redeals within keyed strata)\n")
        print("| Group | Mean | q99 | Max |\n|---|---:|---:|---:|")
        for k, r in score["neighbors_alone"].items():
            print(f"| {k} | {r['mean']:.3f} | {r['q99']:.3f} | {r['max']:.3f} |")
        print("\n### T1679's design (all mid-line twin tokens, no keys)\n")
        print("| Group | Cells | Mean z² | p | Null q99 |\n|---|---:|---:|---:|---:|")
        for k, r in score["t1679_design_not_deciding"].items():
            print(f"| {k} | {r['cells']} | {r['observed']:.3f} | {p(r['p'])} | {r['null_q99']:.3f} |")
        big = sum(abs(c["z"]) > 2 for c in score["cells"])
        print(f"\ncells with |z| above 2 with keys: {big} of {len(score['cells'])}; "
              f"without keys: {sum(abs(c['z_without_keys']) > 2 for c in score['cells'])}\n")


if __name__ == "__main__":
    main()
