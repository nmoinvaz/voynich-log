"""T1523: my own code run through the reviewed code's single random stream (seed 397), printing t397.md's cells."""
import collections
import math
import random

import t1523_load as L
import t1523_recount as R


def entropy(values):
    n = len(values)
    return -sum(c / n * math.log2(c / n) for c in collections.Counter(values).values())


def ps(values, pages, rnd):
    def mi(p):
        return entropy(values) + entropy(p) - entropy(list(zip(values, p)))
    h = entropy(values)
    null = sum(mi(rnd.sample(pages, len(pages))) for _ in range(20)) / 20
    return (mi(pages) - null) / h


def five(rows, rnd):
    return [ps([s[i] for _, s in rows], [p for p, _ in rows], rnd) for i in range(5)]


def two(rows, rnd):
    long_words = [(p, u) for p, u in rows if len(u) >= 4]
    pages = [p for p, _ in long_words]
    return (ps([tuple(u[:2]) for _, u in long_words], pages, rnd),
            ps([tuple(u[-2:]) for _, u in long_words], pages, rnd))


def cell(text, words, rnd, controls):
    rows = [(p, s) for p, s in ((p, L.slots(w)) for p, w in words) if s]
    m = five(rows, rnd)
    h, t = two([(p, L.units(w)) for p, w in words], rnd)
    print(text, " | ".join(f"{x:.3f}" for x in m), R.label(m[0], m[2], m[4]), f"{h:.3f}", f"{t:.3f}", sep="\t")
    if not controls:
        return R.label(m[0], m[2], m[4])
    cores = [s[2] for _, s in rows]
    shuffled = rnd.sample(cores, len(cores))
    negative = ps(shuffled, [p for p, _ in rows], rnd)
    pool = [c for c in cores if c]
    own = {p: rnd.choice(pool) for p, _ in rows}
    planted = [(p, s[:2] + (own[p],) + s[3:]) if s[2] and rnd.random() < 0.5 else (p, s) for p, s in rows]
    pm = five(planted, rnd)
    print(f"control {text}", f"{negative:.3f} / {pm[2]:.3f}", R.label(pm[0], pm[2], pm[4]), sep="\t")
    return R.label(m[0], m[2], m[4])


def main():
    rnd = random.Random(397)
    labels = set()
    for source, name in R.FILES.items():
        pages = L.voynich(name, L.REVIEWED)
        for lang in "AB":
            words = [(p, w) for lg, p, ws in pages if lg == lang for w in ws]
            labels.add(cell(f"{source} {lang}", words, rnd, True))
    cell("Timm", [(p, w) for _, p, ws in L.timm(comments=False) for w in ws], rnd, False)
    for language in ("Latin", "Italian", "German"):
        h, t = two([(c, tuple(w)) for c, w in L.bible_reviewed(language)], rnd)
        print(language, f"{h:.3f}", f"{t:.3f}", sep="\t")
    print("verdict", "undecided" if len(labels) > 1 else labels.pop(), sep="\t")


main()
