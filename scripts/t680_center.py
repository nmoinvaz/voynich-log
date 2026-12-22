"""Audit the expected number of flags at the last gap under two exchange scopes."""
from math import fsum, isclose, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t680_spaces import CLASSES, gc, mh, read, reference, row, table


def audit(name, records, mutation):
    sample = [g for _, final, g in records if not final]
    expected, pooled, totals = [], [], []
    for k, label in enumerate(CLASSES):
        groups = []
        for gaps in sample:
            group = [(j, mark) for j, glyph, mark in gaps if glyph == k]
            if group:
                groups.append((len(group), sum(mark for _, mark in group),
                               any(j == 1 for j, _ in group), any(j == 1 and flag for j, flag in group)))
        n, m, t, a = map(sum, zip(*groups))
        avg = t*m/n
        mean = fsum(count/size for size, count, target, _ in groups if target)
        var = fsum(count*(size-count)/size**2 for size, count, target, _ in groups if target)
        expected.append((mean, t-mean, m-mean, n-t-m+mean))
        pooled.append((avg+int(mutation), t-avg, m-avg, n-t-m+avg))
        totals.append((t, a, avg, mean, sqrt(var)))
        for tag, test in [("no-target", lambda size, target: not target),
                          ("singleton", lambda size, target: target and size == 1),
                          ("multiple", lambda size, target: target and size > 1)]:
            subset = [(size, count, target, hit) for size, count, target, hit in groups if test(size, target)]
            nt = sum(target for _, _, target, _ in subset)
            em = fsum(count/size for size, count, target, _ in subset if target)
            row(name, label, tag, len(subset), sum(g[0] for g in subset), sum(g[1] for g in subset),
                nt, sum(g[3] for g in subset), f"{nt*m/n:.4f}", f"{em:.4f}", f"{em-nt*m/n:+.4f}")
    if not isclose(mh(pooled), 1., abs_tol=1e-12):
        raise ValueError("pooled expectations did not balance")
    return name, totals, mh(pooled), mh(expected)


def main(repo, dl):
    print("# T680 · Post hoc check of the shuffled center")
    gc.shares.old.vx.setup(repo, dl)
    zl = repo / "voynich_20261028/data/ZL3b-n.txt"
    reference(zl, "")
    table("Source check", "Reading File-text Rosette Raw-locus All-separators P-separators A B A-final B-final")
    inputs = {"ZL3b": read("ZL3b", zl), "GC2a": read("GC2a", dl / "ivtff/GC2a-n.txt")}
    table("Line and class groups", "Reading Class Group Lines Gaps Marks Targets Hits Class-E Within-E Change")
    complete = [audit(k, v, "--mutate=center" in sys.argv) for k, v in inputs.items()]
    table("Expected marks at final gaps", "Reading Class Targets Hits Class-E Within-E Change Within-SD")
    for name, values, _, _ in complete:
        for label, (n, a, avg, mean, sd) in zip(CLASSES, values):
            row(name, label, n, a, f"{avg:.4f}", f"{mean:.4f}", f"{mean-avg:+.4f}", f"{sd:.4f}")
    table("Descriptive centered score", "Reading Marked Expected Difference SD Score")
    for name, values, _, _ in complete:
        hits = sum(v[1] for v in values)
        mean = fsum(v[3] for v in values)
        sd = sqrt(fsum(v[4]**2 for v in values))
        row(name, hits, f"{mean:.4f}", f"{hits-mean:+.4f}", f"{sd:.4f}", f"{(hits-mean)/sd:+.4f}")
    table("Odds ratios from expected tables", "Reading Class-only Within-line-class")
    for name, _, pooled, within in complete:
        row(name, f"{pooled:.6f}", f"{within:.6f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))
