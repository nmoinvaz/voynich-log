"""Exploratory (coordinator, 2026-12-24): does the T1776 merge gain respond to medieval-style abbreviation? Latin Bible runs with suspensions and prefix marks planted. Usage: python3 -B scripts/t1776_explore_abbrev.py <repo>"""
import sys, random
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
sys.path.insert(0, sys.argv[1] + '/scripts'); ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, cut, link, NTOK = ns['L'], ns['cut'], ns['link'], ns['NTOK']
words = [''.join(w) for s in L.sentences('Latin') for w in s]
RULES = (('orum', 'oꝝ'), ('arum', 'aꝝ'), ('us', 'ꝰ'), ('um', 'ũ'), ('am', 'ã'), ('em', 'ẽ'), ('que', 'q;'), ('ur', 'ᷣ'), ('m', '̄'))
PRE = (('per', 'ꝑ'), ('pro', 'ꝓ'), ('con', 'ꝯ'))
def abbreviate(w, p, rng):
    if rng.random() < p:
        for a, b in PRE:
            if w.startswith(a) and len(w) > len(a) + 1: w = b + w[len(a):]; break
    if rng.random() < p:
        for a, b in RULES:
            if w.endswith(a) and len(w) > len(a) + 1: w = w[:-len(a)] + b; break
    return w
def G(lines, rng): return link([[cut(w, 9, 9) for w in l] for l in lines], rng) / link(lines, rng)
rng = random.Random(1789)
print('| run | raw G | abbreviated p .5 | p .8 | abbreviated words p .5 | types raw | types p .5 |\n|---|---:|---:|---:|---:|---:|---:|')
for i in range(5):
    seg = words[i * NTOK:(i + 1) * NTOK]
    raw = [[tuple(w) for w in seg[j:j + 9]] for j in range(0, NTOK, 9)]
    ab = [abbreviate(w, .5, rng) for w in seg]
    a5 = [[tuple(w) for w in ab[j:j + 9]] for j in range(0, NTOK, 9)]
    a8 = [[tuple(abbreviate(w, .8, rng)) for w in seg[j:j + 9]] for j in range(0, NTOK, 9)]
    share = sum(x != y for x, y in zip(ab, seg)) / NTOK
    print(f"| {i} | {G(raw, rng):.3f} | {G(a5, rng):.3f} | {G(a8, rng):.3f} | {share:.0%} | {len(set(seg))} | {len(set(ab))} |")
