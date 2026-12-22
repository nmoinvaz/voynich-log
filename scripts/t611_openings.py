"""T611. Where y-words open lines. See results/t611/plan.md."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard
import vx
from t130_133 import zl_lines
from t328_gap_junction import lines
from t379_lead_in import collect
from t459_hands import page_info

GLYPHS = ("y", "s", "d", "t", "o", "q", "ch", "sh")
N = 2000


def ranked(starts, expected):
    return sorted(expected, key=lambda w: (-starts[w], w))


def concentration(starts, expected):
    order = ranked(starts, expected)
    excess = [starts[w] - expected[w] for w in order]
    return sum(excess[:10]) / sum(excess) if sum(excess) > 0 else None


def reading(shares):
    if None in shares:
        return "inconclusive"
    if min(shares) >= .5:
        return "formula"
    return "spread" if max(shares) < .3 else "mixed"


def sample(repo, src):
    meta = page_info(src)
    keys = defaultdict(dict)
    for lg, pg, *_ in zl_lines(repo):
        keys[lg][pg] = None
    for lg in "AB":
        for pg, page in zip(keys[lg], scorecard.structure(lg), strict=True):
            info = meta[pg]
            for para in page:
                for i, words in enumerate(para):
                    yield (lg, "first" if i == 0 else "later", info["hand"] or "?",
                           info["section"] or "?", words)


def reproduce(data, mutate):
    stored = Path(__file__).resolve().parents[1] / "results/t583/t583.json"
    previous = json.loads(stored.read_text())["line_start"]
    print("# T611 · Line starts\n\n## F679 control\n")
    print("| Section | Min EVA length | Words | Lines | y words | y opens | y share | All share |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for lg in "AB":
        rows = [row[-1] for row in data if row[0] == lg]
        total = sum(map(len, rows))
        for k, label in ((1, "all"), (2, "len2")):
            flags = [[w[0] == "y" and len("".join(w)) >= k for w in row] for row in rows]
            y = sum(map(sum, flags))
            n = sum(row[0] for row in flags) - int(mutate)
            check = dict(words=total, lines=len(rows), y_words=y, y_open=n,
                         y_share_open=n/y, all_open=len(rows)/total)
            if check != previous[f"Voynich {lg}"][label]:
                raise ValueError(f"F679 mismatch {lg} {label}: {check}")
            print(f"| {lg} | {k} | {total} | {len(rows)} | {y} | {n} | {n/y:.3%} | {len(rows)/total:.3%} |")


def groups(row, word):
    lg, par, hand, section, _ = row
    length = str(len(word)) if len(word) <= 2 else "3–4" if len(word) <= 4 else "5+"
    return [(lg, group, word[0]) for group in
            ("All", "Length " + length, "Paragraph " + par, "Hand " + hand, "Illustration " + section)]


def simulate(data):
    rng = random.Random(611)
    indices = {}
    population = Counter()
    opened = Counter()
    choices = []
    types = {k: defaultdict(Counter) for k in "AB"}
    for row in data:
        lg, *_, words = row
        line = []
        for j, word in enumerate(words):
            ids = tuple(indices.setdefault(g, len(indices)) for g in groups(row, word)
                        if word[0] in GLYPHS)
            population.update(ids)
            if not j:
                opened.update(ids)
            y = "".join(word) if word[0] == "y" else None
            if y:
                types[lg]["start" if not j else "last" if j == len(words)-1 else "mid"][y] += 1
                types[lg]["null"][y] += 0
            line.append((lg, ids, y))
        choices.append(line)

    null = [[] for _ in indices]
    for _ in range(N):
        counts = [0] * len(indices)
        for line in choices:
            lg, ids, y = rng.choice(line)
            for idx in ids:
                counts[idx] += 1
            if y:
                types[lg]["null"][y] += 1
        for draws, n in zip(null, counts):
            draws.append(n)

    refs = [null[indices[lg, "All", "y"]] for lg in "AB"]
    refs.append([a+b for a, b in zip(*refs)])
    stats = [(statistics.mean(xs), statistics.pstdev(xs)) for xs in refs]
    ok = [0, 0, 0]
    for _ in range(200):
        count = Counter(lg for lg, _, y in map(rng.choice, choices) if y)
        for i, n in enumerate([count["A"], count["B"], sum(count.values())]):
            mu, sd = stats[i]
            ok[i] += abs(n - mu) <= 2*sd
    print("\n## Shuffled y controls\n\n| Section | Null mean | Null SD | Within two SDs / 200 |")
    print("|---|---:|---:|---:|")
    for lg, (mu, sd), hits in zip(("A", "B", "Pooled"), stats, ok):
        print(f"| {lg} | {mu:.3f} | {sd:.3f} | {hits} |")
    if ok[2] < 190:
        print("\nControl failed. No manuscript reading.")
        raise ValueError("pooled control below 190")
    return indices, population, opened, null, types


def report(data):
    indices, population, opened, null, types = simulate(data)
    shares = []
    for lg in "AB":
        print(f"\n## {lg} openings\n\n| Group | First glyph | Words | Open | Share | Null share | z |")
        print("|---|---|---:|---:|---:|---:|---:|")
        for group in sorted({group for key, group, _ in indices if key == lg}):
            for glyph in GLYPHS:
                i = indices.get((lg, group, glyph))
                if i is None:
                    print(f"| {group} | {glyph} | 0 | 0 | — | — | — |")
                    continue
                n, obs = population[i], opened[i]
                mu, sd = statistics.mean(null[i]), statistics.pstdev(null[i])
                z = f"{(obs-mu)/sd:+.2f}" if sd else "—"
                print(f"| {group} | {glyph} | {n} | {obs} | {obs/n:.2%} | {mu/n:.2%} | {z} |")

        counts = types[lg]
        start = counts["start"]
        expected = {w: v/N for w, v in counts["null"].items()}
        order = ranked(start, expected)
        shares.append(concentration(start, expected))
        print(f"\n### {lg} leading types\n\n| Type | Start | Interior | Last only | Expected | Excess |")
        print("|---|---:|---:|---:|---:|---:|")
        for w in order[:20]:
            print(f"| {w} | {start[w]} | {counts['mid'][w]} | {counts['last'][w]} | "
                  f"{expected[w]:.3f} | {start[w]-expected[w]:+.3f} |")
    print("\n| Top ten excess share A | B | Reading |\n|---:|---:|---|")
    print("| " + " | ".join("—" if s is None else f"{s:.3%}" for s in shares) +
          f" | {reading(shares)} |")


def remainders(src):
    print("\n## T379 length match\n\n| Section | Matched starts | Excluded starts | Start hit | Weighted interior hit |")
    print("|---|---:|---:|---:|---:|")
    rows = lines(src)
    for lg in "AB":
        tokens, vocab = collect([row for row in rows if row[0] == lg], "start")
        hits = defaultdict(list)
        for g, rest, pos in tokens:
            if g == "y":
                hits[pos, len(rest)].append(bool(vocab[rest]))
        lengths = {k for p, k in hits if p == "edge" and ("mid", k) in hits}
        n = sum(len(hits["edge", k]) for k in lengths)
        missed = sum(len(v) for (p, k), v in hits.items() if p == "edge" and k not in lengths)
        edge = sum(sum(hits["edge", k]) for k in lengths)/n
        mid = sum(len(hits["edge", k])*statistics.mean(hits["mid", k]) for k in lengths)/n
        print(f"| {lg} | {n} | {missed} | {edge:.2%} | {mid:.2%} |")


if __name__ == "__main__":
    repo = Path(sys.argv[1])
    vx.setup(repo, sys.argv[4])
    src = repo / "voynich_20261028/data/ZL3b-n.txt"
    for n, truth in ((5, "formula"), (25, "mixed"), (50, "spread")):
        share = concentration(Counter(range(n)), dict.fromkeys(range(n), .1))
        if reading([share, share]) != truth:
            raise ValueError("synthetic classification")
    data = list(sample(repo, src))
    reproduce(data, "--mutate=drop" in sys.argv)
    report(data)
    remainders(src)
