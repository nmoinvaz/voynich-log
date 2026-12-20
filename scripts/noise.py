# Validity checks: (1) decoded samples; (2) does the strict search still find the scheme under scribal noise?
import sys, json, math, random, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np, strict, common
LAT, LAT23 = strict.LAT, strict.LAT23
def decode_sample(name, M, before, bases, perm, n=60):
    A, _, _, s2l, nslots = strict.model('lat'); rows = math.ceil(nslots / 6)
    seqs, K = strict.encode(strict.units(name, M, before, bases, 'test'), bases, 6, rows)
    L = strict.letter_maps(np.array([perm]), 6, rows, s2l, nslots, A)[0]
    return ''.join(LAT[L[u]] if L[u] < A else '·' for s in seqs for u in s)[:n]
raw = json.load(open(W + 'strict_raw.json'))
def best(name):
    c = min((c for r in raw if r['name'] == name and r['lang'] == 'lat' and r['m'] == 6 for c in r['best']), key=lambda c: c[0])
    return (c[1],), c[2], c[3], c[4]
print('Latin control, best key found :', decode_sample('latin_m6', *best('latin_m6')))
print('Latin control, plaintext      :', open(W + 'plain_lat.txt').read()[int(len(open(W + 'plain_lat.txt').read()) * 0.8):][:60], '(test part starts near here)')
print('Voynich, best key found       :', decode_sample('voynich', *best('voynich')))
print('Surrogate, best key found     :', decode_sample('surrogate', *best('surrogate')))

# noisy controls: extra nulls c, wrong base sign c/2, one stroke dropped from a mark run c/2
BASES = ['o', 'y', 'd', 'a', 'l', 'r']
def noisy(c, seed):
    rng = random.Random(seed); txt = open(W + 'plain_lat.txt').read(); words, w = [], []
    for i, ch in enumerate(txt):
        q, r = divmod(LAT23.index(ch), 6); s = []
        if rng.random() < c: s.append(rng.choice(['s', 'q', 'ch']))
        b = BASES[r] if rng.random() >= c / 2 else rng.choice(BASES)
        if q and rng.random() < c / 2: q -= 1
        w += s + ['e'] * q + [b]
        if rng.random() < 0.2: words.append(w); w = []
    lines = [words[i:i+8] for i in range(0, len(words), 8)]; k = int(len(lines) * 0.8)
    return dict(lines=lines, split=['train'] * k + ['test'] * (len(lines) - k))
T = common.texts()
for c in (0.1, 0.2, 0.3): T[f'noise{int(c*100)}'] = noisy(c, int(c * 100))
def run(name):
    ranked, _ = common.sign_rank(name)
    jobs = [(name, 'lat', 6, (s,), bf, None) for s in ranked[:8] for bf in (True, False)]
    with mp.get_context('fork').Pool(10) as pool: res = pool.map(strict.job, jobs)
    A, _, _, s2l, nslots = strict.model('lat'); rows = math.ceil(nslots / 6)
    cand = sorted([c for r in res for c in r['best']], key=lambda c: c[0])[:20]; out = []
    for bits, M, bf, bases, pm, kept in cand:
        seqs, K = strict.encode(strict.units(name, (M,), bf, bases, 'test'), bases, 6, rows)
        b5, _ = strict.five_gram_bits(seqs, K, strict.letter_maps(np.array([pm]), 6, rows, s2l, nslots, A)[0], 'lat')
        out.append((b5, M, bf, dict(zip(bases, pm))))
    b = min(out); truth = {x: i for i, x in enumerate(BASES)}
    return b[0], b[1] == 'e' and b[2] and all(b[3].get(k) == v for k, v in truth.items())
print('\n| Scribal noise | Best held-out bits | True key found |'); print('|---|---:|---|')
for c in (10, 20, 30):
    b, ok = run(f'noise{c}'); print(f'| {c}% extra nulls, {c//2}% wrong base, {c//2}% dropped stroke | {b:.2f} | {ok} |', flush=True)
