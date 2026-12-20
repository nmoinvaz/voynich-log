import sys, re, json, math, random, itertools, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np, strict, scan
from common import texts
TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|e+|i*n|i*r|i*l|i*m|i+|[a-z]')
BGM = {'ckh': 'k', 'cth': 't', 'cph': 'p', 'cfh': 'f'}
def fam(t):
    if t in 'ktpf' and len(t) == 1: return ('G', t)
    if t in BGM: return ('BG', BGM[t])
    if t in ('ch', 'sh'): return ('B', 0 if t == 'ch' else 1)
    if t[0] == 'e': return ('E', min(len(t), 4) - 1)
    m = re.fullmatch(r'(i*)([nrlm])', t)
    if m: return (m.group(2).upper(), min(len(m.group(1)), 3))
    return (t, 0)
def tokens(name, part):
    T = texts()[name]
    return [[fam(t) for w in l for t in TOK.findall(''.join(w))] for l, sp in zip(T['lines'], T['split']) if sp == part]
GORDERS = list(itertools.permutations('ktpf'))
ROWS = 4
def build(name, lang, m, subset, part):  # raw ids, pair arrays, unigram, and the id map per gallows order
    lines = tokens(name, part); S = set(subset); raw = {}; seqs = []
    for l in lines:
        s = []
        for f, v in l:
            if f in S:
                if (f, v) not in raw: raw[(f, v)] = len(raw)
                s.append(raw[(f, v)])
        seqs.append(s)
    return raw, seqs
def idmaps(raw, subset, m):
    col = {f: i for i, f in enumerate(subset)}; K = m * ROWS; maps = []
    gs = GORDERS if any(f in ('G', 'BG') for f in subset) else [GORDERS[0]]
    for g in gs:
        mp_ = np.full(len(raw) + 1, K)
        for (f, v), i in raw.items():
            row = g.index(v) if f in ('G', 'BG') else v
            mp_[i] = col[f] * ROWS + row if row < ROWS else K
        maps.append((''.join(g), mp_))
    return maps, K
def job(args):
    name, lang, m, subset = args
    A, lp2, _, s2l, nslots = strict.model(lang); pu = scan.unigram(lang)
    P = scan.perms(m); L = strict.letter_maps(P, m, ROWS, s2l, nslots, A)
    raw, seqs = build(name, lang, m, subset, 'train')
    pairs = np.array([p for s in seqs for p in zip(s, s[1:])]); uni = np.bincount([u for s in seqs for u in s], minlength=len(raw) + 1)
    best = []
    maps, K = idmaps(raw, subset, m)
    for g, mp_ in maps:
        ij = mp_[pairs]; w = np.ones(len(ij))
        B = collections.Counter(map(tuple, ij.tolist())); ijk = np.array(list(B.keys())); wk = np.array(list(B.values()), float)
        u = np.zeros(K + 1); np.add.at(u, mp_[:len(uni)], uni)
        for a in range(0, len(L), 20000):
            Lc = L[a:a+20000]; n = len(Lc)
            pair = -(lp2[Lc[:, ijk[:, 0]], Lc[:, ijk[:, 1]]] * wk).sum(1) / wk.sum()
            cnt = np.zeros((n, A + 1)); r_ = np.arange(n)
            for k in range(K + 1):
                if u[k]: cnt[r_, Lc[:, k]] += u[k]
            q = cnt / cnt.sum(1, keepdims=True)
            with np.errstate(divide='ignore', invalid='ignore'): kl = np.where(q > 0, q * np.log2(q / pu), 0).sum(1)
            sc = pair + 2.0 * kl
            for p in np.argsort(sc)[:5]: best.append((float(sc[p]), g, [int(x) for x in P[a + p]]))
    best.sort(); return dict(name=name, lang=lang, m=m, subset=list(subset), best=best[:5])
