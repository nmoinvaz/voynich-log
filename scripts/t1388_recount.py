"""Recount of T060: edge MI excess by word-pair position along the line (ZL3b).

usage: t1388_recount.py DL OUT [--draws N] [--shuffles K] [--sample M]
"""
import argparse
import csv
import math
import random
import re
import statistics
from collections import Counter
from pathlib import Path

CELLS = ["first", "2", "3", "4", "5", "6+", "last"]


def clean(text, loader):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    if loader == "deleted":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    words = (re.sub(r"[^a-z]", "", w.lower()) for w in re.split(r"[.,\s]+", text))
    return [w for w in words if w]


def lines(path, loader):
    lang = {}
    for raw in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = found.group(1) if found else None
            continue
        locus = re.match(r"<(f\w+)\.[^,>]*,.(\w+)[^>]*>\s+(.*)", raw)
        if locus and locus.group(2).startswith("P"):
            yield lang.get(locus.group(1)), clean(locus.group(3), loader)


def cells(path, loader):
    out = {a: {c: [] for c in CELLS} for a in "AB"}
    for lang, words in lines(path, loader):
        if lang not in out:
            continue
        pairs = [(a[-1], b[0]) for a, b in zip(words, words[1:])]
        for i, pair in enumerate(pairs):
            if i == 0:
                cell = "first"
            elif i == len(pairs) - 1:
                cell = "last"
            else:
                cell = str(i + 1) if i < 5 else "6+"
            out[lang][cell].append(pair)
    return out


def mi(left, right):
    n = len(left)
    joint, l, r = Counter(zip(left, right)), Counter(left), Counter(right)
    return sum(c * math.log2(c * n / (l[a] * r[b])) for (a, b), c in joint.items()) / n


def draw(pairs, rng, size, shuffles):
    sample = rng.sample(pairs, min(size, len(pairs)))
    left = [a for a, _ in sample]
    right = [b for _, b in sample]
    observed = mi(left, right)
    null = 0.0
    for _ in range(shuffles):
        rng.shuffle(right)
        null += mi(left, right)
    return observed - null / shuffles


def maxdev(values):
    mean = sum(values) / len(values)
    return max(abs(v - mean) / mean for v in values)


def measure(table, draws, shuffles, size, seed):
    per = {}
    for c in CELLS:
        rng = random.Random(f"{seed}-{c}")
        per[c] = [draw(table[c], rng, size, shuffles) for _ in range(draws)]
    means = {c: statistics.fmean(per[c]) for c in CELLS}
    sds = {c: statistics.stdev(per[c]) for c in CELLS}
    small = [maxdev([statistics.fmean(per[c][k:k + 5]) for c in CELLS])
             for k in range(0, draws - 4, 5)]
    return means, sds, maxdev(list(means.values())), statistics.fmean(small), statistics.stdev(small)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--shuffles", type=int, default=1)
    ap.add_argument("--sample", type=int, default=1000)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "cells.csv").open("w", newline="") as cf, \
         (args.out / "devs.csv").open("w", newline="") as df:
        cw, dw = csv.writer(cf, lineterminator="\n"), csv.writer(df, lineterminator="\n")
        cw.writerow(["loader", "lang", "cell", "pairs", "excess", "sd"])
        dw.writerow(["loader", "lang", "maxdev_of_means", "mean_maxdev_5draw", "sd_maxdev_5draw"])
        for loader in ("deleted", "kept"):
            tables = cells(args.dl / "ivtff" / "ZL3b-n.txt", loader)
            for lang, table in tables.items():
                means, sds, dev, small, sdsmall = measure(
                    table, args.draws, args.shuffles, args.sample, f"{loader}-{lang}")
                for c in CELLS:
                    cw.writerow([loader, lang, c, len(table[c]), f"{means[c]:.5f}", f"{sds[c]:.5f}"])
                dw.writerow([loader, lang, f"{dev:.4f}", f"{small:.4f}", f"{sdsmall:.4f}"])


if __name__ == "__main__":
    main()
