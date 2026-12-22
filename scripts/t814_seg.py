"""T814 stage 1 segmenters. Plan: results/t814/plan.md.

seg_lift: Morfessor-style MDL over word units (from T423) with its new-unit penalty
multiplier tuned on the Latin Bible control only (issue #417, stage 1). The positive
controls for Pliny and Italian are untouched test controls, and seg_lift never sees true
splits, the key, or any Voynich output; its only input is the cipher text's own word types.

Tuning record (Latin B, seed "mdl-b", split-match = share of words the segmenter splits as
the cipher did): multiplier 1.5 -> .769, 2 -> .803, 3 -> .823, 4 -> .827, 5 -> .836,
8 -> .802, 12 -> .770. The structure-informed re-split tried first (split a whole word
before its final vowel run) reduced split-match at every threshold when combined with MDL
(both the .70 baseline and the .83 bias-5 baseline), so it is not applied: blind, the
prefix/suffix boundary within a word is not recoverable from glyph structure alone (F666,
F728). The frozen segmenter is therefore MDL with multiplier 5.
"""
import collections, math, re

G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
VOW = set("eao")
CLOSE = set("ynrlmsg")
BIAS = 5.0


def seg_mdl(freq, rnd, epochs=10, bias=BIAS):
    """T423's segmenter: returns word type -> units, each unit (role, glyph string)."""
    V = len({g for w in freq for g in w}); lexbits = lambda u: ((len(u[1]) + 1) * math.log2(V + 1) + 1) * bias
    c = collections.Counter(); an = {}
    for w, f in sorted(freq.items()):
        k = rnd.randrange(1, len(w)) if len(w) > 1 and rnd.random() < .5 else len(w)
        an[w] = (("W", "".join(w)),) if k == len(w) else (("P", "".join(w[:k])), ("S", "".join(w[k:])))
        for u in an[w]: c[u] += f
    N = sum(c.values()); xl = lambda x: x * math.log2(x) if x > 0 else 0.0
    order = list(freq)
    for _ in range(epochs):
        rnd.shuffle(order); moved = 0
        for w in order:
            f = freq[w]; old = an[w]
            for u in old: c[u] -= f
            N -= f * len(old)
            opts = [(("W", "".join(w)),)] + [(("P", "".join(w[:k])), ("S", "".join(w[k:]))) for k in range(1, len(w))]
            def delta(a):
                d = xl(N + f * len(a)) - xl(N)
                for u in a: d -= xl(c[u] + f) - xl(c[u]); d += lexbits(u) if c[u] == 0 else 0.0
                return d
            best = min(opts, key=delta); an[w] = best; moved += best != old
            for u in best: c[u] += f
            N += f * len(best)
        if not moved: break
    return an


def seg_lift(pages, rnd, bias=BIAS):
    freq = collections.Counter(w for pg in pages for w in pg)
    an = seg_mdl(freq, rnd, bias=bias)
    return [[an[w] for w in pg] for pg in pages]


def seg_closer(pages, rnd=None):
    CLOSER = re.compile(r"(?:[ao]?i*[nrlmsg]|y)$")
    freq = collections.Counter(w for pg in pages for w in pg)
    an = {}
    for w in freq:
        s = "".join(w); m = CLOSER.search(s); k = m.start() if m else len(s)
        an[w] = (("W", s),) if k in (0, len(s)) else (("B", s[:k]), ("C", s[k:]))
    return [[an[w] for w in pg] for pg in pages]