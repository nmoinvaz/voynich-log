"""Post hoc ZL baseline check. Keep separate from the T635 decision."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t635_adjacent import expected, original


def split(lang, mutate):
    d = original.load(lang)
    observed = d.counts(*d.pairs(d.order()), "F")
    cells = np.ix_(d.galid, d.galid)
    full = int(observed["all"][cells].sum())
    inner = int(observed["within"][cells].sum())
    within_mean = expected(d)[cells].sum()
    pages = defaultdict(list)
    for page, gallows, pos in zip(d.page, d.gal, d.pos, strict=True):
        pages[page].append((bool(gallows), int(pos)))
    all_mean = direct_mean = Fraction()
    direct_count = 0
    for rows in pages.values():
        n = len(rows)
        k = sum(g for g, _ in rows)
        all_mean += Fraction(k*(k-1), n)
        for j, (lower, pos) in enumerate(rows):
            if lower and (pos == 0) != mutate:
                direct_count += int(j > 0 and rows[j-1][0])
                direct_mean += Fraction(sum(g for i, (g, _) in enumerate(rows) if i != j), n)
    if full-inner != direct_count or abs(float(all_mean-direct_mean)-within_mean) > 1e-9:
        raise ValueError("ZL boundary subtraction disagrees with enumeration")
    for group, count, reference in (("All", full, float(all_mean)), ("Within", inner, within_mean),
                                    ("Across", direct_count, float(direct_mean))):
        print(f"| {lang} | {group} | {count} | {reference:.3f} | {count/reference:.3f} | {count-reference:+.3f} |")


if __name__ == "__main__":
    print("# ZL gallows pairs by paragraph boundary, post hoc\n")
    print("| Section | Pairs | Observed | Expected | O/E | Observed minus expected |")
    print("|---|---|---:|---:|---:|---:|")
    for lang in "AB":
        split(lang, "--mutate=position" in sys.argv)
