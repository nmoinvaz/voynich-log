"""T1424 blind pass: T063 from its report and task row only. Usage: t1424_blind.py ZL3b-n.txt"""

import math
import random
import re
import sys
from collections import Counter

LETTERS = re.compile(r"[a-z]+\Z")


def load(path):
    pages, lang, page = {}, {}, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            head = re.match(r"<(f[^>.,]+)>\s+(<!.*>)", line)
            if head:
                page = head.group(1)
                found = re.search(r"\$L=(\w)", head.group(2))
                lang[page] = found.group(1) if found else None
                pages[page] = []
                continue
            locus = re.match(r"<f[^>.,]+\.\w+,.P\w?(?:;\w)?>\s*(.*)", line)
            if not locus:
                continue
            text = re.sub(r"<[^>]*>", "", locus.group(1))
            text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"\{[^}]*\}", "", text)
            pages[page] += [w for w in re.split(r"[.,\s]+", text) if LETTERS.match(w)]
    return pages, lang


def near(a, b):
    """Edit distance exactly 1."""
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def hits(words):
    return sum(any(near(w, v) for v in words[max(0, i - 10):i]) for i, w in enumerate(words))


def mi(words):
    pairs = [(a[-1], b[0]) for a, b in zip(words, words[1:])]
    n = len(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return math.fsum(c / n * math.log2(c * n / (left[a] * right[b]))
                     for (a, b), c in Counter(pairs).items())


def excesses(words, rnd, draws=5):
    shuffled_hits, shuffled_mi = 0, []
    for _ in range(draws):
        s = words[:]
        rnd.shuffle(s)
        shuffled_hits += hits(s)
        shuffled_mi.append(mi(s))
    rel = (draws * hits(words) - shuffled_hits) / (draws * len(words))
    return rel, mi(words) - math.fsum(shuffled_mi) / draws


def centered_ranks(values):
    """Twice the average rank, less n + 1: integers that sum to zero."""
    return [2 * sum(v < x for v in values) + sum(v == x for v in values) - len(values)
            for x in values]


def spearman_test(xs, ys, rnd, draws=2000):
    rx, ry = centered_ranks(xs), centered_ranks(ys)
    observed = sum(a * b for a, b in zip(rx, ry))
    rho = observed / math.sqrt(sum(a * a for a in rx) * sum(b * b for b in ry))
    count, perm = 0, ry[:]
    for _ in range(draws):
        rnd.shuffle(perm)
        count += abs(sum(a * b for a, b in zip(rx, perm))) >= abs(observed)
    return rho, count


def main():
    pages, lang = load(sys.argv[1])
    rnd = random.Random(1424)
    for group in "AB":
        chosen = [p for p in pages if lang[p] == group and len(pages[p]) >= 150]
        pairs = [excesses(pages[p], rnd) for p in chosen]
        rho, count = spearman_test([a for a, _ in pairs], [b for _, b in pairs], rnd)
        print(f"{group} pages {len(chosen)} rho {rho:.4f} hits {count}/2000 "
              f"p {(count + 1) / 2001:.4f}")


if __name__ == "__main__":
    main()
