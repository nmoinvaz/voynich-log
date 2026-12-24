"""Exploratory (coordinator, 2026-12-24), after T1780: see results/t1776/explore.md. Usage: python3 -B scripts/t1776_explore_diag.py <repo>"""
import sys, math, random, collections, importlib.util
sys.path.insert(0, sys.argv[1] + '/scripts')
spec = importlib.util.spec_from_file_location('m', sys.argv[1] + '/scripts/t1776_explore.py')
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, cut, take = ns['L'], ns['cut'], ns['take']
def parts(pairs):
    n = len(pairs); cx = collections.Counter(x for x, _ in pairs); cy = collections.Counter(y for _, y in pairs)
    tot = dg = 0.0
    for (x, y), c in collections.Counter(pairs).items():
        t = c / n * math.log2(c * n / (cx[x] * cy[y])); tot += t
        if x == y: dg += t
    return tot, dg, sum(c for (x, y), c in collections.Counter(pairs).items() if x == y) / n
def stats(lines, rng):
    pairs = [(x, y) for l in lines for x, y in zip(l, l[1:])]
    tot, dg, same = parts(pairs); xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; sh = []
    for _ in range(5):
        rng.shuffle(ys); sh.append(parts(list(zip(xs, ys))))
    st = sum(s[0] for s in sh) / 5; sd = sum(s[1] for s in sh) / 5; ss = sum(s[2] for s in sh) / 5
    return tot - st, (tot - dg) - (st - sd), same, ss
rng = random.Random(7)
print("| text | merge | link | link without same-word neighbors | same-word neighbors | expected by chance |\n|---|---|---:|---:|---:|---:|")
v = L.voynich()
texts = [('Voynich ZL A', [[tuple(w) for w in l] for l in v['ZL A']]), ('Voynich ZL B', [[tuple(w) for w in l] for l in v['ZL B']])]
for lang in ('Latin', 'Italian'):
    words = [tuple(w) for s in L.sentences(lang) for w in s]; texts.append((lang, [words[i:i + 9] for i in range(0, len(words), 9)]))
for name, lines in texts:
    lines = take(lines)
    for label, a, b in (('none', 0, 0), ('full (T1776)', 9, 9)):
        m = [[cut(w, a, b) for w in l] for l in lines]
        lk, off, same, ss = stats(m, rng)
        print(f"| {name} | {label} | {lk:.3f} | {off:.3f} | {same:.1%} | {ss:.1%} |")
