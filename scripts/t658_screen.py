"""Freeze the eligibility list from fixed lines and unordered middle inventories."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t644_position as pos

CLASSES = "q ch sh o d y s t k p f other".split()
CODE = dict(zip(CLASSES, "qCHodystkpfX", strict=True))
NAME = {v: k for k, v in CODE.items()}
BENCH = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
PAIRS = list(permutations(NAME, 2))
ROOT = Path(__file__).resolve().parents[1] / "results/t658"


def classify(g):
    return CODE.get(BENCH.get(g, g), CODE["other"])


def load(path, blind=True):
    out = []
    for initials, _, _ in pos.load(path):
        if blind and len(initials) > 4:
            initials = initials[:2] + sorted(initials[2:-1]) + initials[-1:]
        out.append("".join(map(classify, initials)))
    return out


def means(paras, mutation=False):
    out = Counter()
    for p in paras:
        if len(p) <= 3:
            out.update(zip(p, p[1:]))
            continue
        out[p[0], p[1]] += 1
        counts = Counter(p[2:-1])
        n = len(p)-3
        for a, u in counts.items():
            out[p[1], a] += Fraction(u, n)
            out[a, p[-1]] += Fraction(u, n)
            for b, v in counts.items():
                # Each distinct ordered pair of middle lines is adjacent with probability 1/n.
                out[a, b] += Fraction(u*(v - int(a == b and not mutation)), n)
    return out


def fixture(mutate):
    if "".join(map(classify, "cth ckh cph cfh ch sh a".split())) != "tkpfCHX":
        raise ValueError("bench classes differ")
    for p in ("q", "Cq", "CqC", "ttCt", "CqCCqHk"):
        orders = [p] if len(p) <= 3 else [p[:2]+"".join(mid)+p[-1] for mid in permutations(p[2:-1])]
        exact = Counter(edge for text in orders for edge in zip(text, text[1:]))
        if means([p], mutate) != Counter({k: Fraction(v, len(orders)) for k, v in exact.items()}):
            raise ValueError("eligibility mean differs from enumeration")


def listing(expected):
    result = ["## ZL eligibility list", "", "Eligibility uses unrounded exact expectations.",
              "", "| Above | Below | Expected |", "|---|---|---:|"]
    for a, b in PAIRS:
        if expected[a, b] >= 5:
            result.append(f"| {NAME[a]} | {NAME[b]} | {float(expected[a,b]):.6f} |")
    return "\n".join(result)


if __name__ == "__main__":
    fixture("--mutate=self" in sys.argv)
    path = Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt"
    print(listing(means(load(path))))
