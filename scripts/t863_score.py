"""Test first-word o within labels on the frozen inventories."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t863_gate as g


def test(name, arm, sample):
    rows = g.margins(sample)
    w = g.weights(rows)
    flags = [tuple(word.startswith("o") for word in words) for words, _ in sample.values()]
    x = g.score(flags)
    later = sum(sum(seq[1:]) for seq in flags)
    slots = sum(n-1 for n, k in rows)
    g.require(x+later == sum(k for n, k in rows), "o total")
    mass = sum(w)
    expected = sum(Fraction(k, n) for n, k in rows)
    g.require(expected*mass == sum(i*v for i, v in enumerate(w)), "expected count")
    tail = sum(w[x:])
    call = x >= g.cutoff(w)
    g.require(w[x] > 0 and call == (20*tail <= mass), "tail")
    return (name, arm, x, len(rows), f"{x/len(rows):.6f}", later, slots, f"{later/slots:.6f}",
            f"{float(expected):.5f}", f"{tail/mass:.10g}", int(call))


def main():
    g.require(g.gate(True), "untestable")
    coverage, scores = [], []
    samples = {}
    for name in g.TARGETS:
        keep, loss = g.sample(name)
        samples[name] = keep
        coverage.append((name, len(keep)+sum(loss.values()), loss["duplicate"], loss["short"],
                         loss["ineligible"], len(keep), sum(0 < k < n for n, k in g.margins(keep))))
    a, b = samples.values()
    common = {k for k in a.keys() & b.keys() if a[k][0] == b[k][0]}
    for name, keep in samples.items():
        scores.append(test(name, "all", keep))
        scores.append(test(name, "clean", {k: v for k, v in keep.items() if not v[1]}))
        scores.append(test(name, "shared", {k: v for k, v in keep.items() if k in common}))
    g.require(scores[2][2:] == scores[5][2:], "shared sequences")
    g.save("coverage", "reading keys duplicate under_two invalid kept mixed", coverage)
    g.save("score", "reading arm X labels first_share later_o later_slots later_share "
           "expected_X upper_p positive", scores)
    print(*coverage, *scores, sep="\n")
    print(("refuted", "undecided", "supported")[sum(r[-1] for r in scores if r[1] == "all")])


if __name__ == "__main__":
    main()
