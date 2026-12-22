"""T947: class edges per cell under T940's reading (ch/sh units, cut by count before), with cut and summation-order variants."""
import csv, sys
from collections import Counter
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
import t947_recount as T

OUT = T.OUT
CFG = dict(filt="az", apos="keep", pages="num")
summary = []
for ed, fn in T.FILES.items():
    c = T.parse(T.DL / fn, **CFG)
    for lg in "AB":
        lab = f"{ed}-{lg}"
        words = c[lg]
        types = sorted(set(words))
        tg = [(t, T.glyphs_chsh(t)) for t in types]
        tg = [g for t, g in tg if len(g) >= 4]
        tabs = {}
        for cut in ("before", "mid", "after"):
            cls, table = T.slot_classes(tg, cut)
            tabs[cut] = (cls, table)
        # summation order of a length-first, column-second pass
        pos, tot, first = {}, {}, {}
        byl = {}
        for ti, g in enumerate(tg):
            byl.setdefault(len(g), []).append(g)
        for ti, g in enumerate(tg):
            for i, x in enumerate(g):
                first.setdefault(x, (ti, i))
        for L in sorted(byl):
            for j in range(L):
                for g in byl[L]:
                    x = g[j]
                    pos[x] = pos.get(x, 0.) + (j + .5) / L
                    tot[x] = tot.get(x, 0) + 1
        n = sum(tot.values()); cum = 0; alt = {}
        for g in sorted(pos, key=lambda g: (pos[g] / tot[g], first[g])):
            alt[g] = min(4, int(cum * 5 / n)); cum += tot[g]
        cb = tabs["before"][0]
        same_order = all(alt[g] == cb[g] for g in cb)
        diff_mid = [g for g in cb if cb[g] != tabs["mid"][0][g]]
        diff_after = [g for g in cb if cb[g] != tabs["after"][0][g]]
        sizes = Counter()
        for g, k, mp, c_ in tabs["before"][1]:
            sizes[c_] += k
        with open(OUT / f"edges_{lab}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["glyph", "occurrences", "mean_rel_pos", "class_before", "class_mid", "class_after"])
            for g, k, mp, c_ in tabs["before"][1]:
                w.writerow([g, k, f"{mp:.4f}", c_, tabs["mid"][0][g], tabs["after"][0][g]])
        # first glyph of each class and its mean position = the edge
        edges = []
        for k in range(5):
            gs = [t for t in tabs["before"][1] if t[3] == k]
            edges.append(f"{gs[0][0]}@{gs[0][2]:.3f}" if gs else "-")
        summary.append([lab, len(tabs["before"][1]), "/".join(str(sizes[k]) for k in range(5)), n, " ".join(edges),
                        same_order, " ".join(diff_mid), " ".join(diff_after)])
        print(summary[-1])
with open(OUT / "edges_summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cell", "glyphs", "class_sizes_before_cut", "occurrences", "first_glyph_of_each_class@mean_pos",
                "same_membership_when_summed_by_length_then_column", "glyphs_moving_under_mid_cut", "glyphs_moving_under_after_cut"])
    w.writerows(summary)
