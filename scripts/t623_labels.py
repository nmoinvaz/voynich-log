"""T623. Compare label recurrence on a common set of matched types."""
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t385_common as source
from t385_b_jars import band, presence, toks

GROUPS = {
    "Pharmacy": lambda s, locus: s == "P" and locus in ("Lc", "Lf"),
    "Zodiac": lambda s, locus: s == "Z",
    "Astronomy and cosmology": lambda s, locus: s in ("A", "C"),
    "Bath": lambda s, locus: s == "B",
    "Text": lambda s, locus: s == "T",
}


def compare(scores, labels, freq, ends, keep=None, draws=0):
    groups = defaultdict(lambda: ([], []))
    for word in sorted(scores):
        if word in labels and keep is not None and word not in keep:
            continue
        key = band(freq[word], len(word)) + tuple(word[i] for i in ends)
        groups[key][word in labels].append(word)

    rows, matched = [], set()
    for peers, members in groups.values():
        if not peers or not members:
            continue
        matched.update(members)
        values = [scores[w] for w in members + peers]
        rows.append((values, len(members), fsum(values)))
    if not matched:
        return matched, None, None

    def diff(v, k, total, rng=None):
        # The number of labels in each matched group stays fixed.
        part = fsum(v[:k] if rng is None else rng.sample(v, k))
        return part - k * (total - part) / (len(v) - k)

    obs = fsum(diff(*row) for row in rows)
    p = None
    if draws:
        rng = random.Random(623)
        low = sum(fsum(diff(*row, rng) for row in rows) <= obs + 1e-12 for _ in range(draws))
        p = (low + 1) / (draws + 1)
    return matched, obs / len(matched), p


def contrasts(scores, labels, freq):
    common, both, p = compare(scores, labels, freq, (0, -1), draws=4999)
    _, full, _ = compare(scores, labels, freq, ())
    partial = []
    for ends in ((), (0,), (-1,)):
        selected, value, _ = compare(scores, labels, freq, ends, common)
        if common != selected:
            raise ValueError("different labels in nested comparisons")
        partial.append(value)
    return len(common), full, *partial, both, p


def controls(mutate):
    # The groups have opposite label fractions and different recurrence scores.
    scores, labels = {}, set()
    for a, b, value, count in (("a", "b", -.5, 60), ("c", "d", .5, 20)):
        for i in range(80):
            word = (a, str(i), b)
            scores[word] = value
            if i < count:
                labels.add(word)
    dummy = ("e", "x", "f")
    scores[dummy] = 0
    labels.add(dummy)
    freq = dict.fromkeys(scores, 2)
    n, _, base, _, _, adjusted, _ = contrasts(scores, labels, freq)
    if n != 80 or base > -.2 or abs(adjusted) > 1e-9:
        raise ValueError("unmatched label or spelling-only contrast")
    for word in labels:
        if not mutate:
            scores[word] -= .20
    *_, planted, p = contrasts(scores, labels, freq)
    if abs(planted + .2) > 1e-9 or p > .01:
        raise ValueError("within-group plant missed")
    print("| Matched / eligible | Band only | Adjusted | Planted | Plant p |")
    print("|---:|---:|---:|---:|---:|")
    print(f"| {n}/81 | {base:.3f} | {adjusted:.3f} | {planted:.3f} | {p:.4f} |")


def measure(path):
    paras = source.paragraphs(path)
    labels = source.labels(path)
    recipes = [p for p in paras if p["sec"] == "S" and p["lang"] == "B"]
    herbal = [p for p in paras if p["sec"] == "H" and p["lang"] == "B"]
    herbs = set(toks(herbal))
    sample = presence(recipes, len(toks(herbal)), random.Random(3855))
    for name, select in GROUPS.items():
        chosen = [(page, w) for page, sec, _, locus, w in labels if select(sec, locus)]
        own = {pg for pg, _ in chosen}
        rest = [p for p in paras if p["page"] not in own and p["sec"] != "P"
                and not (p["sec"] in ("S", "H") and p["lang"] == "B")]
        freq = Counter(toks(rest))
        eligible = {w for _, w in chosen if freq[w]}
        scores = {w: sample.get(w, 0.) - int(w in herbs) for w in freq}
        yield name, len(eligible), contrasts(scores, eligible, freq)


def decision(rows):
    if any(n < 30 or 2*n < eligible for eligible, n, *_ in rows):
        return "Undecided. Insufficient overlap."
    if all(both <= -.05 and p <= .01 for _, _, _, both, p in rows):
        return "Residual herbal preference."
    if all(base <= -.05 and abs(both) < .03 and abs(both) <= abs(base)/2
           for _, _, base, both, _ in rows):
        return "Attenuation to near zero."
    return "Undecided."


def main(repo, mutate):
    print("# T623 · Label recurrence\n\n## Synthetic controls\n")
    controls(mutate)
    print("\n## Recipe minus herbal B contrast, percentage points\n")
    print("| Reading | Group | Matched / eligible | Full bands | Same labels, bands | First | Last | Both | Change | Lower p |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    primary = []
    for reading in ("ZL", "IT2a"):
        for name, eligible, (n, full, base, first, last, both, p) in measure(source.path_of(repo, reading)):
            change = both - base if n else None
            cells = [f"{100*x:+.2f}" if x is not None else "—" for x in (full, base, first, last, both, change)]
            cells.append(f"{p:.4f}" if p is not None else "—")
            print(f"| {reading} | {name} | {n}/{eligible} | " + " | ".join(cells) + " |")
            if name == "Pharmacy":
                primary.append((eligible, n, base, both, p))
    print("\n" + decision(primary))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--mutate=no-plant" in sys.argv)
