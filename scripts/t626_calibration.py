"""Post-failure diagnostic. No observed word order enters the calculation."""
from math import ceil, comb, floor, fsum
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nulls_hapax_confirm import lines_from


def distribution(probs, mutate=False):
    masses = [1.]
    for p in probs:
        masses.append(0.)
        for j in range(len(masses)-1, 0, -1):
            masses[j] = masses[j]*(1-p) + masses[j-1]*p
        masses[0] *= 1-p
    if mutate:
        masses[1] *= -1
    return masses


def lower(k, p):
    return fsum(comb(200, i)*p**i*(1-p)**(200-i) for i in range(k+1))


def main(path, mutate):
    if distribution([.5, .5], mutate) != [.25, .5, .25] or distribution([0, 1]) != [0, 1, 0]:
        raise ValueError("incorrect toy distribution")
    # Bounds account for both rounded values in the control table.
    bounds = {(ceil(214.003 + a - 2*(12.823 + b)), floor(214.003 + a + 2*(12.823 + b)))
              for a in (-.0005, .0005) for b in (-.0005, .0005)}
    if len(bounds) != 1:
        raise ValueError("ambiguous acceptance interval")
    lo, hi = bounds.pop()
    probs = [sum(w[0] == "y" for w in ws)/len(ws) for lg, _, ws, *_ in lines_from(path)
             if lg in ("A", "B")]
    masses = distribution([p for p in probs if p])
    mu = fsum(j*x for j, x in enumerate(masses))
    var = fsum((j-mu)**2*x for j, x in enumerate(masses))
    if max(abs(fsum(masses)-1), abs(mu-fsum(probs)), abs(var-fsum(p*(1-p) for p in probs))) > 1e-8:
        raise ValueError("probability mass or moment mismatch")
    p = fsum(masses[lo:hi+1])
    print("# T626 · Conditional shuffle diagnostic\n")
    print("| Quantity | Value |\n|---|---:|")
    print(f"| Lines | {len(probs)} |")
    print(f"| Expected shuffled count | {mu:.5f} |")
    print(f"| Shuffle SD | {var**.5:.5f} |")
    print(f"| Accepted counts inclusive | {lo}–{hi} |")
    print(f"| Single draw inside | {p:.6%} |")
    print(f"| Fewer than 190 of 200 inside | {lower(189, p):.6%} |")
    print(f"| At most 188 of 200 inside | {lower(188, p):.6%} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]) / "voynich_20261028/data/IT2a-n.txt", "--mutate=sign" in sys.argv)
