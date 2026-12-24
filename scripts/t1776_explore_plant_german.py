"""Power forecast (coordinator, 2026-12-24) for T1788: the T1776 merge gain on five 11,000-token runs of the German Bible, raw and with 2 or 3 planted edge spellings per word. Usage: python3 -B scripts/t1776_explore_plant_german.py <repo>"""
import sys, random, collections, string
src = open(sys.argv[1] + '/scripts/t1776_explore.py').read().split('rng = random.Random(1776)')[0]
sys.path.insert(0, sys.argv[1] + '/scripts'); ns = {}; exec(compile(src, 'm', 'exec'), ns)
L, cut, link, NTOK = ns['L'], ns['cut'], ns['link'], ns['NTOK']
lang = [n for n in L.names() if n.startswith('German')][0]
words = [tuple(w) for s in L.sentences(lang) for w in s]
print(lang, len(words), 'tokens')
def G(lines, rng):
    return link([[cut(w, 9, 9) for w in l] for l in lines], rng) / link(lines, rng)
def samples(words, k=5):
    out = []
    for i in range(k):
        seg = words[i * NTOK:(i + 1) * NTOK]
        if len(seg) < NTOK: break
        out.append([seg[j:j + 9] for j in range(0, NTOK, 9)])
    return out
letters = 'abcdefghiklmnoprstuwz'
def plant(lines, n, rng):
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
rng = random.Random(1788)
S = samples(words)
print('| sample | raw G | planted n=2 G | planted n=3 G |\n|---|---:|---:|---:|')
for i, s in enumerate(S):
    print(f"| {i} | {G(s, rng):.3f} | {G(plant(s, 2, rng), rng):.3f} | {G(plant(s, 3, rng), rng):.3f} |")
