"""Exploratory (coordinator, 2026-12-24), after T1780: see results/t1776/explore.md. Usage: python3 -B scripts/t1776_explore_dist.py <repo>"""
import sys, math, random, collections
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
sys.path.insert(0, sys.argv[1] + '/scripts'); ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, cut, take = ns['L'], ns['cut'], ns['take']
def mi(ps):
    n = len(ps); cx = collections.Counter(x for x, _ in ps); cy = collections.Counter(y for _, y in ps)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(ps).items())
def link(lines, d, rng, n):
    pairs = [(l[i], l[i + d]) for l in lines for i in range(len(l) - d) if l[i] != l[i + d]]
    pairs = rng.sample(pairs, min(n, len(pairs)))
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; sh = []
    for _ in range(5): rng.shuffle(ys); sh.append(mi(list(zip(xs, ys))))
    return mi(pairs) - sum(sh) / 5
rng = random.Random(9)
v = L.voynich()
texts = [('Voynich ZL A', [[tuple(w) for w in l] for l in v['ZL A']]), ('Voynich ZL B', [[tuple(w) for w in l] for l in v['ZL B']])]
for lang in ('Latin', 'Italian'):
    words = [tuple(w) for s in L.sentences(lang) for w in s]; texts.append((lang, [words[i:i + 9] for i in range(0, len(words), 9)]))
print("| text | merge | d=1 | d=2 | d=3 | d=4 | d=4 over d=1 |\n|---|---|---:|---:|---:|---:|---:|")
for name, lines in texts:
    lines = take(lines)
    for label, a, b in (('none', 0, 0), ('full', 9, 9)):
        m = [[cut(w, a, b) for w in l] for l in lines]
        n = min(sum(max(0, len(l) - 4) for l in m), 6000)
        vals = [link(m, d, rng, n) for d in (1, 2, 3, 4)]
        print(f"| {name} | {label} | " + " | ".join(f"{x:.3f}" for x in vals) + f" | {vals[3] / vals[0]:.0%} |")
