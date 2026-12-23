"""Judge T225's A and B grid under the reviewed code's convention for the unstated steps."""
import argparse
import csv
import math
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1314_count as c  # noqa: E402

N_T225 = 3
N_MINE = 1000
JUDGED = dict(c.BASE, unread="drop", folios="rv")
# one unstated step back to the plan's guess or another natural reading
REVERTS = {
    "unread_breaks": dict(unread="break"),
    "unread_kept": dict(unread="keep"),
    "fros_included": dict(folios="all"),
    "all_loci": dict(loci="all"),
    "comma_joins": dict(comma="join"),
    "gap_joins": dict(gap="join"),
    "raw_eva": dict(glyphs="eva"),
    "near_identical": dict(near=0),
    "near_two": dict(near=2),
    "shuffle_page": dict(shuffle="page"),
    "shuffle_line": dict(shuffle="line"),
}
# (a0b0, a0b1, a0b2, a1b0, a1b1, a1b2, a2b0, a2b1, a2b2), results/t225.md lines 10 and 11
T225 = {
    "A": (9034, 10, [.079, .106, .117, .118, .141, .133, .119, .142, .076]),
    "B": (19539, 11, [.186, .208, .210, .235, .239, .181, .174, .154, .090]),
}
DECIDING = {"A": [(0, 0), (1, 1), (2, 1), (1, 0)], "B": [(0, 0), (1, 0), (1, 1), (0, 1)]}
BEST = {"A": ("a2b1", ["a2b1", "a1b1"]), "B": ("a1b1", ["a1b1"])}
# step, plan's guess, reviewed convention, where, reverting variants
STEPS = [
    ("loci", "paragraph loci", "paragraph loci", "scripts/t130_133.py:15", ["all_loci"]),
    ("pages", "every page with $L", "folio pages only, so fRos ($L=B) is left out",
     "scripts/t130_133.py:13", ["fros_included"]),
    ("unreadable words", "form no pair and break adjacency",
     "dropped, and the words on both sides are paired", "scripts/t130_133.py:20",
     ["unread_breaks", "unread_kept"]),
    ("comma", "splits words", "splits words", "scripts/t130_133.py:19", ["comma_joins"]),
    ("<->", "splits words", "splits words", "scripts/t130_133.py:17", ["gap_joins"]),
    ("glyph units", "cth ckh cph cfh ch sh are one glyph", "the same", "scripts/song_check.py:22",
     ["raw_eva"]),
    ("near copy", "edit distance 0 or 1 in glyphs", "the same",
     "scripts/anomaly_map.py:20 scripts/t225_grid.py:19", ["near_identical", "near_two"]),
    ("null", "1000 shuffles of second members, seed 1314",
     "3 shuffles of second members, seeds 0 1 2", "scripts/mx.py:213 scripts/t225_grid.py:20",
     ["shuffle_page", "shuffle_line"]),
]


def name(cell):
    return f"a{cell[0]}b{cell[1]}"


