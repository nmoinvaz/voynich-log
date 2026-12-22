"""T619. Match plume twins by the line's exact share of q-initial words."""
import random
import sys
from collections import defaultdict
from fractions import Fraction
from math import sqrt
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t383_context as tc


class Estimate(NamedTuple):
    slots: int
    groups: int
    gap: float
    sd: float
    z: float


def score(groups, marks, following):
    """Sum the centered counts of marked slots followed by q, conditional on margins."""
    numerator = weight = variance = 0.
    slots = mixed = 0
    for idx in groups:
        n = len(idx)
        a = sum(marks[i] for i in idx)
        b = n - a
        if not a or not b:
            continue
        q = sum(following[i] for i in idx)
        hits = sum(marks[i] for i in idx if following[i])
        # Half the harmonic weight times the difference of proportions.
        numerator += hits - a * q / n
        weight += a * b / n
        variance += a * b * q * (n - q) / (n * n * (n - 1))
        slots += n
        mixed += 1
    if not variance:
        raise ValueError("No informative mixed groups")
    return Estimate(slots, mixed, numerator / weight, sqrt(variance) / weight, numerator / sqrt(variance))


def groups(keys):
    by = defaultdict(list)
    for i, key in enumerate(keys):
        by[key].append(i)
    return list(by.values())


def sample(path):
    lines = tc.lines(path)
    where = []
    for lang, _, words, *_ in lines:
        share = Fraction(sum(w[0] == "q" for w in words), len(words))
        where.extend([(lang, share)] * len(words))
    slots = [t for t in tc.tokens(lines, tc.CLASSES["plume"]) if "next" in t["ctx"]]
    samples = {}
    for label in ("all", "single"):
        rows = [t for t in slots if label == "all" or t["word"].count("C") == 1]
        keys = []
        for t in rows:
            lang, share = where[t["order"]]
            keys.append((t["frame"], lang, share, t["page"]))
        strata = {
            "Frame": groups(f for f, *_ in keys),
            "Frame + section": groups((f, s) for f, s, _, _ in keys),
            "Frame + section + q": groups((f, s, q) for f, s, q, _ in keys),
            "Frame + page + q": groups((f, p, q) for f, _, q, p in keys),
        }
        samples[label] = (strata, [t["mark"] for t in rows], [t["ctx"]["next"] == "q" for t in rows],
                          [q >= Fraction(1, 5) for _, _, q, _ in keys])
    return samples


def controls(samples, mutate):
    strata, original, following, rich = samples["single"]
    base, adjusted = strata["Frame + section"], strata["Frame + section + q"]
    rng = random.Random(619)
    pair = register = null = 0
    for _ in range(20):
        marks = original.copy()
        for idx in base:
            pool = [marks[i] for i in idx]
            rng.shuffle(pool)
            for i, value in zip(idx, pool):
                marks[i] = value
        null += abs(score(adjusted, marks, following).z) < 3
        for target, rate in ((following, .35), (rich, .65)):
            planted = marks.copy()
            for i, eligible in enumerate(target):
                if eligible and not marks[i] and rng.random() < rate:
                    planted[i] = 1
            if target is following:
                pair += score(adjusted, marks if mutate else planted, following).z >= 3
            else:
                register += (score(base, planted, following).z >= 3 and
                             abs(score(adjusted, planted, following).z) < 3)
    return pair, register, null


def main():
    data = Path(sys.argv[1]) / "voynich_20261028/data"
    texts = {name: sample(data / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    print("# T619 · Plume and the next word\n")
    print("See [the fixed rule](plan.md). Each control must pass in at least 18 of 20 draws.\n")
    print("| Reading | Pair | Register | Shuffled |\n|---|---:|---:|---:|")
    passed = True
    for name, samples in texts.items():
        counts = controls(samples, "--mutate=drop-pair" in sys.argv)
        print(f"| {name} | " + " | ".join(map(str, counts)) + " |")
        passed &= min(counts) >= 18
    if not passed:
        raise SystemExit("Control failed before manuscript scoring")
    print("\nGap is the difference in next-q shares after sh versus ch in percentage points.")
    print("SD is the null spread in points. Only the first row per transcription includes words with multiple slots.\n")
    print("| Reading | Match | Mixed slots | Mixed groups | Gap | SD | z |")
    print("|---|---|---:|---:|---:|---:|---:|")
    pair = register = True
    for name, samples in texts.items():
        results = {}
        for label, (strata, marks, following, _) in samples.items():
            for match, idx in strata.items():
                if (label == "all") != (match == "Frame"):
                    continue
                est = score(idx, marks, following)
                results[match] = est
                print(f"| {name} | {match} | {est.slots} | {est.groups} | "
                      f"{100 * est.gap:+.3f} | {100 * est.sd:.3f} | {est.z:+.2f} |")
        if abs(results["Frame"].gap - {"ZL3b": .115, "IT2a": .112}[name]) > .001:
            raise SystemExit("T383d2 reproduction failed")
        adj = results["Frame + section + q"]
        pair &= adj.z >= 3
        register &= (results["Frame + section"].z >= 3 and abs(adj.z) < 2 and
                     abs(adj.gap) + 2 * adj.sd < .055)
    print("\nThe fixed rule favors a residual word-pair association." if pair else
          "\nThe fixed rule favors the line register alone." if register else
          "\nThe fixed rule leaves the question undecided.")


if __name__ == "__main__":
    main()
