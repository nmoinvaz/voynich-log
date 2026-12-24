"""T1778: share of all rankings of n glyphs whose Spearman rho against a fixed ranking reaches .6. No data.
Usage: python3.14 -B -s scripts/t1778_chance.py"""
import itertools

for n in range(5, 11):
    limit = .4 * n * (n * n - 1) / 6  # rho >= .6 is sum d^2 <= limit
    hits = total = 0
    for p in itertools.permutations(range(n)):
        hits += sum((i - j) ** 2 for i, j in enumerate(p)) <= limit + 1e-9
        total += 1
    print(f"| {n} | {hits / total:.3f} |")
