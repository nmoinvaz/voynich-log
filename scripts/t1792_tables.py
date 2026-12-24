"""The beside tables of results/t1792, from gate.json.
Usage: python3.14 -B -s scripts/t1792_tables.py"""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "results/t1792"
MODELS = ("combined", "copying", "junction")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---|" + "---:|" * (len(head) - 1)] + \
           ["| " + " | ".join(map(str, row)) + " |" for row in rows] + [""]


def main():
    d = json.loads((OUT / "gate.json").read_text())
    targets = [(s, label, r) for s in ("B", "A") for label, r in d["sections"][s]["targets"].items()]
    md = ["# T1792 gate tables", "", "## Fit: mean tune misses over seeds 1 to 3", ""]
    md += table(["beta, c"] + [f"{s} {label}" for s, label, _ in targets],
                [[cell] + [f"{r['fit'][cell]:.2f}" for _, _, r in targets] for cell in targets[0][2]["fit"]])
    for s, label, r in targets:
        picked = ", ".join(f"{m} ({r['chosen'][m][0]}, {r['chosen'][m][1]})" for m in MODELS)
        count = r["by_hash_seed"]["0"]["missed_seeds_of_5"]
        md += [f"## {s}, {label} target: seeds of 11 to 15 missing each trait", "", f"Picked: {picked}.", ""]
        md += table(["trait", "half", *MODELS],
                    [[f"`{k}`", "tune" if k in d["tune"] else "test", *(count[m][k] for m in MODELS)]
                     for k in d["tune"] + d["test"]])
    md += ["## Spread of `sens_ordre_des_mots_ecart` over hash seeds 0 to 4", ""]
    rows = []
    for s in ("B", "A"):
        sens = d["sections"][s]["sens_by_hash_seed"]
        spread = [max(v) - min(v) for v in ([sens[k][t] for k in sens] for t in sens["0"])]
        rows.append([s, len(spread), f"{sum(spread) / len(spread):.4f}", f"{max(spread):.4f}"])
    md += table(["section", "texts", "mean max - min", "largest max - min"], rows)
    md += table(["target"] + [f"seed {k}" for k in range(5)],
                [[f"{s} {label}"] + [f"{'/'.join(str(r['by_hash_seed'][str(k)]['M'][m]) for m in MODELS)} "
                                     f"{r['verdicts_by_hash_seed'][k]}" for k in range(5)] for s, label, r in targets])
    (OUT / "tables.md").write_text("\n".join(md))


if __name__ == "__main__":
    main()
