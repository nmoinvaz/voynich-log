"""Gate measures shared by T455-T461: edge MI in bits, singleton share, H1 and h2.
A text is a list of lines, a line a list of words, a word a sequence of symbols (glyph tokens or letters).
Compare texts only at equal token counts (cut with `first`): singleton share and MI both move with length."""
import math, random
from collections import Counter


def _mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def _h(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def first(lines, n):
    """The leading lines holding n tokens, the last line cut."""
    out, k = [], 0
    for ln in lines:
        if k >= n: break
        out.append(ln[:n - k]); k += len(out[-1])
    return out


def edge_pairs(lines, across=False):
    """(last symbol of word i, first symbol of word i+1), within lines or also across line breaks."""
    ws = [w for ln in lines for w in ln] if across else None
    if across: return [(a[-1], b[0]) for a, b in zip(ws, ws[1:])]
    return [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]


def edge_mi(lines, across=False):
    return _mi(edge_pairs(lines, across))


def edge_excess(lines, across=False, reps=20, seed=0):
    """Edge MI minus its mean with the second members shuffled."""
    p = edge_pairs(lines, across); rnd = random.Random(seed); ys = [y for _, y in p]
    null = sum(_mi(list(zip((x for x, _ in p), rnd.sample(ys, len(ys))))) for _ in range(reps)) / reps
    return _mi(p) - null


def singleton_share(lines):
    c = Counter(tuple(w) for ln in lines for w in ln); return sum(v == 1 for v in c.values()) / len(c)


def stream(lines, sep=" "):
    """Symbols of the text in order, a separator between words and at each line end."""
    out = []
    for ln in lines:
        for w in ln: out.extend(w); out.append(sep)
    return out


def h1(lines, sep=" "):
    return _h(Counter(stream(lines, sep)))


def h2(lines, sep=" "):
    """Conditional entropy of a symbol given the one before: H(pairs) - H(first members)."""
    s = stream(lines, sep); return _h(Counter(zip(s, s[1:]))) - _h(Counter(s[:-1]))
