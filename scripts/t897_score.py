"""Compare conditional target counts with the exact within-stratum null."""
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t897_gate as g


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
    results, calls = [], []
    for name in g.FROZEN:
        for arm in ("last", "first", "T653", "no_shifts"):
            cells = g.margins(g.records(data, name, arm), True)
            row, p = summarize(cells)
            results.append((name, arm, *row))
            if arm == "last":
                calls.append(p <= Fraction(1, 20))
    print("lines, T653, shifted", len(data), sum(r[3] for r in data), sum(r[4] for r in data))
    verdict = "supported" if calls[0] else "refuted"
    g.save("score", "reading arm cells targets controls target_flags control_flags informative "
           "matched_targets matched_controls matched_target_flags matched_control_flags expected MH upper_p",
           results)
    g.save("decision", "verdict", [(verdict,)])
    print(*results, verdict, sep="\n")


if __name__ == "__main__":
    main()
