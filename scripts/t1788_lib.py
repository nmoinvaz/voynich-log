"""T1788 units and statistic. plan.md in results/t1788 fixes every choice."""
import collections
import math
import random
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1763_load as N  # noqa: E402

NTOK = 11000
NRUNS = 5
WRITERS = ('9', '1', '7')
SEED = 1788


# runs, cut and link are copied unchanged from scripts/t1776_explore.py at a5bf2c8f
def runs(w):
    out = []
    for g in w:
        g = 'ch' if g == 'sh' else g
        if out and g == out[-1] and g in ('e', 'i', 'l', 's', 't', 'm', 'n', 'c', 'p', 'r', 'f'): continue
        out.append(g)
    return tuple(out)
def cut(w, a, b):
    if a == 9: return cut(runs(w), 1, 1)
    if len(w) <= 2: return tuple(w)
    c = tuple(w[a:len(w) - b] if b else w[a:])
    return c if c else tuple(w)
def link(lines, rng):
    pairs = [(x, y) for l in lines for x, y in zip(l, l[1:])]
    def mi(ps):
        n = len(ps); cx = collections.Counter(x for x, _ in ps); cy = collections.Counter(y for _, y in ps)
        return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(ps).items())
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; sh = []
    for _ in range(5):
        rng.shuffle(ys); sh.append(mi(list(zip(xs, ys))))
    return mi(pairs) - sum(sh) / len(sh)


def folded(token):
    text = unicodedata.normalize('NFD', token.lower()).translate(N.PLAIN)
    return tuple(c for c in text if unicodedata.category(c)[0] == 'L')


def as_written(token):
    return tuple(N.graphemes(token.lower()))


def written_lines():
    """[(writer, text)] for every used line, in page order."""
    book_pages, stats = N.pages()
    return [line for _, _, lines in book_pages for line in lines], stats


def words(lines, writer=None, spell=folded):
    """One list of words per written line; writer None pools every writer."""
    out = []
    for who, text in lines:
        if writer is not None and who != writer:
            continue
        line = [w for w in (spell(t) for t in text.split() if N.BROKEN not in t) if w]
        if line:
            out.append(line)
    return out


def segments(lines, k=NRUNS):
    """The first k disjoint runs of NTOK words, all with k None; a line over a boundary is split."""
    out, cur, n = [], [], 0
    for line in lines:
        while line:
            part = line[:NTOK - n]
            cur.append(part)
            n += len(part)
            line = line[len(part):]
            if n == NTOK:
                out.append(cur)
                if len(out) == k:
                    return out
                cur, n = [], 0
    return out


def chunks(run, size=9):
    flat = [w for line in run for w in line]
    return [flat[i:i + size] for i in range(0, len(flat), size)]


def score(lines, seed=SEED):
    """Link before and after the merge, G, and the type counts."""
    merged = [[cut(w, 9, 9) for w in line] for line in lines]
    before = link(lines, random.Random(seed))
    after = link(merged, random.Random(seed))
    out = {'before': before, 'after': after, 'G': after / before if before > 0 else None}
    for key, text in (('', lines), ('_merged', merged)):
        c = collections.Counter(w for line in text for w in line)
        out['types' + key] = len(c)
        out['oneoff' + key] = sum(v == 1 for v in c.values()) / len(c)
    return out


def alphabet(lines):
    return sorted({g for line in lines for w in line for g in w})


# plant follows scripts/t1776_explore_plant_german.py, with the alphabet passed in
def plant(lines, n, letters, rng):
    spell = {}
    def sp(w):
        if w not in spell:
            vs = [w]
            while len(vs) < n:
                v = list(w)
                if len(v) > 2:
                    v[0 if rng.random() < .5 else -1] = rng.choice(letters)
                else:
                    v.append(rng.choice(letters))
                vs.append(tuple(v))
            spell[w] = vs
        return rng.choice(spell[w])
    return [[sp(w) for w in l] for l in lines]


def plant_inner(lines, n, letters, rng):
    """As plant, but the changed letter is never first or last; words under 3 letters stay."""
    spell = {}
    def sp(w):
        if w not in spell:
            vs = [w]
            while len(vs) < n:
                v = list(w)
                if len(v) > 2:
                    v[rng.randrange(1, len(v) - 1)] = rng.choice(letters)
                vs.append(tuple(v))
            spell[w] = vs
        return rng.choice(spell[w])
    return [[sp(w) for w in l] for l in lines]
