import csv
import os
import random
import re
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1440_recount as blind
import t1440_reviewed as reviewed

FOLDS = ("F1", "F2", "F3")
RERUNS = 20


def text_distance(units, sim):
    sums = {}
    for unit in units:
        n = len(unit)
        for d in range(1, n):
            entry = sums.setdefault(d, [0, 0])
            for j in range(n - d):
                if 2 * j + d != n - 1:
                    value = sim(unit[j], unit[j + d])
                    if value is not None:
                        entry[0] += value
                        entry[1] += 1
    return {d: hits / count for d, (hits, count) in sums.items() if count}


def text_position(units):
    groups = {}
    for unit in units:
        groups.setdefault(len(unit), []).append(unit)
    out = {}
    for n, group in groups.items():
        for k in range(n // 2):
            j = n - 1 - k
            left = Counter(u[k] for u in group if u[k] is not None)
            right = Counter(u[j] for u in group if u[j] is not None)
            own = [u[k] == u[j] for u in group if u[k] is not None and u[j] is not None]
            count = sum(left.values()) * sum(right.values()) - len(own)
            if count:
                out[n, k] = (sum(c * right[s] for s, c in left.items()) - sum(own)) / count
    return out


def columns(pages, fold, nulls):
    """The reviewed per-page sums, with the named nulls taken from the whole text instead."""
    out = reviewed.tally(pages, fold)
    by_page = [reviewed.page_units(page, fold) for page in pages]
    every = [unit for units in by_page for unit in units]
    for name, slot in (("distance", 2), ("position", 4)):
        if name not in nulls:
            continue
        table = text_distance(every, reviewed.same) if name == "distance" else text_position(every)
        for number, units in enumerate(by_page):
            total, count = 0, 0
            for unit in units:
                n = len(unit)
                for k in range(n // 2):
                    key = n - 1 - 2 * k if name == "distance" else (n, k)
                    if key in table:
                        total += table[key]
                        count += 1
            out[slot][number], out[slot + 1][number] = total, count
    return out


def pair_planted(latin, fold, rng):
    """One planted text per fold, each mirror pair copied with probability .15."""
    out = []
    for page in latin:
        if fold == "F1":
            out.append([[blind.plant([(0, w)], rng)[0][1] for w in line] for line in page])
        elif fold == "F2":
            out.append([list(blind.plant([(0, tuple(line))], rng)[0][1]) for line in page])
        else:
            lines = []
            for line in page:
                flat = blind.plant([(0, tuple(g for w in line for g in w))], rng)[0][1]
                words, start = [], 0
                for w in line:
                    words.append(flat[start:start + len(w)])
                    start += len(w)
                lines.append(words)
            out.append(lines)
    return out


def main():
    letters = re.compile(r"[a-z]")
    base_v, base_l = reviewed.voynich(), reviewed.macer()
    toggles = (
        ("reviewed", base_v, base_l, (), False),
        ("single_letter_glyphs", reviewed.voynich(glyph=letters), base_l, (), False),
        ("odd_words_stripped", reviewed.voynich(keep_odd=True), base_l, (), False),
        ("braces_kept", reviewed.voynich(True), base_l, (), False),
        ("rosettes_page_kept", reviewed.voynich(page=r"f\w+"), base_l, (), False),
        ("latin_blind_parse", base_v, blind.macer(), (), False),
        ("distance_null_whole_text", base_v, base_l, ("distance",), False),
        ("position_null_whole_text", base_v, base_l, ("position",), False),
        ("plant_per_pair", base_v, base_l, (), True),
    )
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["step", "text", "fold", "diff", "pct1", "pattern"])
    for step, voynich, latin, nulls, per_pair in toggles:
        for fold in FOLDS:
            for text, pages in (("voynich", voynich), ("latin", latin), ("planted", None)):
                fixed = None if pages is None else columns(pages, fold, nulls)
                runs = []
                for k in range(RERUNS):
                    rng = random.Random(f"t1440 toggle {text} {fold} {k}")
                    data = fixed
                    if pages is None:
                        seeded = random.Random(f"t1440 plant {k}")
                        planted = (pair_planted(latin, fold, seeded) if per_pair
                                   else reviewed.plant(latin, seeded))
                        data = columns(planted, fold, nulls)
                    runs.append(reviewed.measure(data, rng))
                diff = statistics.fmean(r["diff"] for r in runs)
                low = statistics.fmean(r["pct1"] for r in runs)
                writer.writerow([step, text, fold, f"{diff:+.4f}", f"{low:+.4f}",
                                 "yes" if low > 0 else "no"])


if __name__ == "__main__":
    main()
