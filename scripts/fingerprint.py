# What do a running-key cipher and a per-word hash do to word statistics? Latin in, compared with the Voynich.
import re, json, math, hashlib, collections
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
R = '/Users/nathan/Source/voynich-research/'
LAT = "abcdefghilmnopqrstuxyz"; A = len(LAT)
def norm(t):
    t = t.lower().replace('j','i').replace('k','c').replace('v','u').replace('w','uu'); return ''.join(c for c in t if c in LAT)
def H(c):
    n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def stats(words, label):
    n = len(words); cnt = collections.Counter(words)
    pairs = collections.Counter(p for w in words for p in zip(w, w[1:]))
    h2 = H(pairs) - H(collections.Counter(a for a, _ in pairs.elements()))
    top10 = sum(v for _, v in cnt.most_common(10)) / n
    rep = sum(a == b for a, b in zip(words, words[1:])) / n
    print(f'| {label} | {len(cnt):,} | {100*top10:.1f}% | {100*sum(v for v in cnt.values() if v == 1)/n:.1f}% | {h2:.2f} | {100*rep:.2f}% |')
T = json.load(open(W + 'texts.json'))
V = [''.join(w) for l in T['voynich']['lines'] for w in l]; N = len(V)
S = [''.join(w) for l in T['surrogate']['lines'] for w in l][:N]
L = [w for w in (norm(x) for x in open(R + 'voynich_phase28/data/source_texts/latin.txt', encoding='utf-8').read().split()) if w][:N]
key = norm(open(R + 'voynich_phase2/data/latin_train.txt').read())
k = 0; RK = []
for w in L:  # running key: each letter shifted by the next letter of another Latin text
    RK.append(''.join(LAT[(LAT.index(c) + LAT.index(key[(k + i) % len(key)])) % A] for i, c in enumerate(w))); k += len(w)
# autokey: each letter shifted by the previous plaintext letter
flat = ''.join(L); k = 0; AK = []
for w in L:
    AK.append(''.join(LAT[(LAT.index(c) + LAT.index(flat[k + i - 1] if k + i else 'a')) % A] for i, c in enumerate(w))); k += len(w)
HS = [''.join(LAT[b % A] for b in hashlib.sha256(w.encode()).digest()[:len(w)]) for w in L]  # same word -> same code
print(f'{N:,} words each\n')
print('| Text | Word types | Top 10 words | Words seen once | H2 inside words | Same word twice in a row |')
print('|---|---:|---:|---:|---:|---:|')
stats(L, 'Latin plain'); stats(RK, 'Latin, running key'); stats(AK, 'Latin, autokey'); stats(HS, 'Latin, per-word hash code')
stats(V, 'Voynich ZL'); stats(S, 'Surrogate (no message)')
