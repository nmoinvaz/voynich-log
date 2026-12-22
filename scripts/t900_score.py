"""Count edge marks after verifying the saved placement controls."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t900_gate as g


def measure(words):
    sizes = [n for w, n in words]
    counts = g.Counter(g.position(w) for w, n in words)
    x = counts["first"]+counts["last"]
    g.require(x == sum(w.startswith("?") or w.endswith("?") for w, n in words), "end count")
    weights = g.distribution(g.margins(sizes))
    p = Fraction(sum(weights[x:]), sum(weights))
    # Accumulate the tail directly by conditioning on the previous word.
    tails = [Fraction(1)]+[Fraction(0)]*x
    expected = Fraction(0)
    for n in sizes:
        q = Fraction(2, n)
        expected += q
        for i in range(x, 0, -1):
            tails[i] = (1-q)*tails[i]+q*tails[i-1]
    g.require(tails[x] == p and expected*sum(weights) == sum(i*v for i, v in enumerate(weights)),
              "tail or expectation")
    return (len(words), counts["first"], counts["inside"], counts["last"], x,
            f"{float(expected):.6f}", f"{float(p):.10g}"), p


def main():
    g.require(g.gate(True), "control-failed")
    g.require(measure([("ch?o", 3), ("o?d", 3)])[1] == 1, "all inside")
    g.require(measure([("chd?", 3), ("?odd", 4)])[1] == Fraction(1, 3), "all edges")
    results, calls = [], []
    for name in g.FROZEN:
        for arm in ("all", "numeric"):
            row, p = measure(list(g.words(name, arm == "numeric")))
            results.append((name, arm, *row))
            if arm == "all":
                calls.append(p <= Fraction(1, 20))
    verdict = ("refuted", "undecided", "supported")[sum(calls)]
    g.save("score", "reading pages words first inside last edges expected upper_p", results)
    g.save("decision", "verdict", [(verdict,)])
    print(*results, verdict, sep="\n")


if __name__ == "__main__":
    main()
