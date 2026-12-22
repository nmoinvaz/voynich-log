"""T624. Compare relative frequencies of one-edit herbal spellings in A and B."""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t295_hidden import neighbors
from t386_common import load


def sample(lines, sections):
    counts = {"A": Counter(), "B": Counter()}
    for (lang, _, words, *_), section in zip(lines, sections, strict=True):
        if section == "H" and lang in counts:
            counts[lang].update(w[1:-1] for w in words if len(w) >= 4)
    total = counts["A"] + counts["B"]
    cores = sorted(w for w in total if total[w] >= 3)
    graph = neighbors(cores)
    index = {w: i for i, w in enumerate(cores)}
    edges = [(index[x], index[y]) for x in cores for y in sorted(graph[x]) if x < y]
    bands = defaultdict(list)
    for i, word in enumerate(cores):
        bands[len(word), total[word].bit_length()].append(i)
    freq = [(counts["A"][w], counts["B"][w]) for w in cores]
    return freq, edges, list(bands.values())


def score(freq, edges, labels):
    reversed_pairs = ties = 0
    for x, y in edges:
        a, b = freq[labels[x]]
        c, d = freq[labels[y]]
        product = (a - c) * (b - d)
        reversed_pairs += product < 0
        ties += product == 0
    return reversed_pairs, ties


def test(lines, sections, rng, draws):
    freq, edges, groups = sample(lines, sections)
    if not edges:
        raise ValueError("No eligible pairs")
    labels = list(range(len(freq)))
    obs, ties = score(freq, edges, labels)
    null = []
    for _ in range(draws):
        for group in groups:
            order = group.copy()
            rng.shuffle(order)
            for i, j in zip(group, order):
                labels[i] = j
        null.append(score(freq, edges, labels)[0])
    upper = (1 + sum(x >= obs for x in null)) / (draws + 1)
    lower = (1 + sum(x <= obs for x in null)) / (draws + 1)
    return len(freq), len(edges), ties, obs, mean(null) / len(edges), upper, lower


def fixture(cores, rates):
    rows = []
    for j, lang in enumerate("AB"):
        words = [("o", *core, "y") for core, counts in zip(cores, rates, strict=True)
                 for _ in range(counts[j])]
        rows.append((lang, "page", words, [], True, True))
    return rows, ["H", "H"]


def controls(mutate):
    inputs = fixture(["ab", "ac", "abd", "z", "ax"], [(4, 2), (2, 4), (4, 4), (9, 9), (1, 1)])
    freq, edges, _ = sample(*inputs)
    if len(freq) != 3 or edges != [(0, 1), (0, 2)] or score(freq, edges, range(3)) != (1, 1):
        raise ValueError("Small spelling fixture failed")

    rng = random.Random(6240)
    # Repeating each digit twice keeps different pairs at least two edits apart.
    digits = "abcdefghij"
    cores = [x * 2 + y * 2 + z for x in digits for y in digits for z in "kt"]
    pair = [(8, 2), (2, 8)]
    hits = false = 0
    for _ in range(20):
        rates = pair * 100
        rng.shuffle(rates)
        rest = pair * 30
        rng.shuffle(rest)
        planted = rates if mutate else pair * 70 + rest
        for positive, profile in [(False, rates), (True, planted)]:
            lines, sections = fixture(cores, profile)
            _, n, _, rev, _, upper, _ = test(lines, sections, rng, 499)
            if n != 100:
                raise ValueError(f"Expected 100 synthetic pairs, found {n}")
            if positive:
                hits += rev >= 70 and upper <= .01
            else:
                false += upper <= .01
    if hits < 18 or false > 2:
        raise SystemExit(f"Control failed before scoring with {hits} plant hits and {false} false flags")
    return hits, false


def main():
    hits, false = controls("--mutate=no-plant" in sys.argv)
    out = ["# T624 · Do nearby herbal spellings reverse their rankings?", "",
           "The [fixed rule](plan.md) compares one-edit pairs with randomly assigned neighbors.",
           "Each core keeps its A and B frequencies. A tie in either section counts as no reversal.", "",
           "| Planted detections / 20 | False flags / 20 | Small fixture |",
           "|---:|---:|---|", f"| {hits} | {false} | Pass |", "",
           "| Source | Cores | Pairs | Ties | Reversals | Share | Null mean | Upper p | Lower p |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    ps = []
    for src in ("ZL3b-n", "IT2a-n"):
        lines, sections = load(sys.argv[1], src + ".txt")
        n, pairs, tied, rev, avg, upper, lower = test(lines, sections, random.Random(624), 4999)
        out.append(f"| {src} | {n} | {pairs} | {tied} | {rev} | {rev / pairs:.4f} | "
                   f"{avg:.4f} | {upper:.4f} | {lower:.4f} |")
        ps.append((upper, lower))
    if all(u <= .01 for u, _ in ps):
        verdict = "The two readings favor an excess of reversals."
    elif all(l <= .01 for _, l in ps):
        verdict = "Both readings show a deficit of reversals, against the proposed excess."
    else:
        verdict = "The evidence for extra reversals is undecided under the fixed rule."
    print(*out, "", verdict, sep="\n")


if __name__ == "__main__":
    main()
