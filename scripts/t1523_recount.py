"""T1523 blind recount of T397, written from plan.md. Prints: text, quantity, value, SE, tolerance."""
import math
import random
import statistics
import sys
from collections import Counter

import t1523_load as L

OPT = dict(L.DEFAULT, loci="P", fros=False)  # picked by T395's counts, t1523_counts.py
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
DRAWS, SE_DRAWS, CONTROL_DRAWS = 20, 200, 40
PLANT = "half"  # "coin": each non-empty core replaced with probability .5
JOIN = "".join  # how two units become one value


def ids(values):
    table = {}
    return [table.setdefault(v, len(table)) for v in values], len(table)


def clogc(codes):
    return math.fsum(c * math.log2(c) for c in Counter(codes).values())


def ps(values, pages, rng, draws=DRAWS, se_draws=0):
    """(page specificity, SE of one run of `draws` shuffles)."""
    n = len(values)
    vid, _ = ids(values)
    pid, npages = ids(pages)
    base = [v * npages for v in vid]
    h = math.log2(n) - clogc(vid) / n
    observed = clogc([b + p for b, p in zip(base, pid)])
    labels = pid[:]

    def null():
        rng.shuffle(labels)
        return clogc([b + p for b, p in zip(base, labels)])

    value = (observed - math.fsum(null() for _ in range(draws)) / draws) / n / h
    if not se_draws:
        return value, None
    spread = statistics.stdev(null() for _ in range(se_draws)) / n / h
    return value, spread / math.sqrt(draws)


def tolerance(se):
    return 4 * math.sqrt(2) * se + 0.0005


def emit(text, quantity, value, se=None):
    if se is None:
        print(f"{text}\t{quantity}\t{value}\t\t", flush=True)
    else:
        print(f"{text}\t{quantity}\t{value:.6f}\t{se:.6f}\t{tolerance(se):.6f}", flush=True)


def label(prefix, core, suffix):
    ends = max(prefix, suffix)
    if core >= 1.5 * ends:
        return "content in the core"
    if ends >= 1.5 * core:
        return "content in the ends"
    return "spread"


def rng_for(*parts):
    return random.Random("t1523/" + "/".join(parts))


def first_last(text, rows):
    for quantity, part in (("first2", lambda u: JOIN(u[:2])), ("last2", lambda u: JOIN(u[-2:]))):
        values = [part(u) for u, _ in rows]
        value, se = ps(values, [p for _, p in rows], rng_for(text, quantity), se_draws=SE_DRAWS)
        emit(text, quantity, value, se)


def slot_text(text, pages, controls):
    """pages: [(page, words)]."""
    words = [(w, p) for p, ws in pages for w in ws]
    parsed = [(L.slots(w), w, p) for w, p in words]
    good = [(s, w, p) for s, w, p in parsed if s is not None]
    emit(text, "tokens", len(words))
    emit(text, "conforming", len(good))
    emit(text, "coverage", f"{100 * len(good) / len(words):.1f}")
    emit(text, "pages", len(pages))
    emit(text, "words_per_page", f"{len(words) / len(pages):.1f}")
    labels = [p for _, _, p in good]
    got = []
    for k, slot in enumerate(L.SLOTS):
        value, se = ps([s[k] for s, _, _ in good], labels, rng_for(text, slot), se_draws=SE_DRAWS)
        got.append(value)
        emit(text, slot, value, se)
    emit(text, "label", label(got[0], got[2], got[4]))
    long_words = [(L.units(w), p) for w, p in words if len(L.units(w)) >= 4]
    first_last(text, long_words)
    first_last(text + " conforming-only", [(L.units(w), p) for _, w, p in good if len(L.units(w)) >= 4])
    if controls:
        run_controls(text, [s for s, _, _ in good], labels)


def run_controls(text, good, labels):
    cores = [s[2] for s in good]
    negative = []
    for d in range(CONTROL_DRAWS):
        rng = rng_for(text, "negative", str(d))
        shuffled = cores[:]
        rng.shuffle(shuffled)
        negative.append(ps(shuffled, labels, rng)[0])
    emit(text, "cores_shuffled", negative[0], statistics.stdev(negative))
    emit(text, "cores_shuffled_pass", f"{sum(abs(v) <= 0.005 for v in negative)}/{CONTROL_DRAWS}, first {abs(negative[0]) <= 0.005}")

    by_page = {}
    for i, page in enumerate(labels):
        if cores[i]:
            by_page.setdefault(page, []).append(i)
    pool = [c for c in cores if c]
    planted, calls = [], []
    for d in range(CONTROL_DRAWS):
        rng = rng_for(text, "planted", str(d))
        new = cores[:]
        for index in by_page.values():
            own = rng.choice(pool)
            chosen = rng.sample(index, len(index) // 2) if PLANT == "half" else [i for i in index if rng.random() < 0.5]
            for i in chosen:
                new[i] = own
        core = ps(new, labels, rng)[0]
        prefix = ps([s[0] for s in good], labels, rng)[0]
        suffix = ps([s[4] for s in good], labels, rng)[0]
        planted.append(core)
        calls.append(label(prefix, core, suffix))
    emit(text, "cores_planted", planted[0], statistics.stdev(planted))
    emit(text, "cores_planted_pass", f"{calls.count('content in the core')}/{CONTROL_DRAWS}, first {calls[0]}")


def main(which):
    if which == "voynich":
        calls = []
        for source, name in FILES.items():
            pages = L.voynich(name, OPT)
            for lang in "AB":
                slot_text(f"{source} {lang}", [(p, ws) for lg, p, ws in pages if lg == lang], True)
        slot_text("Timm", [(p, ws) for _, p, ws in L.timm()], False)
    else:
        for language in ("Latin", "Italian", "German"):
            pages = L.bible(language)
            rows = [(tuple(w), p) for _, p, ws in pages for w in ws if len(w) >= 4]
            emit(language, "pages", len(pages))
            emit(language, "words", sum(len(ws) for _, _, ws in pages))
            emit(language, "words_per_page", f"{sum(len(ws) for _, _, ws in pages) / len(pages):.1f}")
            emit(language, "words_4plus", len(rows))
            first_last(language, rows)


if __name__ == "__main__":
    main(sys.argv[1])
