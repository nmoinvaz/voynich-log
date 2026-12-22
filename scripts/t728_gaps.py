"""Map native GC separator marks and IT boundaries onto identical glyph lines."""
from collections import Counter
from itertools import accumulate
from random import Random

import numpy as np

from t713_splits import flatten, map_words
from t714_glyphs import classify


def gaps(gc, separators):
    if len(gc) != len(separators) or any(s not in (".", ",", "-") for s in separators[1:]):
        raise ValueError("native separators differ")
    cuts = list(accumulate(map(len, gc)))[:-1]
    return dict(zip(cuts, separators[1:]))


def triples(zl, gc):
    glyphs, z = flatten(zl)
    stream, g = flatten(gc)
    if glyphs != stream:
        raise ValueError("glyphs differ")
    common = sorted(z & g)
    for a, b in zip(common, common[1:]):
        if any(a < pos < b for pos in z):
            continue
        inner = sorted(pos for pos in g if a < pos < b)
        if len(inner) == 2:
            yield a, *inner, b


def it_status(zl, it, event):
    kind = classify(zl, it)
    if kind != "identical":
        return kind
    a, x, y, b = event
    _, cuts = flatten(map_words(it))
    if not {a, b} <= cuts:
        return "crossing"
    inside = {p for p in cuts if a < p < b}
    if not inside:
        return "intact"
    return "same" if inside == {x, y} else "other"


def fraction(counts):
    available = counts[","]+counts["."]
    return counts[","]/available if available else None


def difference(pages):
    totals = [Counter(), Counter()]
    for left, right in pages:
        totals[0].update(left)
        totals[1].update(right)
    a, b = map(fraction, totals)
    return None if a is None or b is None else a-b


def interval(pages):
    rng = Random(728)
    pool = [pages[p] for p in sorted(pages)]
    draws = [difference(rng.choices(pool, k=len(pool))) for _ in range(2000)]
    valid = [x for x in draws if x is not None]
    if not valid:
        raise ValueError("no valid page contrasts")
    return (difference(pool), *np.percentile(valid, [2.5, 97.5])), len(draws)-len(valid)


def decide(bounds, triple, all_gaps):
    _, lo, hi = bounds
    if lo > 0:
        return "weak cuts"
    if lo <= 0 <= hi and triple < 1.5*all_gaps:
        return "explicit division"
    return "mixed"


def fixture(mutation):
    z = ("chab", "cd")
    g = ("ch", "a", "b", "c", "d")
    split = list(triples(map_words(z), map_words(g)))
    if split != [(0, 1, 2, 3)]:
        raise ValueError("compound span failed")
    flags = gaps(map_words(g), ["", ",", ".", "-", "," if mutation != "comma" else "."])
    if flags != {1: ",", 2: ".", 3: "-", 4: ","} or fraction(Counter(flags.values())) != 2/3:
        raise ValueError("uncertain spaces or breaks failed")
    cases = ((z, "intact"), (("ch", "ab", "cd"), "other"), (("ch", "a", "b", "cd"), "same"),
             (("ch", "abc", "d"), "crossing"), (("chab", None), "unreadable"), (("chab", "m"), "different"))
    event = (0, 1, 2, 4) if mutation == "it" else split[0]
    if any(it_status(z, it, event) != status for it, status in cases):
        raise ValueError("IT boundaries failed")
    first = Counter(",."), Counter("..")
    second = Counter(",,"), Counter(",,")
    repeated = [first, second] if mutation == "page" else [first, first, second]
    bounds, missing = interval({"a": first, "b": second})
    if (abs(difference(repeated)-1/3) > 1e-12 or difference([(Counter("-"), Counter("."))]) is not None
            or bounds != (.25, 0, .5) or missing):
        raise ValueError("paired page contrast failed")
    touch = (.1, 0 if mutation != "edge" else .001, .2)
    if (decide(touch, .2, .2) != "explicit division" or decide(touch, .375, .25) != "mixed"
            or decide((.2, .01, .3), .2, .2) != "weak cuts" or decide((-.2, -.3, -.1), .1, .2) != "mixed"):
        raise ValueError("decision endpoint failed")
