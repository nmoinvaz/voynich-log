"""Score the frozen line interiors after replaying both controls."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t874_gate as g


def test(name, clean):
    items = list(g.sample(name, clean))
    rows = g.margins(items)
    w = g.distribution(rows)
    x = sum(words[-1].endswith("m") for _, words in items)
    other = sum(word.endswith("m") for _, words in items for word in words[:-1])
    n = sum(r[2] for r in rows)
    g.require(x+other == sum(r[3] for r in rows), "event totals")
    expected = sum(Fraction(k, m+1) for key, _, m, k in rows)
    mass = sum(w)
    g.require(sum(i*v for i, v in enumerate(w)) == expected*mass, "expectation")
    tail = sum(w[x:])
    call = 20*tail <= mass
    g.require(w[x] > 0 and call == (x >= g.cutoff(w)), "support and cutoff")
    return (name, "clean" if clean else "all", x, len(rows), f"{x/len(rows):.7f}", other, n,
            f"{other/n:.7f}", f"{float(expected):.5f}", f"{tail/mass:.10g}", int(call))


def main():
    g.require(g.gate(True), "untestable")
    result = [test(name, clean) for clean in (False, True) for name in g.FROZEN]
    g.save("score", "reading sample X lines penultimate_rate earlier_m earlier_slots earlier_rate "
           "expected_X upper_p positive", result)
    print(*result, sep="\n")
    print(("refuted", "undecided", "supported")[sum(row[-1] for row in result[:2])])


if __name__ == "__main__":
    main()
