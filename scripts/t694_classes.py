"""Describe the matches in the two manuscripts positive by the registered rule."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t694_echo as e
from t694_match import table_rows

NAMES = ("exact", "one edit", "first glyph only", "one edit with same initial", "all same initials")


@lru_cache(maxsize=250000)
def category(u, w):
    if u == w:
        return 0
    if abs(len(u) - len(w)) <= 1 and e.injection.lev(u, w) == 1:
        return 1
    return 2 if u[0] == w[0] else 5


def split(lines, repeats, fault=False):
    rng = Random(371)
    pairs = e.audit.collect(lines, rng)["d0"]
    upper, lower, groups = [], [], defaultdict(list)
    for i, (key, u, w) in enumerate(pairs):
        upper.append(tuple(u))
        lower.append(tuple(w))
        groups[key].append(i)

    def counts(words):
        result = [0]*6
        for u, w in zip(upper, words):
            c = category(u, w)
            result[c] += 1
            result[3] += c == 1 and u[0] == w[0]
            result[4] += u[0] == w[0]
        if fault:
            result[2] += 1
        e.check(result[0] + result[2] + result[3] == result[4], "initial partition")
        return result[:5]

    observed = counts(lower)
    samples = []
    for _ in range(repeats):
        shuffled = lower.copy()
        for indices in groups.values():
            values = [lower[i] for i in indices]
            rng.shuffle(values)
            for i, w in zip(indices, values):
                shuffled[i] = w
        samples.append(counts(shuffled))
    rows = {}
    for label, o, sample in zip(NAMES, observed, zip(*samples), strict=True):
        mean = statistics.mean(sample)
        rows[label] = (o, o / max(mean, 1e-9), o - mean, (o - mean) / (statistics.pstdev(sample) or 1e-9))
    return rows


def check(fault):
    rng = Random(4694)
    lines = [("M", 1, [tuple(rng.choices("abc", k=3)) for _ in range(10)], [], i == 0, i == 39)
             for i in range(40)]
    original = e.injection.measure(lines, Random(371), 40)
    got = split(lines, 40, fault)
    e.check(all(got[k] == original["classes"][k] for k in NAMES[:3]), "T371 class mismatch")
    e.check(got[NAMES[-1]][0] == original["match"] and got[NAMES[-1]][1] == original["oe"],
            "T371 initial mismatch")


if __name__ == "__main__":
    e.panel.setup(sys.argv[1], sys.argv[2], sys.argv[4])
    check("--mutate=partition" in sys.argv)
    if "--fixture" in sys.argv:
        sys.exit(0)
    print("# Descriptive breakdown of the registered positives\n")
    print("Offset 0 uses T371. The last two rows per manuscript overlap the first three. "
          "The +1 ratio uses the T389 stream.\n")
    e.head("Text", "Category", "Observed", "Expected", "O/E", "Excess", "z", "All initials +1 O/E")
    for record in table_rows((e.OUT / "tables.md").read_text()):
        if record[-1] != "yes":
            continue
        name = record[0]
        _, lines = next(e.manuscripts(Path(sys.argv[4]), None, name))
        for label, (o, oe, excess, z) in split(lines, 1000).items():
            e.row(name, label.replace("glyph", "letter"), o, f"{o-excess:.3f}", f"{oe:.6f}",
                  f"{excess:+.3f}", f"{z:+.4f}", record[6])
