"""T1525: independent recount of edge MI excess and neighbor-relative excess per hand.

Usage: t1525_recount.py IVTFF [--draws N] [--delete-braces]
"""
import argparse
import math
import random
import re
import statistics
from collections import Counter

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
HANDS = "12345"


def clean(text, delete_braces):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else text.replace("{", "").replace("}", "")
    text = text.replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def load(path, delete_braces):
    pages = {}
    head = None
    with open(path, encoding="latin-1") as f:
        for line in f:
            if line.startswith("#"):
                continue
            m = re.match(r"<(f[0-9A-Za-z]+)>\s*(.*)", line)
            if m:
                tags = dict(re.findall(r"\$(\w)=(\S)", m.group(2).replace(">", " ")))
                head = m.group(1)
                pages[head] = {"hand": tags.get("H"), "lang": tags.get("L", "?"), "lines": []}
                continue
            m = re.match(r"<(f[0-9A-Za-z]+)\.[^>]*>\s*(.*)", line)
            if m:
                words = [tuple(GLYPH.findall(w)) for w in clean(m.group(2), delete_braces)]
                if words:
                    pages[m.group(1)]["lines"].append(words)
    return pages


def edge_mi(pages):
    pairs = Counter((a[-1], b[0]) for page in pages for line in page for a, b in zip(line, line[1:]))
    n = sum(pairs.values())
    left, right = Counter(), Counter()
    for (a, b), c in pairs.items():
        left[a] += c
        right[b] += c
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in pairs.items())


def neighbors(types):
    """Map each type to the set of types at glyph edit distance exactly 1."""
    out = {t: set() for t in types}
    holes = {}
    for t in types:
        for i in range(len(t)):
            holes.setdefault(t[:i] + (None,) + t[i + 1:], []).append(t)
            short = t[:i] + t[i + 1:]
            if short in out:
                out[t].add(short)
                out[short].add(t)
    for group in holes.values():
        for a in group:
            out[a].update(b for b in group if b != a)
    return out


def relative_share(stream, near, window=10):
    hits = sum(not near[w].isdisjoint(stream[max(0, i - window):i]) for i, w in enumerate(stream))
    return hits / len(stream)


def shuffled(pages, rng):
    out = []
    for page in pages:
        words = [w for line in page for w in line]
        rng.shuffle(words)
        it = iter(words)
        out.append([[next(it) for _ in line] for line in page])
    return out


def flat(pages):
    return [w for page in pages for line in page for w in line]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--delete-braces", action="store_true")
    args = ap.parse_args()
    loaded = load(args.ivtff, args.delete_braces)
    near = neighbors(list(dict.fromkeys(w for p in loaded.values() for line in p["lines"] for w in line)))
    print("hand,lang,pages,words,mi_real,mi_excess,mi_sd,near_real,near_shuffle,near_excess,near_sd")
    for hand in HANDS:
        chosen = [p for p in loaded.values() if p["hand"] == hand and p["lines"]]
        pages = [p["lines"] for p in chosen]
        langs = "".join(sorted({p["lang"] for p in chosen}))
        rng = random.Random(1525 + int(hand))
        mi, nr = edge_mi(pages), relative_share(flat(pages), near)
        mis, nrs = [], []
        for _ in range(args.draws):
            s = shuffled(pages, rng)
            mis.append(edge_mi(s))
            nrs.append(relative_share(flat(s), near))
        print(f"{hand},{langs},{len(pages)},{len(flat(pages))},{mi:.6f},{mi - statistics.mean(mis):.6f},"
              f"{statistics.stdev(mis):.6f},{100 * nr:.4f},{100 * statistics.mean(nrs):.4f},"
              f"{100 * (nr - statistics.mean(nrs)):.4f},{100 * statistics.stdev(nrs):.4f}")


if __name__ == "__main__":
    main()
