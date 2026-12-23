"""How far the joint plant's D strays per copy from a clean +/-.03. Written after the score; decides nothing.

Usage: t1633_plant.py [--out DIR]
"""
import json
import statistics
import sys
from pathlib import Path

STORED = Path(__file__).resolve().parents[1] / "results" / "t1633"
PLANT = 0.03


def main():
    args = sys.argv[1:]
    out = Path(args[1]) if args[:1] == ["--out"] else STORED
    control = json.loads((STORED / "control.json").read_text())
    keys, sds = control["classes"], control["sd"]
    draws = control["arms"]["planted"]["draws"]
    low = min(draws, key=lambda d: d["Q"])
    md = ["# T1633 planted copies, class by class", "",
          "Written after the score. It decides nothing. `Signed D` is the planted sign times D over the 20 "
          "planted copies. A shuffle alone would scatter it by about the null sd.", "",
          f"Mean planted Q {statistics.fmean(d['Q'] for d in draws):.2f}. A clean plant of +/-.03 in every class "
          f"would average about {len(keys) + sum((PLANT / s) ** 2 for s in sds):.2f} (a forecast, not run). "
          f"Lowest copy: Q {low['Q']:.2f}, p {low['p']:.4f}.", "",
          "| Class | Null sd | SD of signed D | Lowest copy: sign | Lowest copy: D |", "|---|---:|---:|---:|---:|"]
    md += [f"| `{key}` | {sds[i]:.4f} | {statistics.pstdev(d['signs'][i] * d['D'][i] for d in draws):.4f} | "
           f"{low['signs'][i]:+d} | {low['D'][i]:+.4f} |" for i, key in enumerate(keys)]
    out.mkdir(parents=True, exist_ok=True)
    (out / "plant.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