def replay(pages, opt):
    """Excess per cell with shuffles seeded 0, 1 and 2, as the reviewed code draws them."""
    text = c.Text(pages, opt)
    first, second = text.pairs(text.pages)
    out = []
    for core in text.cores:
        x = [core[u] * len(text.words) for u in first]
        y = [core[v] for v in second]
        hx, hy = c.entropy(x), c.entropy(y)
        base = 0
        for seed in range(N_T225):
            order = list(range(len(y)))
            random.Random(seed).shuffle(order)
            base += hx + hy - c.entropy([i + y[j] for i, j in zip(x, order)])
        out.append(hx + hy - c.entropy([i + j for i, j in zip(x, y)]) - base / N_T225)
    return out


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--data", default=os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    sections = c.read_pages(args.data, JUDGED)
    counts, checks, ties, judged = [], [], [], {}
    for sec in "AB":
        t225_pairs, line, values = T225[sec]
        n, res = c.run(sections[sec], JUDGED, N_MINE, 1314)
        seeded = replay(sections[sec], JUDGED)
        judged[sec] = (n, [r[3] for r in res])
        checks.append([f"pairs {sec}", t225_pairs, n, 0, "pass" if n == t225_pairs else "FAIL",
                       "yes", "", f"results/t225.md:{line}"])
        for cell, (mi, mean, sd, excess, _), old, rep in zip(c.CELLS, res, values, seeded):
            tol = 3 * sd * math.sqrt(1 / N_T225 + 1 / N_MINE) + 0.0005
            where = f"results/t225.md:{line}"
            if cell in DECIDING[sec]:
                where += " findings.csv:224"
            checks.append([f"{sec} {name(cell)}", f"{old:+.3f}", f"{excess:+.6f}", f"{tol:.6f}",
                           "pass" if abs(excess - old) <= tol else "FAIL",
                           "yes" if cell in DECIDING[sec] else "no", f"{rep:+.6f}", where])
            counts.append(["judged", sec, *cell, n, f"{mi:.6f}", f"{mean:.6f}", f"{sd:.6f}",
                           f"{excess:.6f}"])
        best = name(c.CELLS[max(range(9), key=lambda i: res[i][3])])
        old_best, allowed = BEST[sec]
        checks.append([f"best cell {sec}", old_best, best, "|".join(allowed),
                       "pass" if best in allowed else "FAIL", "yes",
                       name(c.CELLS[max(range(9), key=seeded.__getitem__)]),
                       f"results/t225.md:{line} findings.csv:224"])
        wins = Counter()
        for start in range(0, N_MINE - N_MINE % N_T225, N_T225):
            three = [r[0] - math.fsum(r[4][start:start + N_T225]) / N_T225 for r in res]
            wins[name(c.CELLS[max(range(9), key=three.__getitem__)])] += 1
        total = sum(wins.values())
        ties += [[sec, cell, k, f"{k / total:.4f}"] for cell, k in sorted(wins.items())]

    near_b = judged["B"][1]
    checks.append(["B a1b1 minus a1b0 (caveat: within 0.004)", "0.004",
                   f"{near_b[4] - near_b[3]:.6f}", "0.004",
                   "pass" if abs(near_b[4] - near_b[3]) <= 0.0045 else "FAIL", "no", "",
                   "findings.csv:224"])
    for label, value in [("model 4 best a1b0", "+0.402"), ("model 4 a0b0", "+0.188"),
                         ("Latin best a0b0", "+0.353"), ("Timm best a0b0", "+0.058")]:
        checks.append([label, value, "", "", "out of scope", "no", "", "findings.csv:224"])

    effects = {}
    for step, change in REVERTS.items():
        opt = dict(JUDGED, **change)
        secs = c.read_pages(args.data, opt)
        for sec in "AB":
            n, res = c.run(secs[sec], opt, 200, 1314)
            base_n, base = judged[sec]
            delta = [r[3] - b for r, b in zip(res, base)]
            fails = [name(cell) for cell, r, ref, b in zip(c.CELLS, res, T225[sec][2], range(9))
                     if cell in DECIDING[sec]
                     and abs(r[3] - ref) > 3 * r[2] * math.sqrt(1 / N_T225 + 1 / 200) + 0.0005]
            effects[step, sec] = (n - base_n,
                                  f"{max(delta, key=abs):+.4f}",
                                  name(c.CELLS[max(range(9), key=lambda i: res[i][3])]),
                                  " ".join(fails))
            for cell, (mi, mean, sd, excess, _) in zip(c.CELLS, res):
                counts.append([step, sec, *cell, n, f"{mi:.6f}", f"{mean:.6f}", f"{sd:.6f}",
                               f"{excess:.6f}"])

    write(os.path.join(args.out, "counts.csv"),
          "variant section a b pairs mi null_mean null_sd excess".split(), counts)
    write(os.path.join(args.out, "checks.csv"),
          "name T225 recount tolerance pass deciding replay_seeds_0_2 where".split(), checks)
    write(os.path.join(args.out, "unstated.csv"),
          ("step plan_guess reviewed_convention where alternative section pairs_change "
           "largest_excess_change best_cell deciding_cells_out").split(),
          [[*row[:4], alt, sec, *effects[alt, sec]]
           for row in STEPS for alt in row[4] for sec in "AB"])
    write(os.path.join(args.out, "best_in_3_draws.csv"),
          "section cell triples share".split(), ties)
    bad = [r[0] for r in checks if r[5] == "yes" and r[4] != "pass"]
    print("deciding failures:", ", ".join(bad) or "none")


if __name__ == "__main__":
    main()
