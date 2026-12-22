"""Recount orientation tails from distinctly labeled middle lines."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t644_position as study
from t643_check import labeled


def audit(paras, mutate):
    mass = Counter({0: 1})
    direct = [0, 0, 0]
    for p in paras:
        for gap in (1, 2, 3):
            for i in range(len(p)-gap):
                pair = p[i] + p[i+gap]
                direct[gap-1] += (pair == "qc") - (pair == "cq")
        total = p.count("qc") + p.count("cq")
        if total:
            updated = Counter()
            for (forward, reverse), weight in labeled(p).items():
                if forward + reverse == total:
                    for d, n in mass.items():
                        updated[d + forward - reverse] += weight*n
            mass = updated
    probability = Fraction(sum(n for d, n in mass.items() if d >= direct[0]), sum(mass.values()))
    metrics = study.stats(paras, {})
    observed, _, ps, _ = study.test(metrics)
    if mutate:
        direct[0] -= 1
    if list(observed[1:]) != direct or float(probability) != ps[0]:
        raise ValueError("labeled orientation audit failed")
    return direct, float(probability)


if __name__ == "__main__":
    for name in study.TARGET:
        path = Path(sys.argv[1]) / "voynich_20261028/data" / f"{name}-n.txt"
        parts = study.study.load(path)
        print(name, *audit(parts["A"] + parts["B"], "--mutate=lag" in sys.argv))
