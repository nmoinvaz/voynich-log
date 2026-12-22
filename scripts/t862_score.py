"""Compare disagreement rates at matched plume and loop sites."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t862_gate as g


def main():
    g.require(g.gate(True), "untestable")
    lang, a, b = g.inputs()
    fields = "union unpaired comma unequal equal words readable matched with_site"
    coverage, scores, detail = [], [], []
    for arm in ("AB", "A", "B", "clean"):
        counts, pages = g.collect(lang, a, b, arm, split=True)
        g.require((counts, pages) == g.collect(lang, b, a, arm, split=True), "reader symmetry")
        coverage.append((arm, *(counts[k] for k in fields.split())))
        rows = g.margins(pages)
        if arm == "AB":
            g.save("margins", "page plume loop total_flags", rows, True)
        w = g.distribution(rows)
        x = y = p = l = 0
        expected = Fraction()
        for pg, n, m, d in rows:
            u, v = pages[pg]["dP"], pages[pg]["dL"]
            g.require(u+v == d and u <= n and v <= m, "flag accounting")
            expected += Fraction(n*d, n+m)
            x, y, p, l = x+u, y+v, p+n, l+m
            detail.append((arm, pg, n, m, u, v))
        mass = sum(w)
        g.require(expected*mass == sum(i*v for i, v in enumerate(w)), "expected count")
        tail = sum(w[x:])
        call = x >= g.cutoff(w)
        g.require(w[x] > 0 and call == (20*tail <= mass), "tail")
        scores.append((arm, len(rows), x, p, f"{x/p:.6f}", y, l, f"{y/l:.6f}",
                       f"{float(expected):.5f}", f"{tail/mass:.10g}", int(call)))
    g.save("coverage", "arm "+fields, coverage)
    g.save("pages", "arm page plume loop plume_flags loop_flags", detail)
    g.save("score", "arm pages X plume rate_P Y loop rate_L expected_X upper_p positive", scores)
    print(*coverage, *scores, sep="\n")
    print("supported" if scores[0][-1] else "refuted")


if __name__ == "__main__":
    main()
