"""Recount of T274: median page overdispersion of Voynich B with words permuted within groups.

usage: t1493_recount.py DL_DIR OUT_DIR [--draws N]
"""
import argparse
import csv
import random
import re
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path
from statistics import fmean, median, stdev

BOOTS = 1000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
HEADER = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(.*)")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[^,>]+,.(.)[^>]*>\s*(.*)")


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "").replace("'", "")


def load_pages(path):
    pages = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        if m := HEADER.match(line):
            pages[m[1]] = {"name": m[1], "tags": dict(re.findall(r"\$(\w)=(\w)", m[2])), "words": []}
        elif (m := LOCUS.match(line)) and m[2] == "P":
            words = re.split(r"[.,]+", clean(m[3]).strip())
            pages[m[1]]["words"] += [w for w in words if re.fullmatch(r"[a-z]+", w)]
    return list(pages.values())


def b_pages(pages):
    return [p for p in pages if p["tags"].get("L") == "B" and len(p["words"]) >= 30]


def word_parts(word):
    g = GLYPH.findall(word)
    return {
        "glyph": g,
        "first": [g[0]],
        "last": [g[-1]],
        "start": ["".join(g[:2])] if len(g) > 1 else [],
        "end": ["".join(g[-2:])] if len(g) > 1 else [],
        "word": [word],
    }


FAMILIES = (("glyph", 15), ("first", 8), ("last", 8), ("start", 10), ("end", 10), ("word", 20))


def features(pages):
    """Feature list and, per distinct word, its counts: one slot per feature plus the glyph count."""
    words = [w for p in pages for w in p["words"]]
    parts = {w: word_parts(w) for w in words}
    feats = []
    for family, top in FAMILIES:
        counts = Counter(x for w in words for x in parts[w][family])
        feats += [(family, x) for x, _ in counts.most_common(top)]
    feats.append(("length", ""))
    vectors = {}
    for w, p in parts.items():
        v = [len(p["glyph"]) if f == "length" else p[f].count(x) for f, x in feats]
        vectors[w] = v + [len(p["glyph"])]
    return feats, vectors


def pack(vector):
    return int.from_bytes(b"".join(n.to_bytes(4, "little") for n in vector), "little")


def unpack(total, slots):
    return memoryview(total.to_bytes(4 * slots, sys.byteorder)).cast("I").tolist()


class Stat:
    """Between-page weighted variance of every feature for one dealing of words to pages."""

    def __init__(self, pages, feats, vectors):
        self.packed = {w: pack(v) for w, v in vectors.items()}
        self.slots = len(feats) + 1
        self.is_glyph = [f == "glyph" for f, _ in feats]
        self.sizes = [len(p["words"]) for p in pages]

    def __call__(self, dealt):
        rows = [unpack(sum(words), self.slots) for words in dealt]
        columns = list(zip(*rows))
        glyphs = columns[-1]
        out = []
        for nums, is_glyph in zip(columns, self.is_glyph):
            dens = glyphs if is_glyph else self.sizes
            weight = sum(dens)
            mean = sum(nums) / weight
            out.append(sum(n * n / d for n, d in zip(nums, dens)) / weight - mean * mean)
        return out


def groupings(pages):
    tag = lambda key: [p["tags"].get(key, "?") for p in pages]
    return {
        "all": [0] * len(pages),
        "quire": tag("Q"),
        "hand": tag("H"),
        "section": tag("I"),
        "quire_section": list(zip(tag("Q"), tag("I"))),
        "runs4": [i // 4 for i in range(len(pages))],
    }


def run(pages, stat, labels, draws, seed):
    """Observed variances and one column of permuted variances per feature."""
    rng = random.Random(seed)
    words = [[stat.packed[w] for w in p["words"]] for p in pages]
    observed = stat(words)
    groups = {}
    for i, label in enumerate(labels):
        groups.setdefault(label, []).append(i)
    samples = []
    for _ in range(draws):
        dealt = list(words)
        for members in groups.values():
            pool = [w for i in members for w in words[i]]
            rng.shuffle(pool)
            at = 0
            for i in members:
                dealt[i] = pool[at:at + stat.sizes[i]]
                at += stat.sizes[i]
        samples.append(stat(dealt))
    return observed, list(zip(*samples)), len(groups)


def ratios(observed, means):
    return [o / m if m > 0 else 1.0 for o, m in zip(observed, means)]


def bootstrap_se(observed, columns, seed):
    rng = random.Random(seed)
    draws = len(columns[0])
    values = []
    for _ in range(BOOTS):
        pick = itemgetter(*rng.choices(range(draws), k=draws))
        values.append(median(ratios(observed, [sum(pick(c)) / draws for c in columns])))
    return stdev(values)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--draws", type=int, default=2000)
    args = ap.parse_args()
    pages = b_pages(load_pages(args.dl / "ivtff" / "ZL3b-n.txt"))
    feats, vectors = features(pages)
    stat = Stat(pages, feats, vectors)
    print(f"pages {len(pages)} words {sum(stat.sizes)} features {len(feats)}")
    args.out.mkdir(parents=True, exist_ok=True)
    summary, table = [], {}
    for name, labels in groupings(pages).items():
        observed, columns, n_groups = run(pages, stat, labels, args.draws, f"t1493-{name}")
        table[name] = ratios(observed, [fmean(c) for c in columns])
        se = bootstrap_se(observed, columns, f"t1493-boot-{name}")
        summary.append([name, len(pages), n_groups, f"{median(table[name]):.4f}", f"{se:.4f}", args.draws])
        print(*summary[-1], flush=True)
    with open(args.out / "medians.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["grouping", "pages", "groups", "median", "se", "draws"])
        w.writerows(summary)
    with open(args.out / "features.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "feature", *table])
        for i, (family, x) in enumerate(feats):
            w.writerow([family, x, *(f"{column[i]:.4f}" for column in table.values())])


if __name__ == "__main__":
    main()
