"""T057: which end-glyph x start-glyph cells carry the edge coupling (pointwise MI x share). Usage: t057_edge_cells.py REPO BIBLES WORK DL"""
import math, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    for L in "AB":
        pr = [(vx.glyphs(a)[-1], vx.glyphs(b)[0]) for r in vx.lines() if r["lang"] == L for a, b in zip(r["words"], r["words"][1:])]
        n = len(pr); a = Counter(x for x, _ in pr); b = Counter(y for _, y in pr); ab = Counter(pr)
        cells = sorted(((c / n * math.log2(c * n / (a[x] * b[y])), x, y, c, a[x] * b[y] / n) for (x, y), c in ab.items()), reverse=True)
        tot = sum(v for v, *_ in cells)
        print(f"\n**Voynich {L}** (total edge MI {tot:.3f} bits, {n:,} pairs)\n\n| Word ends in | Next starts with | Observed | Expected | Obs/Exp | Share of MI |\n|---|---|---:|---:|---:|---:|")
        for v, x, y, c, e in cells[:10]:
            print(f"| -{x} | {y}- | {c} | {e:.0f} | {c / e:.2f} | {v / tot:.0%} |")
        neg = sorted(((c / ((a[x] * b[y]) / n), x, y, c, a[x] * b[y] / n) for (x, y), c in ab.items() if a[x] * b[y] / n >= 40))[:5]
        print("Most avoided: " + ", ".join(f"-{x} {y}- {c} vs {e:.0f}" for r, x, y, c, e in neg))
