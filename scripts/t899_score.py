"""Compare conditional target counts with the exact within-stratum null."""
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t899_gate as g


def summarize(cells):
    rows = g.variable(cells)
    x = sum(cells[k][3] for k, a, b, d in rows)
    w = g.distribution(rows)
    mu = num = den = Fraction(0)
    dist = {0: 1}
    for key, a, b, d in rows:
        hit = cells[key][3]
        other = d-hit
        num += Fraction(hit*(b-other), a+b)
        den += Fraction(other*(a-hit), a+b)
        mu += Fraction(a*d, a+b)
        # Cross-check by choosing target slots from flags and unflagged words.
        nxt = g.Counter()
        for i in range(max(0, d-b), min(a, d)+1):
            m = comb(d, i)*comb(a+b-d, a-i)
            for j, v in dist.items():
                nxt[i+j] += v*m
        dist = nxt
    p = Fraction(sum(w[x:]), sum(w))
    check = Fraction(sum(v for i, v in dist.items() if i >= x), sum(dist.values()))
    g.require(w[x] and check == p and mu*sum(w) == sum(i*v for i,v in enumerate(w)), "tail or mean")
    ratio = f"{float(num/den):.6f}" if den else ("inf" if num else "NA")
    totals = [sum(r[j] for r in cells.values()) for j in range(4)]
    a, b, d, h = totals
    matched = [sum(r[j] for r in rows) for j in range(1, 4)]
    return (len(cells), a, b, h, d-h, len(rows), *matched[:2], x, matched[2]-x,
            f"{float(mu):.6f}", ratio, f"{float(p):.10g}"), p


def main():
    g.require(g.gate(True), "control-failed")
    toy, tail = summarize({0: [1, 3, 2, 1], 1: [3, 1, 2, 1]})
    g.require(tail == Fraction(3, 4) and toy[-2] == "1.000000", "tail and odds toy")
    data = g.inputs()
    pairs, counts = data
    coverage, agreement, results, calls = [], [], [], []
    for name in g.FROZEN:
        for family in "LP":
            c = counts[name, family]
            coverage.append((name, family, c["loci"], c["total"], *(c[k] for k in g.BREAKDOWN)))
        cells = g.margins(g.records(data, name), True)
        row, p = summarize(cells)
        results.append((name, *row))
        calls.append(p <= Fraction(1, 20))
    for i, kind in enumerate("LP"):
        c = g.Counter(("?" in a, "?" in b) for _, fam, (a, b) in pairs if fam == kind)
        both = c[True, True]
        a, b = c[True, False], c[False, True]
        g.require((a+both, b+both) == tuple(r[4+i] for r in results), "flags")
        g.require(all(r[2+i] == sum(c.values()) for r in results), "slot counts")
        agreement.append((kind, sum(c.values()), both, a, b, c[False, False]))
    verdict = ("refuted", "undecided", "supported")[sum(calls)]
    g.save("coverage", "reading family loci eligible "+" ".join(g.BREAKDOWN), coverage)
    g.save("agreement", "family slots both ZL_only IT_only neither", agreement)
    g.save("score", "reading cells labels running label_flags running_flags informative "
           "matched_labels matched_running matched_label_flags matched_running_flags expected MH upper_p",
           results)
    g.save("decision", "scope verdict", [("exploratory", verdict)])
    print(*coverage, *agreement, *results, verdict, sep="\n")


if __name__ == "__main__":
    main()
