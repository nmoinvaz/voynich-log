"""T1602 scoring: the non-deciding hand 1 reading and the five sections (results/t1602/plan.md)."""
import collections
import json
import random
from pathlib import Path

from t1602_lib import balanced, load, predict, recalls

OUT = Path(__file__).resolve().parents[1] / "results/t1602"
SEED, SHUFFLES = 1602, 1000
HAND1 = {"Herbal A": lambda p: (p["I"], p["L"], p["H"]) == ("H", "A", "1"),
         "Pharmaceutical": lambda p: (p["I"], p["H"]) == ("P", "1")}
HAND2 = {"Herbal B": lambda p: (p["I"], p["L"], p["H"]) == ("H", "B", "2"),
         "Biological": lambda p: (p["I"], p["H"]) == ("B", "2")}
FIVE = {"Herbal A": lambda p: (p["I"], p["L"]) == ("H", "A"),
        "Herbal B": lambda p: (p["I"], p["L"]) == ("H", "B"),
        "Recipes": lambda p: p["I"] == "S",
        "Biological": lambda p: p["I"] == "B",
        "Pharmaceutical": lambda p: p["I"] == "P"}


def select(pages, sets):
    rows = [(p, name) for p in pages for name, rule in sets.items() if rule(p)]
    return [p["x"] for p, _ in rows], [name for _, name in rows], [p["Q"] for p, _ in rows]


def show(labels, predicted):
    for label, (hit, n) in recalls(labels, predicted).items():
        print(f"  {label} recall {hit} of {n} {hit / n:.4f}")


def main():
    pages = load()
    for hand, sets in (("hand 1", HAND1), ("hand 2", HAND2)):
        _, labels, quires = select(pages, sets)
        per = {k: len({q for t, q in zip(labels, quires) if t == k}) for k in sets}
        small = any(labels.count(k) < 8 or per[k] < 3 for k in sets)
        print(hand, *(f"| {k}: {labels.count(k)} pages, {per[k]} quires" for k in sets),
              "| UNDECIDED" if small else "| decidable")

    xs, labels, quires = select(pages, HAND1)
    predicted = predict(xs, labels, quires)
    value = balanced(labels, predicted)
    rng = random.Random(SEED)
    null = []
    for _ in range(SHUFFLES):
        shuffled = labels[:]
        rng.shuffle(shuffled)
        null.append(balanced(shuffled, predict(xs, shuffled, quires)))
    above = sum(v >= value - 1e-12 for v in null)
    p = (1 + above) / (1 + SHUFFLES)
    ranked = sorted(null)
    print("\nhand 1, non-deciding (the whole-contrast reading of the 3-quire condition)")
    show(labels, predicted)
    print(f"  balanced accuracy {value:.4f} (bar 0.70)")
    print(f"  p {p:.4f} (bar .01), {above} of {SHUFFLES} shuffles at or above")
    print(f"  shuffles: mean {sum(null) / len(null):.4f}, median {ranked[499]:.4f}, "
          f"95th {ranked[949]:.4f}, 99th {ranked[989]:.4f}, max {ranked[-1]:.4f}")

    xs, labels, quires = select(pages, FIVE)
    predicted = predict(xs, labels, quires)
    right = sum(a == b for a, b in zip(labels, predicted))
    reachable = sum(any(t == k and r != q for t, r in zip(labels, quires))
                    for k, q in zip(labels, quires))
    largest = max(collections.Counter(labels).values())
    print("\nfive sections, all hands, non-deciding")
    show(labels, predicted)
    for name in FIVE:
        got = collections.Counter(b for a, b in zip(labels, predicted) if a == name)
        print(f"  {name} predicted as", dict(sorted(got.items())))
    n = len(labels)
    print(f"  accuracy {right} of {n} {right / n:.4f}, balanced {balanced(labels, predicted):.4f}")
    print(f"  reachable at most {reachable} of {n} {reachable / n:.4f}")
    print(f"  largest section alone {largest} of {n} {largest / n:.4f}")

    (OUT / "null.json").write_text(json.dumps({"observed": value, "p": p, "null": null}) + "\n")


main()
