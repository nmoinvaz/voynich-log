"""Exploratory (coordinator, 2026-12-24): how many free spellings per word bring Latin or Italian to the Voynich's word link and vocabulary? Usage: python3 -B scripts/t1776_explore_variants.py <repo>"""
import sys, math, random, collections
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
sys.path.insert(0, sys.argv[1] + '/scripts'); ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, take, link = ns['L'], ns['take'], ns['link']
def row(name, lines, rng):
    toks = [w for l in lines for w in l]; c = collections.Counter(toks); one = sum(v == 1 for v in c.values())
    print(f"| {name} | {len(c)} | {one / len(c):.0%} | {link(lines, rng):.3f} |")
rng = random.Random(1786)
print("| text | types | one-off types | link |\n|---|---:|---:|---:|")
v = L.voynich()
for k in ('ZL A', 'ZL B'): row('Voynich ' + k, take([[tuple(w) for w in l] for l in v[k]]), rng)
for lang in ('Latin', 'Italian'):
    words = [tuple(w) for s in L.sentences(lang) for w in s]
    lines = take([words[i:i + 9] for i in range(0, len(words), 9)])
    for n in (1, 2, 3, 4, 6, 10):
        m = [[w + (rng.randrange(n),) for w in l] for l in lines]
        row(f"{lang}, {n} spelling{'s' if n > 1 else ''} per word", m, rng)