def heldout(name, lang, m, subset, g, perm):
    A, _, _, s2l, nslots = strict.model(lang)
    raw, seqs = build(name, lang, m, subset, 'test'); maps, K = idmaps(raw, subset, m)
    mp_ = dict(maps).get(g, maps[0][1]); L = strict.letter_maps(np.array([perm]), m, ROWS, s2l, nslots, A)[0]
    return strict.five_gram_bits([[int(mp_[u]) for u in s] for s in seqs], K, L, lang), [L[int(mp_[u])] for s in seqs for u in s][:70]
def coverage(name, subset):
    c = collections.Counter(); 
    for l in tokens(name, 'train'):
        for f, v in l: c[f] += 1
    return sum(c[f] for f in subset) / sum(c.values()), [f for f, _ in c.most_common() if c[f] >= 0.01 * sum(c.values())]
# controls: columns G E N R BG L, natural gallows order, m = 6
COLS = ['G', 'E', 'N', 'R', 'BG', 'L']
def write(f, q):
    return {'G': 'ktpf'[q], 'E': 'e' * (q + 1), 'N': 'i' * q + 'n', 'R': 'i' * q + 'r', 'BG': ['ckh', 'cth', 'cph', 'cfh'][q], 'L': 'i' * q + 'l'}[f]
def control(lang):
    alpha, slots, _ = strict.LANG[lang]; plain = open(W + {'lat': 'plain_lat.txt', 'grc': 'plain_grc.txt', 'heb': 'plain_heb.txt'}[lang], encoding='utf-8').read()
    rng = random.Random(53); words, w, prev = [], [], None
    for ch in plain:
        q, r = divmod(slots.index(ch), 6); f = COLS[r]
        if (f == 'E' and prev == 'E') or len(w) >= 4: words.append(w); w = []
        if rng.random() < 0.02: w.append(['s'])
        w.append(list(write(f, q))); prev = f
    words.append(w)
    words = [[t for tok in wd for t in tok] for wd in words if wd]
    lines = [words[i:i+8] for i in range(0, len(words), 8)]; k = int(len(lines) * 0.8)
    return dict(lines=lines, split=['train'] * k + ['test'] * (len(lines) - k))
if __name__ == '__main__':
    T = texts()
    for lang in ('lat', 'grc', 'heb'): T[f'fam_{lang}'] = control(lang)
    jobs = []
    for lang in ('lat', 'grc', 'heb'):
        for name in ('voynich', 'surrogate', f'fam_{lang}'):
            _, pool = coverage(name, [])
            for m in (6, 7):
                for subset in itertools.combinations(pool[:12], m):
                    if coverage(name, subset)[0] >= 0.6: jobs.append((name, lang, m, subset))
    print('jobs', len(jobs), collections.Counter((j[0], j[1], j[2]) for j in jobs), flush=True)
    with mp.get_context('fork').Pool(10) as pool: res = pool.map(job, jobs, chunksize=1)
    json.dump(res, open(W + 'families_raw.json', 'w'))
    out = []
    for lang in ('lat', 'grc', 'heb'):
        for name in ('voynich', 'surrogate', f'fam_{lang}'):
            for m in (6, 7):
                cand = sorted([(b[0], r['subset'], b[1], b[2]) for r in res if r['name'] == name and r['lang'] == lang and r['m'] == m for b in r['best']])[:20]
                if not cand: out.append(dict(text=name, lang=lang, m=m, note='no subset keeps 60%')); print(json.dumps(out[-1]), flush=True); continue
                scored = []
                for sc, subset, g, perm in cand:
                    (b5, n5), sample = heldout(name, lang, m, subset, g, perm); scored.append((b5, sc, subset, g, perm, sample))
                b = min(scored); alpha = strict.LANG[lang][0]
                row = dict(text=name, lang=lang, m=m, heldout=round(b[0], 3), columns=dict(zip(b[2], b[4])), gallows=b[3],
                           sample=''.join(alpha[x] if x < len(alpha) else '·' for x in b[5]))
                if name.startswith('fam_'): row['truth_found'] = (dict(zip(b[2], b[4])) == {f: i for i, f in enumerate(COLS)} and b[3] == 'ktpf')
                out.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
    json.dump(out, open(W + 'families_summary.json', 'w'), ensure_ascii=False, indent=1)
