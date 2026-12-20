# T3: one word = one letter, index = (sum of sign values + c) mod N.
import sys, json, math, random, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np
from common import texts
LANGS = {'lat': ("abcdefghilmnopqrstuxyz", 'lm_lat', 'plain_lat'), 'grc': ("αβγδεζηθικλμνξοπρστυφχψω", 'lm_grc', 'plain_grc')}
T = texts(); V = T['voynich']
SIGNS = sorted({s for l in V['lines'] for w in l for s in w})
SI = {s: i for i, s in enumerate(SIGNS)}; S = len(SIGNS)
def lm(lang):
    alpha, f, _ = LANGS[lang]; A = len(alpha)
    ids = np.array([alpha.index(c) for c in open(W + f + '.txt', encoding='utf-8').read()])
    c2 = np.bincount(ids[:-1] * A + ids[1:], minlength=A * A).reshape(A, A) + 0.5
    lp5 = np.fromfile(W + f + '.bin', dtype=np.float32)[A:]
    return A, np.log2(c2 / c2.sum(1, keepdims=True)), lp5
def matrix(lines):  # word x sign counts plus a constant column; pairs of consecutive words within lines
    rows, pairs, k = [], [], 0
    for l in lines:
        for j, w in enumerate(l):
            v = np.zeros(S + 1, dtype=np.int64); v[S] = 1
            for s in w: v[SI[s]] += 1
            rows.append(v)
            if j: pairs.append((k - 1, k))
            k += 1
    return np.array(rows), np.array(pairs), [len(l) for l in lines]
def control(lang, seed=5):
    alpha, _, plain = LANGS[lang]; A = len(alpha); rng = random.Random(seed)
    secret = [rng.randrange(A) for _ in range(S + 1)]
    vocab = collections.Counter(tuple(w) for l in V['lines'] for w in l)
    bucket = collections.defaultdict(list)
    for w, c in vocab.items(): bucket[(sum(secret[SI[s]] for s in w) + secret[S]) % A].append((w, c))
    txt = open(W + plain + '.txt', encoding='utf-8').read()[:60000]
    words = []
    for ch in txt:
        ws = bucket[alpha.index(ch)]; words.append(list(rng.choices([w for w, _ in ws], weights=[c for _, c in ws])[0]))
    lines = [words[i:i+8] for i in range(0, len(words), 8)]; k = int(len(lines) * 0.8)
    return dict(lines=lines, split=['train'] * k + ['test'] * (len(lines) - k), secret=secret), txt
def climb(args):
    name, lang, seed = args
    A, lp2, _ = lm(lang); data = CTRL[(name, lang)] if name.startswith('ctrl') else T[name]
    C, P, _ = matrix([l for l, s in zip(data['lines'], data['split']) if s == 'train'])
    rng = np.random.default_rng(seed); v = rng.integers(0, A, S + 1)
    def total(letters): return -lp2[letters[P[:, 0]], letters[P[:, 1]]].sum()
    SW, T0, T1 = 200, 400.0, 5.0
    for sweep in range(SW + 3):
        T = T0 * (T1 / T0) ** (sweep / (SW - 1)) if sweep < SW else 1e-9
        for s in rng.permutation(S + 1):
            base = C @ v - C[:, s] * v[s]
            sc = np.array([total((base + C[:, s] * x) % A) for x in range(A)])
            w = np.exp(-(sc - sc.min()) / T); v[s] = rng.choice(A, p=w / w.sum())
    cur = total((C @ v) % A) / len(P)
    return dict(name=name, lang=lang, seed=seed, train_pair_bits=float(cur), values=v.tolist())
def heldout(name, lang, v):
    A, _, lp5 = lm(lang); data = CTRL[(name, lang)] if name.startswith('ctrl') else T[name]
    tot = n = 0
    for l, s in zip(data['lines'], data['split']):
        if s != 'test' or len(l) < 5: continue
        C, _, _ = matrix([l]); x = (C @ np.array(v)) % A
        for j in range(len(x) - 4):
            code = 0
            for t in x[j:j+5]: code = code * A + int(t)
            tot -= lp5[code]; n += 1
    return tot / max(n, 1), n
def plain_bits(lang, txt):
    A, _, lp5 = lm(lang); alpha = LANGS[lang][0]; x = [alpha.index(c) for c in txt[int(len(txt) * 0.8):]]
    return float(np.mean([-lp5[sum(x[j+i] * A ** (4 - i) for i in range(5))] for j in range(len(x) - 4)]))
CTRL = {}; PLAIN = {}
for lang in LANGS:
    CTRL[('ctrl_' + lang, lang)], PLAIN[lang] = control(lang)
if __name__ == '__main__':
    jobs = [(n, lang, sd) for lang in LANGS for n in ('voynich', 'surrogate', 'ctrl_' + lang) for sd in range(6)]
    with mp.get_context('fork').Pool(10) as pool: res = pool.map(climb, jobs)
    out = []
    for lang in LANGS:
        pb = plain_bits(lang, PLAIN[lang])
        for n in ('voynich', 'surrogate', 'ctrl_' + lang):
            best = min((r for r in res if r['name'] == n and r['lang'] == lang), key=lambda r: r['train_pair_bits'])
            tb, nw = heldout(n, lang, best['values'])
            row = dict(lang=lang, text=n, train_pair_bits=round(best['train_pair_bits'], 3), test_bits=round(tb, 3), windows=nw, plaintext_bits=round(pb, 3))
            out.append(row); print(json.dumps(row), flush=True)
    json.dump(out, open(W + 'wordsum_summary.json', 'w'), indent=1)
