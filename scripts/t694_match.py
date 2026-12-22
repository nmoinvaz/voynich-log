"""Compare the registered gate with a separate calibration to the observed ZL peak."""
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t694_echo as e
import t694_batch as batch

TARGET = .053


class Uniforms:
    """Use one fixed draw per eligible word and fill the unused mix draw."""
    def __init__(self, values, rate):
        self.values = iter(values)
        self.mix = False
        self.rate = rate

    def random(self):
        if self.mix:
            self.mix = False
            return 0.
        u = next(self.values)
        self.mix = u < self.rate
        return u


def fit(lines, slots, strata, stream, library, toy=False, fault=""):
    rng = Random(2694)
    columns = []
    for base, plant in e.trials(lines, slots, strata[0], rng):
        if not columns:
            first = base
        columns.extend([e.initials(base), e.initials(plant)])
    weights = {}
    checks = list(batch.measure(strata, stream, columns, library, weights))
    codes = {c: i for i, c in enumerate(sorted(set(columns[0])))}
    labels = np.array([[codes[c] for c in col] for col in columns[::2]], np.uint8).T.copy()
    # Each lower position is unique. Its index orders it by line, then word.
    edges = sorted((j, i) for group in strata[0].values() for i, j in group)
    uniforms = np.array([[rng.random() for _ in range(20)] for _ in edges])
    active = np.flatnonzero((uniforms < e.RATE).any(axis=1))
    if fault == "weight":
        weights[0][-1].fill(0)
    initial = batch.peaks(labels, weights, library)
    e.check(list(initial) == [s["score"] for s in checks[::2]], "weighted peak mismatch")
    path = []

    def evaluate(rate):
        trial = labels.copy()
        for k in active:
            lower, upper = edges[k]
            subset = uniforms[k] < rate
            trial[lower, subset] = trial[upper, subset]
        if toy:
            u = Uniforms(uniforms[:, 0], rate)
            copied = e.injection.inject(first, rate, 0., u)
            if fault == "copy":
                trial[0, 0] ^= 1
            e.check(next(u.values, None) is None and list(trial[:, 0]) ==
                    [codes[c] for c in e.initials(copied)], "injection mismatch")
        mean = float(batch.peaks(trial, weights, library).mean())
        path.append((rate, mean))
        return mean

    lo, hi = 0., e.RATE
    bracket = evaluate(lo) <= TARGET
    bracket = evaluate(hi) >= TARGET and bracket
    for _ in range(9):
        mid = (lo + hi) / 2
        if evaluate(mid) < TARGET:
            lo = mid
        else:
            hi = mid
    best = min(path, key=lambda pair: (abs(pair[1] - TARGET), pair[0]))
    return best, path, bracket


def table_rows(chunk):
    return [[s.strip() for s in r.split("|")[1:-1]] for r in chunk.splitlines() if r.startswith("| ")][2:]


def matched(name, lines, library):
    slots, strata, stream = e.indexed(lines)
    (rate, mean), path, bracket = fit(lines, slots, strata, stream, library)
    print(f"\n## {name}\n")
    e.head("Rate", "Calibration mean peak", "Chosen")
    for candidate, value in path:
        e.row(f"{candidate:.12f}", f"{value:.8f}", "yes" if candidate == rate else "no")
    print(f"\nTarget bracketed · {'yes' if bracket else 'no'}\n")
    states, columns = [], []
    for base, _ in e.trials(lines, slots, strata[0], Random(694), states):
        rng = Random()
        rng.setstate(states[-1])
        plant = e.injection.inject(base, rate, 0., rng)
        columns.extend([e.initials(base), e.initials(plant)])
    _, _, stream = e.indexed(lines)
    results = list(batch.measure(strata, stream, columns, library))
    original = (e.OUT / "trials.md").read_text().split(f"\n## {name}\n")[1].split("\n## ")[0]
    e.head("Trial", "Base z", "Base peak", "Base positive", "Plant O/E", "Plant z", "Plant peak", "Plant positive")
    for earlier, base, plant in zip(table_rows(original), results[::2], results[1::2], strict=True):
        b, p = base["res"], plant["res"]
        before = [f"{b['z0']:.6f}", f"{b['peak']:.6f}", str(int(base["positive"]))]
        e.check(earlier[1:4] == before, "seed-694 base changed")
        e.row(earlier[0], *before, f"{p['oe'][0]:.6f}", f"{p['z0']:.6f}", f"{p['peak']:.6f}", int(plant["positive"]))
    print(name, f"{mean:.6f}", sum(x["positive"] for x in results[1::2]), file=sys.stderr, flush=True)


def fixture(library, fault):
    rng = Random(6694)
    lines = [("M", i // 24, [tuple(rng.choices("abcdef", k=rng.randint(2, 6)))
                              for _ in range(14)], [], i % 24 == 0, i % 24 == 23)
             for i in range(72)]
    fit(lines, *e.indexed(lines), library, True, fault)


if __name__ == "__main__":
    e.panel.setup(sys.argv[1], sys.argv[2], sys.argv[4])
    mode, library = sys.argv[5:7]
    fault = next((a[9:] for a in sys.argv if a.startswith("--mutate=")), "")
    fixture(library, fault)
    if mode == "match":
        print("# Post-observation calibration and gate")
        for name, lines in e.manuscripts(Path(sys.argv[4]), None):
            matched(name, lines, library)
    elif mode != "fixture":
        raise ValueError(mode)
