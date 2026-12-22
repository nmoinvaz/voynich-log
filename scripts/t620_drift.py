"""T620. Locate hand 2's k/t shift and check the nearest quire or illustration change."""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t383_hands2 import CLASSES, folio_key, headers, lines, shuffle_within_frame, slots

SOURCES = {"ZL3b-n": 3662, "IT2a-n": 3659}


def load(path):
    meta = headers(path)
    rows = [row for row in lines(path) if row[0] == "B" and meta[row[1]].get("H") == "2"]
    return slots(rows, CLASSES["loop"]), meta


def leaf(page):
    return folio_key(page)[0]


def summarize(tokens):
    """Return observed t, expected t and slot count per page in mixed frames."""
    count, marked = Counter(), Counter()
    for frame, mark, _ in tokens:
        count[frame] += 1
        marked[frame] += mark
    pages = defaultdict(Counter)
    for frame, mark, page in tokens:
        if 0 < marked[frame] < count[frame]:
            pages[page].update(obs=mark, exp=marked[frame] / count[frame], n=1)
    return pages


def by_leaf(pages):
    grouped = defaultdict(Counter)
    for page, counts in pages.items():
        grouped[leaf(page)].update(counts)
    return [grouped[k] for k in sorted(grouped)]


def scan(rows):
    n = sum(row["n"] for row in rows)
    s = k = 0
    scores = {}
    for i, row in enumerate(rows, 1):
        s += row["obs"] - row["exp"]
        k += row["n"]
        if 4 <= i <= len(rows) - 4:
            scores[i] = s * s * (1 / k + 1 / (n - k))
    return scores


def test(pages, rng, draws):
    rows = by_leaf(pages)
    scores = scan(rows)
    best = max(scores, key=scores.get)
    over = 0
    for _ in range(draws):
        perm = rows.copy()
        rng.shuffle(perm)
        over += max(scan(perm).values()) >= scores[best] - 1e-9
    return best, (over + 1) / (draws + 1), scores


def ratio(rows):
    return sum(row["obs"] for row in rows) / sum(row["exp"] for row in rows)


def location(gaps, marked, winner):
    def distance(i):
        return min((abs(i - j) for j in marked), default=float("inf"))
    d = distance(winner)
    return d, sum(distance(i) <= d for i in gaps) / len(gaps)


def controls(tokens, mutate):
    rng = random.Random(620)
    leaves = sorted({leaf(pg) for _, _, pg in tokens})
    ids = {pg for _, _, pg in tokens}
    hit = false = 0
    for _ in range(20):
        shuffled = shuffle_within_frame(tokens, ids, rng)
        base = summarize(shuffled)
        _, p, scores = test(base, rng, 499)
        false += p <= .01
        truth = list(scores)[(len(scores) - 1) // 2]
        first = sorted({leaf(pg) for pg in base})[truth]
        planted = [(f, int(leaf(pg) >= first) if rng.random() < .70 else m, pg)
                   for f, m, pg in shuffled]
        positive = summarize(shuffled if mutate else planted)
        best, p, _ = test(positive, rng, 499)
        rows = by_leaf(positive)
        cut = sorted({leaf(pg) for pg in positive})[best]
        hit += (p <= .01 and abs(leaves.index(cut) - leaves.index(first)) <= 1
                and ratio(rows[:best]) < ratio(rows[best:]))
    return hit, false


def analyze(name, tokens, meta):
    pages = summarize(tokens)
    ordered = sorted(pages, key=folio_key)
    half = len(ordered) // 2
    values = [pages[pg] for pg in ordered]
    old = [round(ratio(part), 2) for part in (values[:half], values[half:])]
    n = sum(row["n"] for row in values)
    if n != SOURCES[name] or old != [.73, 1.14]:
        raise ValueError(f"{name} T383b2 mismatch {n} {old}")
    best, p, scores = test(pages, random.Random(620), 9999)
    groups = defaultdict(list)
    for pg in ordered:
        groups[leaf(pg)].append(pg)
    leaves = list(groups.values())
    rows = by_leaf(pages)
    boundary = {"Q": set(), "I": set()}
    labels = {}
    table = ["| Rank in order | Gap | Quire | Section | t O/E before | t O/E after | Score |",
             "|---:|---|---|---|---:|---:|---:|"]
    for i, score in scores.items():
        a, b = leaves[i - 1][-1], leaves[i][0]
        labels[i] = (a, b)
        kinds = []
        for key in ("Q", "I"):
            left, right = meta[a][key], meta[b][key]
            if left != right:
                boundary[key].add(i)
            kinds.append(f"{left} / {right}")
        star = " **peak**" if i == best else ""
        table.append(f"| {i} | {a} / {b}{star} | {' | '.join(kinds)} | {ratio(rows[:i]):.3f} | "
                     f"{ratio(rows[i:]):.3f} | {score:.3f} |")
    boundary["Either"] = boundary["Q"] | boundary["I"]
    md = [f"## {name}", "", "| Pages | Leaves | Slots | Half ratios | Gaps | Best gap | Order p |",
          "|---:|---:|---:|---|---:|---|---:|",
          f"| {len(pages)} | {len(rows)} | {n} | {old[0]} / {old[1]} | {len(scores)} | "
          f"{' / '.join(labels[best])} | {p:.4f} |", "",
          "| Boundary | Eligible transitions | Nearest distance in gaps | Location p |",
          "|---|---:|---:|---:|"]
    for key, indices in boundary.items():
        d, chance = location(scores, indices, best)
        md.append(f"| {key} | {len(indices)} | {d} | {chance:.4f} |")
    return md + [""] + table + [""], (labels[best], p, d, chance)


def main():
    if location(range(5), {2}, 2) != (0, .2) or location(range(5), {2}, 3) != (1, .6):
        raise ValueError("Artificial boundary failed")
    data = {}
    out = ["# T620 · Hand 2 and the choice of k or t", "",
           "See [the fixed plan](plan.md) for the two nulls. Q denotes quire and I denotes illustration section.",
           "", "| Source | Planted hits / 20 | False positives / 20 |", "|---|---:|---:|"]
    for name in SOURCES:
        data[name] = load(Path(sys.argv[1]) / f"voynich_20261028/data/{name}.txt")
        hit, false = controls(data[name][0], "--mutate=no-plant" in sys.argv)
        out.append(f"| {name} | {hit} | {false} |")
        if hit < 18 or false > 2:
            print(*out, sep="\n")
            raise SystemExit("Control failed before manuscript scoring")
    records = []
    out.append("")
    for name, args in data.items():
        md, record = analyze(name, *args)
        records.append(record)
        out.extend(md)
    decision = "Boundary alignment is undecided."
    if records[0][0] == records[1][0] and all(p <= .01 for _, p, _, _ in records):
        if all(d == 0 and chance <= .05 for _, _, d, chance in records):
            decision = "Boundary alignment is favored."
        elif all(d > 0 for _, _, d, _ in records):
            decision = "The shared peak falls inside a section and quire, against exact coincidence."
    print(*out, decision, sep="\n")


if __name__ == "__main__":
    main()
