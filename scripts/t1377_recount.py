"""Blind recount of T217: does the previous word add to its last glyph?"""
import math
import random
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
DRAWS = 500
SEED = 980


def voynich():
    lines = {"A": [], "B": []}
    lang = None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(1))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^>,]+,.(\w)\w*(?:;\w)?>\s*(.*)", raw)
        if not locus or locus.group(1) != "P" or lang not in lines:
            continue
        text = re.sub(r"<![^>]*>", "", locus.group(2))
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "").lower()
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
        lines[lang].append(words)
    return lines


def latin_words(path):
    root = ET.parse(path).getroot()
    if path.name == "Latin.xml":
        parts = ["".join(e.itertext()) for e in root.iter() if e.tag.endswith("seg")]
    else:
        body = next(e for e in root.iter() if e.tag.endswith("}body") or e.tag == "body")
        parts = list(body.itertext())
    text = unicodedata.normalize("NFKD", " ".join(parts).lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall("[a-z]+", text)


def cut(words, layout):
    lines, at = [], 0
    for line in layout:
        lines.append(words[at:at + len(line)])
        at += len(line)
    assert at <= len(words)
    return lines


def cells_of(lines):
    cells = defaultdict(list)
    for line in lines:
        for prev, word in zip(line, line[1:]):
            cells[word[1:], prev[-1]].append((word[0], prev))
    return [v for _, v in sorted(cells.items()) if len(v) >= 10 and len({f for f, _ in v}) >= 2]


def measure(lines):
    cells = cells_of(lines)
    total = sum(map(len, cells))
    firsts = [[f for f, _ in c] for c in cells]
    prevs = [[p for _, p in c] for c in cells]
    xlog = [0.0] + [k * math.log2(k) for k in range(1, max(map(len, cells)) + 1)]
    # n x MI = sum joint - sum first - sum prev + n log n, only the joint term moves in a shuffle
    fixed = sum(xlog[len(c)] - sum(xlog[v] for v in Counter(f).values())
                - sum(xlog[v] for v in Counter(p).values())
                for c, f, p in zip(cells, firsts, prevs))

    def mi():
        joint = math.fsum(xlog[v] for f, p in zip(firsts, prevs)
                          for v in Counter(zip(f, p)).values())
        return (joint + fixed) / total

    observed = mi()
    rng = random.Random(SEED)
    null = []
    for _ in range(DRAWS):
        for f in firsts:
            rng.shuffle(f)
        null.append(mi())
    mean = math.fsum(null) / DRAWS
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    hits = sum(x >= observed - 1e-12 for x in null)
    return {"tokens": total, "cells": len(cells), "mi": observed, "null": mean,
            "excess": observed - mean, "se": sd / math.sqrt(DRAWS), "hits": hits,
            "p": (hits + 1) / (DRAWS + 1)}


def main():
    v = voynich()
    texts = {"Latin": cut(latin_words(DL / "bible/Latin.xml"), v["B"]),
             "Pliny": cut(latin_words(DL / "pliny/phi0978.phi001.perseus-lat2.xml"), v["B"]),
             "A": v["A"], "B": v["B"]}
    res = {name: measure(lines) for name, lines in texts.items()}
    for name, r in res.items():
        words = sum(map(len, texts[name]))
        print(f"{name}: lines={len(texts[name])} words={words} tokens={r['tokens']} "
              f"cells={r['cells']} mi={r['mi']:.6f} null={r['null']:.6f} "
              f"excess={r['excess']:+.6f} se={r['se']:.6f} hits={r['hits']} p={r['p']:.6f} "
              f"share={100 * r['excess'] / res['Latin']['excess']:.3f}")


if __name__ == "__main__":
    main()
