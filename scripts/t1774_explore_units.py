"""Exploratory (coordinator, 2026-12-24): do Voynich words behave like words, word halves, syllables or joined words? Usage: python3 -B scripts/t1774_explore_units.py <repo> Latin,Italian"""
import sys, math, random, re, collections
sys.path.insert(0, sys.argv[1] + '/scripts')
import t1768_lib as L
NTOK = 11000
V = set('aeiouy')
KEEP = {'pr','br','tr','dr','cr','gr','pl','bl','cl','fl','ph','th','ch','qu'}
def syllables(w):
    w = ''.join(w); out, cur, i = [], '', 0
    idx = [k for k, c in enumerate(w) if c in V]
    if len(idx) < 2: return [w]
    cuts = []
    for a, b in zip(idx, idx[1:]):
        gap = w[a + 1:b]
        if b == a + 1: continue  # vowel pair kept together
        if len(gap) == 1: cuts.append(a + 1)
        elif gap[-2:] in KEEP: cuts.append(b - 2)
        else: cuts.append(b - 1)
    cuts = sorted(set(c for c in cuts if 0 < c < len(w)))
    parts, s = [], 0
    for c in cuts: parts.append(w[s:c]); s = c
    parts.append(w[s:]); return [p for p in parts if p]
def halves(w):
    sy = syllables(w)
    if len(sy) < 2: return [''.join(w)]
    k = len(sy) // 2; return [''.join(sy[:k]), ''.join(sy[k:])]
def mi_corr(lines, rng):
    pairs = [(a, b) for l in lines for a, b in zip(l, l[1:])]
    def mi(ps):
        n = len(ps); cx = collections.Counter(x for x, _ in ps); cy = collections.Counter(y for _, y in ps)
        return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(ps).items())
    ys = [b for _, b in pairs]; out = []
    for _ in range(5):
        rng.shuffle(ys); out.append(mi(list(zip([a for a, _ in pairs], ys))))
    return mi(pairs) - sum(out) / len(out)
def row(name, lines, rng):
    toks, kept = [], []
    for l in lines:
        if len(toks) >= NTOK: break
        l = l[:NTOK - len(toks)]; toks += l; kept.append(l)
    c = collections.Counter(toks); single = sum(1 for v in c.values() if v == 1)
    print(f"| {name} | {len(toks)} | {len(c)} | {single / len(c):.0%} | {mi_corr(kept, rng):.2f} |")
rng = random.Random(1)
print("| text and cut | tokens | types | one-off types | link to neighbor, bits |\n|---|---:|---:|---:|---:|")
v = L.voynich()
for k in ('ZL A', 'ZL B'): row('Voynich ' + k, [[''.join(w) for w in l] for l in v[k]], rng)
for lang in sys.argv[2].split(','):
    words = [''.join(w) for s in L.sentences(lang) for w in s]
    lines = [words[i:i + 9] for i in range(0, len(words), 9)]
    row(f'{lang}, words', lines, rng)
    row(f'{lang}, word halves', [[h for w in l for h in halves(w)] for l in lines], rng)
    row(f'{lang}, syllables', [[s for w in l for s in syllables(w)] for l in lines], rng)
    row(f'{lang}, two words joined', [[''.join(l[i:i + 2]) for i in range(0, len(l), 2)] for l in lines], rng)
