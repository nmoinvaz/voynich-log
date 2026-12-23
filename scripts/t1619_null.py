"""Width of each class's GC2a null and the |D| it takes to pass. No observed D is computed.

Written after the control, to explain it. It decides nothing.
Usage: t1619_null.py DL [--out DIR]
"""
import statistics
import sys
from pathlib import Path

import t1619


def needed(null, level):
    """|D| must exceed this for the two-sided p to be at or below level."""
    at_most = int(level * (1 + len(null)) + t1619.t1600.EPS) - 1
    return sorted(map(abs, null), reverse=True)[at_most]


def main():
    args = sys.argv[1:]
    stored = t1619.ROOT / "results" / "t1619"
    out = stored
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    lines, lists = t1619.checked_pairs(args[0], stored, "GC2a")
    null = t1619.null_of(lines, lists, t1619.DECIDING)
    level = t1619.ALPHA / len(lists)
    data = {key: {"sd": statistics.pstdev(null["all", key]), "needed": needed(null["all", key], level)}
            for key in lists}
    t1619.t1600.dump(out, "null.json", data)
    md = ["# T1619 null widths", "",
          "Written after the control. No observed D is computed. `Needed` is the |D| a class must exceed for a "
          f"two-sided p of {level:.6f} or less, from {t1619.DECIDING:,} shuffles.", "",
          "| Class | Null sd | Needed | Planted D over needed |", "|---|---:|---:|---:|"]
    md += [f"| `{key}` | {r['sd']:.4f} | {r['needed']:.4f} | {t1619.PLANT / r['needed']:.2f} |"
           for key, r in data.items()]
    (out / "null.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
