"""T1525, exploratory: change one unstated step at a time and report the ten values.

Usage: t1525_toggles.py IVTFF
"""
import random
import re
import statistics
import sys
from collections import Counter

import t1525_judged as j
from t1525_recount import GLYPH, HANDS, edge_mi, neighbors, relative_share


def load(path, loci, anypage):
    hand, pages = {}, {}
    name = r"<(f[0-9A-Za-z]+)" if anypage else j.PAGE
    kind = r"[@+*=~&]?P\w?" if loci == "P" else r"[^>]*"
    with open(path, encoding="utf-8") as f:
        for raw in f:
            head = re.match(name + r">\s", raw)
            if head:
                h = re.search(r"\$H=(\d)", raw)
                if h:
                    hand[head[1]] = h[1]
                continue
            m = re.match(name + r"\.\d+," + kind + r">\s*(.*)", raw)
            if not m or m[1] not in hand:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
            words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,]", t.strip()) if re.fullmatch(r"[a-z]+", w)]
            if words:
                pages.setdefault(m[1], []).append(words)
    return {h: [pages[p] for p in pages if hand[p] == h] for h in HANDS}


def values(pages, near, unit, within_line, across_pages):
    """pages is a list of pages, each a list of lines."""
    def one(ps):
        flat = [[w for line in p for w in line] for p in ps]
        mi = edge_mi(ps if within_line else [[p] for p in flat])
        streams = [[unit(w) for w in p] for p in flat]
        if across_pages:
            streams = [[w for p in streams for w in p]]
        total = sum(map(len, streams))
        return mi, 100 * sum(relative_share(s, near) * len(s) for s in streams) / total

    def shuffle(p, rng):
        words = [w for line in p for w in line]
        it = iter(rng.sample(words, len(words)))
        return [[next(it) for _ in line] for line in p]

    real = one(pages)
    rng = random.Random(1525)
    draws = [one([shuffle(p, rng) for p in pages]) for _ in range(j.OWN)]
    return [real[i] - statistics.mean(d[i] for d in draws) for i in (0, 1)]


def main():
    letters = lambda w: tuple("".join(w))
    base = dict(loci="P", anypage=False, unit=letters, within_line=False, across_pages=False)
    cases = {"code_convention": {}, "all_loci": {"loci": "all"}, "fRos_included": {"anypage": True},
             "near_on_glyphs": {"unit": tuple}, "mi_pairs_within_line": {"within_line": True},
             "near_across_pages": {"across_pages": True}}
    print("case,hand,words,mi_excess,near_excess_pct")
    for name, change in cases.items():
        c = base | change
        hands = load(sys.argv[1], c["loci"], c["anypage"])
        near = neighbors(list(dict.fromkeys(c["unit"](w) for ps in hands.values() for p in ps for l in p for w in l)))
        for h, pages in hands.items():
            mi, nr = values(pages, near, c["unit"], c["within_line"], c["across_pages"])
            words = sum(len(l) for p in pages for l in p)
            print(f"{name},{h},{words},{mi:.4f},{nr:.3f}")


if __name__ == "__main__":
    main()
