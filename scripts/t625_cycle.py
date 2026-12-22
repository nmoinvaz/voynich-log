"""T625. Test recurrence of paragraph openings in section S."""
from collections import defaultdict
from pathlib import Path
import random
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t385_common import paragraphs, path_of
from t386_planet_cycle import unit

PERIOD = 7
REPEATS = 16
MODES = ("whole", "core")


def shuffle(words, groups, rng):
    out = list(words)
    for indices in groups:
        order = list(indices)
        rng.shuffle(order)
        for i, j in zip(indices, order):
            out[i] = words[j]
    return out


def matches(values, crossing=None):
    return sum(x is not None and x == y and (crossing is None or crossing[i])
               for i, (x, y) in enumerate(zip(values, values[PERIOD:])))


def test(words, groups, rng, draws):
    order = list(range(len(words)))
    permutations = [shuffle(order, groups, rng) for _ in range(draws)]
    for mode in MODES:
        values = [unit(w, mode) for w in words]
        obs = matches(values)
        null = [matches([values[i] for i in perm]) for perm in permutations]
        p = (1 + sum(v >= obs for v in null)) / (1 + draws)
        yield mode, obs, statistics.mean(null), statistics.pstdev(null), p


def control(words, groups, seed, mutate):
    rng = random.Random(seed)
    size = PERIOD * REPEATS
    if len(words) < size:
        raise ValueError(f"need {size} paragraph openings, got {len(words)}")
    false = 0
    for _ in range(20):
        rows = list(test(shuffle(words, groups, rng), groups, rng, 399))
        false += any(row[-1] <= .005 for row in rows)
    hits = []
    for k, mode in enumerate(MODES):
        n = 0
        for _ in range(10):
            plant = shuffle(words, groups, rng)
            offset = rng.randrange(len(words) - size + 1)
            for j in range(size):
                left, right = ("a", "b") if mode == "whole" else (rng.choice("abcdef"), rng.choice("uvwxyz"))
                token = (left, f"TEST{j % PERIOD}", right)
                if not mutate:
                    plant[offset+j] = token
            n += list(test(plant, groups, rng, 399))[k][-1] <= .005
        hits.append(n)
    return false, *hits


def run(repo, mutate):
    sample = list("abcdefgabc")
    if matches(sample) != 3 or matches(sample, [True, False, True]) != 2:
        raise ValueError("toy crossings")
    sample[0] = sample[7] = None
    if matches(sample) != 2:
        raise ValueError("short words counted as matching cores")
    print("# T625 · Seven-paragraph opening matches in section S\n")
    print("| Reading | Pages | Paragraphs | False hits / 20 | Whole hits / 10 | Core hits / 10 |")
    print("|---|---:|---:|---:|---:|---:|")
    datasets = []
    ready = True
    for i, name in enumerate(("ZL", "IT2a")):
        ps = [p for p in paragraphs(path_of(repo, name)) if p["sec"] == "S"]
        words = [p["lines"][0][0] for p in ps]
        groups = defaultdict(list)
        for j, para in enumerate(ps):
            groups[para["page"]].append(j)
        indices = list(groups.values())
        false, whole, core = control(words, indices, 6250 + i, mutate)
        print(f"| {name} | {len(indices)} | {len(words)} | {false} | {whole} | {core} |", flush=True)
        ready &= false <= 2 and min(whole, core) >= 9
        cross = [a["page"] != b["page"] for a, b in zip(ps, ps[PERIOD:])]
        datasets.append((name, words, indices, cross))
    if not ready:
        raise ValueError("cycle control failed before manuscript scoring")

    print("\n| Reading | Unit | Pairs | Across pages | Matches | Matches across pages | Null mean | Null SD | Upper p |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    tails = defaultdict(list)
    for i, (name, words, indices, cross) in enumerate(datasets):
        for mode, obs, mu, sd, p in test(words, indices, random.Random(6252+i), 4999):
            values = [unit(w, mode) for w in words]
            valid = [x is not None and y is not None for x, y in zip(values, values[PERIOD:])]
            across = sum(x and y for x, y in zip(valid, cross))
            print(f"| {name} | {mode} | {sum(valid)} | {across} | {obs} | {matches(values,cross)} | "
                  f"{mu:.3f} | {sd:.3f} | {p:.4f} |")
            tails[mode].append(p)
    if any(max(ps) <= .005 for ps in tails.values()):
        print("\nDetected recurrence.")
    elif all(min(ps) > .05 for ps in tails.values()):
        print("\nNo detected recurrence.")
    else:
        print("\nUndecided.")


if __name__ == "__main__":
    run(Path(sys.argv[1]), "--mutate=no-plant" in sys.argv)
