#!/usr/bin/env python3
"""T1352 first-pass recount of T204, under the conventions of results/t1352/plan.md."""
import argparse
import html
import json
import math
import random
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"


def voynich(language):
    paragraphs, current, page_language = [], None, None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", raw)
            page_language = found.group(1) if found else None
            current = None
            continue
        locus = re.match(r"<f\w+\.\w+,(..\w?)[^>]*>\s*(.*)", raw)
        if not locus or "P" not in locus.group(1):
            continue
        text = locus.group(2)
        if "<%>" in text:
            current = []
        if current is None:
            continue
        current.append(voynich_words(text))
        if "<$>" in text:
            if page_language == language and len(current) >= 3:
                paragraphs.append([[w for w in line if "p" not in w and "f" not in w]
                                   for line in current])
            current = None
    return paragraphs


def voynich_words(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "*", text)
    text = re.sub(r"[{}']", "", text).lower()
    return [w for w in re.split(r"[.,\s]+", text) if w]


def letters(text):
    return re.findall(r"[^\W\d_]+", text.lower())


def eights(words):
    return [words[i:i + 8] for i in range(0, len(words), 8)]


def latin():
    chapters = {}
    for seg in ET.parse(DL / "bible/Latin.xml").iter():
        if seg.tag.endswith("seg") and seg.get("type") == "verse":
            chapter = seg.get("id").rsplit(".", 1)[0]
            chapters.setdefault(chapter, []).extend(letters(seg.text or ""))
    return [p for p in (eights(words) for words in chapters.values()) if len(p) >= 3]


def apicius_first(paragraphs):
    words = []
    for n in range(1, 6):
        page = (DL / f"apicius/apicius{n}.shtml").read_text(encoding="latin-1")
        page = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", page)
        words += letters(html.unescape(re.sub(r"<[^>]*>", " ", page)))
    lines = [line for line in eights(words) if len(line) == 8]
    return [[lines[i % len(lines)]] + p[1:] for i, p in enumerate(paragraphs)]


def word_counts(words):
    """Counts keyed by (length, pair), and by (length, None) for the number of words."""
    counts = Counter()
    for w in words:
        n = len(w)
        counts[n, None] += 1
        edged = ["^", *w, "$"]
        for pair in zip(edged, edged[1:]):
            counts[n, pair] += 1
    return counts


def js_matched(first, later):
    p, q = Counter(), Counter()
    for (n, pair), c in first.items():
        if pair is not None:
            p[pair] += c
    for (n, pair), c in later.items():
        if pair is not None and first[n, None] and later[n, None]:
            q[pair] += c * first[n, None] / later[n, None]
    np, nq = sum(p.values()), sum(q.values())
    total = 0.0
    for pair in sorted(p.keys() | q.keys()):
        a, b = p[pair] / np, q[pair] / nq
        m = (a + b) / 2
        if a:
            total += a * math.log2(a / m) / 2
        if b:
            total += b * math.log2(b / m) / 2
    return total


def measure(paragraphs, draws, seed):
    first_words = [w for p in paragraphs for w in p[0]]
    later_words = [w for p in paragraphs for line in p[1:] for w in line]
    all_later = word_counts(later_words)
    observed = js_matched(word_counts(first_words), all_later)
    rng = random.Random(seed)
    nulls = {"as_ruled": [], "size_matched": []}
    for _ in range(draws):
        drawn = []
        for p in paragraphs:
            drawn += p[rng.randrange(1, len(p))]
        counts = word_counts(drawn)
        rest = all_later.copy()
        rest.subtract(counts)
        nulls["as_ruled"].append(js_matched(counts, rest))
        cut = drawn[:]
        rng.shuffle(cut)
        nulls["size_matched"].append(js_matched(word_counts(cut[:len(first_words)]), rest))
    out = {"paragraphs": len(paragraphs), "first_words": len(first_words),
           "later_words": len(later_words), "js": observed}
    for form, values in nulls.items():
        mean = sum(values) / len(values)
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / max(len(values) - 1, 1))
        out[form] = {"null_mean": mean, "null_sd": sd,
                     "p": (1 + sum(v >= observed for v in values)) / (len(values) + 1)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--draws", type=int, default=200)
    args = ap.parse_args()
    base = latin()
    rows = {"latin": base, "apicius": apicius_first(base),
            "voynich_a": voynich("A"), "voynich_b": voynich("B")}
    result = {name: measure(p, args.draws, f"1352:{name}") for name, p in rows.items()}
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
