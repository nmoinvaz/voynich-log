"""Exploratory (coordinator, 2026-12-24), after T1780: see results/t1776/explore.md. Usage: python3 -B scripts/t1776_explore_page.py <repo>"""
import sys, math, random, collections
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
sys.path.insert(0, sys.argv[1] + '/scripts'); ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, cut = ns['L'], ns['cut']
NTOK = 11000
def mi(ps):
    n = len(ps); cx = collections.Counter(x for x, _ in ps); cy = collections.Counter(y for _, y in ps)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(ps).items())
def measure(pages, rng):
    # pages: list of (page, list of lines); pairs of neighbors in a line, same-word pairs kept
    pairs = [(p, x, y) for p, lines in pages for l in lines for x, y in zip(l, l[1:])]
    real = mi([(x, y) for _, x, y in pairs]); g = []; w = []
    for _ in range(5):
        ys = [y for _, _, y in pairs]; rng.shuffle(ys); g.append(mi([(x, y) for (_, x, _), y in zip(pairs, ys)]))
        by = collections.defaultdict(list)
        for i, (p, _, y) in enumerate(pairs): by[p].append(i)
        ys2 = [None] * len(pairs)
        for p, idx in by.items():
            vals = [pairs[i][2] for i in idx]; rng.shuffle(vals)
            for i, v in zip(idx, vals): ys2[i] = v
        w.append(mi([(x, y) for (_, x, _), y in zip(pairs, ys2)]))
    G, W = sum(g) / 5, sum(w) / 5
    return real - G, real - W
def voy(key):
    recs = [r for r in L.lines(L.DL / 'ivtff/ZL3b-n.txt') if r[0] == key]
    pages, n = collections.OrderedDict(), 0
    for r in recs:
        if n >= NTOK: break
        l = [tuple(w) for w in r[2]][:NTOK - n]; n += len(l); pages.setdefault(r[1], []).append(l)
    return list(pages.items())
def lang(name, per_page):
    words = [tuple(w) for s in L.sentences(name) for w in s][:NTOK]
    lines = [words[i:i + 9] for i in range(0, len(words), 9)]; k = max(1, round(per_page / 9))
    return [(i, lines[i:i + k]) for i in range(0, len(lines), k)]
rng = random.Random(11)
print("| text | words per page | merge | link (whole-text shuffle) | link beyond page topic | topic share |\n|---|---:|---|---:|---:|---:|")
for key in 'AB':
    pages = voy(key); per = sum(len(l) for _, ls in pages for l in ls) / len(pages)
    for label, a, b in (('none', 0, 0), ('full', 9, 9)):
        m = [(p, [[cut(w, a, b) for w in l] for l in ls]) for p, ls in pages]
        g, w = measure(m, rng); print(f"| Voynich ZL {key} | {per:.0f} | {label} | {g:.3f} | {w:.3f} | {1 - w / g:.0%} |")
    for name in ('Latin', 'Italian'):
        pg = lang(name, per)
        for label, a, b in (('none', 0, 0), ('full', 9, 9)):
            m = [(p, [[cut(w, a, b) for w in l] for l in ls]) for p, ls in pg]
            g, w = measure(m, rng); print(f"| {name} (pages as {key}) | {per:.0f} | {label} | {g:.3f} | {w:.3f} | {1 - w / g:.0%} |")
