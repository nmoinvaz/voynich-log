#!/usr/bin/env python3
"""Post hoc, decides nothing: how far GC2a's o / qo pass depends on the draws of the null.

usage: t1640_posthoc.py DL [OUT]
"""
import ctypes
import os
import sys
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1615  # noqa: E402
import t1640  # noqa: E402

SEEDS = 100


def main():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)  # below normal
    pages = t1640.read(sys.argv[1], "GC2a")
    pairs = t1615.twin_pairs(t1640.select(pages, "main"))["o_qo"]
    rows, table = {}, ["# T1640 post hoc: `o` / `qo` on GC2a against other null draws", "",
                       f"{SEEDS} nulls of {t1615.SHUFFLES:,} line orders, seeds `1640:posthoc:0` to "
                       f"`:{SEEDS - 1}`. Run after the score. It changes no verdict.", "",
                       "| Opening lines | D | Nulls with D above q99 | Line orders at or above D | p | Std error |",
                       "|---|---:|---:|---:|---:|---:|"]
    for rule, label in (("main", "`<%>` or `@` (deciding)"), ("tag", "`<%>` only")):
        used = t1640.select(pages, rule)
        values = t1615.line_values(used, t1615.coefficients(t1640.recount(used, pairs)))
        d = t1615.statistic(values)
        passes = above = 0
        for i in range(SEEDS):
            n = t1615.null(values, f"1640:posthoc:{i}")
            passes += d > n[t1615.Q99]
            above += len(n) - bisect_left(n, d)
        total = SEEDS * t1615.SHUFFLES
        p = above / total
        rows[rule] = {"D": d, "seeds": SEEDS, "seeds_passing_q99": passes, "at_or_above": above,
                      "orders": total, "p": p}
        table.append(f"| {label} | {d:+.4f} | {passes}/{SEEDS} | {above}/{total} | {p:.4f} | "
                     f"{(p * (1 - p) / total) ** 0.5:.4f} |")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else t1640.ROOT / "results" / "t1640"
    t1615.write(out, "posthoc", rows, table)
    print("\n".join(table))


if __name__ == "__main__":
    main()
