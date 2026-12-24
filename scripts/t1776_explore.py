"""Exploratory (coordinator, 2026-12-24): merge word variants at the edges (T225 core) and in the core, then compare types, one-offs and the link between neighboring words with Latin and Italian under the same merge. Usage: python3 -B scripts/t1776_explore.py <repo>"""
import sys, math, random, collections
sys.path.insert(0, sys.argv[1] + '/scripts')
import t1768_lib as L
NTOK = 11000
CUTS = (('none', 0, 0), ('first glyph merged', 1, 0), ('last glyph merged', 0, 1), ('both merged', 1, 1), ('both + core twins merged', 9, 9))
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
def take(lines):
    out, n = [], 0
    for l in lines:
        if n >= NTOK: break
        l = l[:NTOK - n]; out.append(l); n += len(l)
    return out
def rows(name, lines, rng):
    lines = take(lines)
    for label, a, b in CUTS:
        m = [[cut(w, a, b) for w in l] for l in lines]; toks = [w for l in m for w in l]
        c = collections.Counter(toks); one = sum(v == 1 for v in c.values())
        print(f"| {name} | {label} | {len(c)} | {one / len(c):.0%} | {link(m, rng):.2f} |")
rng = random.Random(1776)
print("| text | merge | types | one-off types | link to neighbor, bits |\n|---|---|---:|---:|---:|")
v = L.voynich()
for k in ('ZL A', 'ZL B'): rows('Voynich ' + k, [[tuple(w) for w in l] for l in v[k]], rng)
for lang in ('Latin', 'Italian'):
    words = [tuple(w) for s in L.sentences(lang) for w in s]
    rows(lang, [words[i:i + 9] for i in range(0, len(words), 9)], rng)
