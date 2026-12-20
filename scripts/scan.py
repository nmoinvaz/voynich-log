# Round 3: strict scheme, m = 2..9, Currier A and B halves searched separately; held-out bits and key agreement.
import sys, json, math, itertools, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np
import strict
from common import texts, parse
HEB = "אבגדהוזחטיכלמנסעפצקרשת"
strict.LANG.update({'heb': (HEB, HEB, 'lm_heb')})
LAMBDA = 2.0; MS = range(2, 10)
_U, _S, _P = {}, {}, {}
def unigram(lang):
    if lang not in _U:
        alpha, _, f = strict.LANG[lang]; c = collections.Counter(open(W + f + '.txt', encoding='utf-8').read())
        p = np.array([c[a] for a in alpha], float) + 0.5; p /= p.sum(); _U[lang] = np.append(p * (1 - 1e-4), 1e-4)
    return _U[lang]
def rank(name, part):
    T = texts()[name]; c = collections.Counter(s for l, sp in zip(T['lines'], T['split']) if sp == part for w in l for s in w)
    return [s for s, _ in c.most_common()], c
def allsigns(name):
    if name not in _S: _S[name] = sorted({s for l in texts()[name]['lines'] for w in l for s in w})
    return _S[name]
def units(name, M, before, bases, part):
    return parse(name, M, 'count', before, [s for s in allsigns(name) if s not in M and s not in bases], False, part)
def perms(m):
    if m not in _P: _P[m] = np.array(list(itertools.permutations(range(m))))
    return _P[m]
def score(seqs, K, L, lp2, pu, A):
    B = collections.Counter(p for s in seqs for p in zip(s, s[1:])); U = collections.Counter(u for s in seqs for u in s)
    if not B: return None
    ij = np.array(list(B.keys())); w = np.array(list(B.values()), float)
    u = np.zeros(K + 1); 
    for k, v in U.items(): u[k] = v
    out = np.empty(len(L))
    for a in range(0, len(L), 20000):
        Lc = L[a:a+20000]; n = len(Lc)
        pair = -(lp2[Lc[:, ij[:, 0]], Lc[:, ij[:, 1]]] * w).sum(1) / w.sum()
        cnt = np.zeros((n, A + 1)); rows_ = np.arange(n)
        for k in range(K + 1):
            if u[k]: cnt[rows_, Lc[:, k]] += u[k]
        q = cnt / cnt.sum(1, keepdims=True)
        with np.errstate(divide='ignore', invalid='ignore'):
            kl = np.where(q > 0, q * np.log2(q / pu), 0).sum(1)
        out[a:a+n] = pair + LAMBDA * kl
    return out
def job(args):
    name, lang, m, M, before, part = args
    A, lp2, _, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m); pu = unigram(lang)
    P = perms(m); L = strict.letter_maps(P, m, rows, s2l, nslots, A)
    ranked, cnt = rank(name, part); total = sum(cnt.values())
    pool = [s for s in ranked if s not in M][:9]; best = None
    for bases in itertools.combinations(pool, m):
        kept = sum(cnt[s] for s in list(M) + list(bases)) / total
        if kept < 0.6: continue
        seqs, K = strict.encode(units(name, M, before, bases, part), list(bases), m, rows)
        sc = score(seqs, K, L, lp2, pu, A)
        if sc is None: continue
        p = int(np.argmin(sc))
        if best is None or sc[p] < best[0]: best = (float(sc[p]), list(bases), [int(v) for v in P[p]], round(kept, 3))
    return dict(name=name, lang=lang, m=m, marks=list(M), before=before, part=part, best=best)
def positions(name, lang, m, key):
    M, before, bases, perm = key; A, _, _, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m)
    Ms, bi = set(M), {b: i for i, b in enumerate(bases)}
    def letter(b, q):
        if q >= rows: return None
        slot = q * m + perm[bi[b]]
        return None if slot >= nslots or s2l[slot] >= A else int(s2l[slot])
    out = []
    for line in texts()[name]['lines']:
        for word in line:
            res = [None] * len(word)
            if before:
                pend = []
                for i, s in enumerate(word):
                    if s in Ms: pend.append(i)
                    elif s in bi:
                        l = letter(s, len(pend))
                        for j in pend + [i]: res[j] = l
                        pend = []
            else:
                cur, pend = None, []
                for i, s in enumerate(word):
                    if s in Ms:
                        if cur is not None: pend.append(i)
                    elif s in bi:
                        if cur is not None:
                            l = letter(word[cur], len(pend))
                            for j in [cur] + pend: res[j] = l
                        cur, pend = i, []
                if cur is not None:
                    l = letter(word[cur], len(pend))
                    for j in [cur] + pend: res[j] = l
            out.extend(res)
    return out
def heldout(name, lang, m, key, part):
    M, before, bases, perm = key; A, _, _, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m)
    seqs, K = strict.encode(units(name, M, before, bases, part), list(bases), m, rows)
    return strict.five_gram_bits(seqs, K, strict.letter_maps(np.array([perm]), m, rows, s2l, nslots, A)[0], lang)
PAIRS = [(t, l) for t in ('vA', 'vB', 'sA', 'sB') for l in ('lat', 'grc', 'heb')] + [('c5_lat', 'lat'), ('c5_grc', 'grc'), ('c5_heb', 'heb')]
def jobs_for(name, lang):
    out = []
    for m in MS:
        for part in ('h1', 'h2'):
            ranked, _ = rank(name, part)
            marks = [(s,) for s in ranked[:10]] + ([('k', 't', 'p', 'f')] if all(g in ranked for g in 'ktp') else [])
            for M in marks:
                for before in (True, False): out.append((name, lang, m, M, before, part))
    return out
if __name__ == '__main__':
    jobs = [j for n, l in PAIRS for j in jobs_for(n, l)]
    print('jobs', len(jobs), flush=True)
    with mp.get_context('fork').Pool(10) as pool:
        res = list(pool.imap_unordered(job, jobs, chunksize=1))
    json.dump(res, open(W + 'scan_raw.json', 'w'))
    rows_out = []
    for name, lang in PAIRS:
        for m in MS:
            keys = {}
            for part in ('h1', 'h2'):
                c = [r for r in res if r['name'] == name and r['lang'] == lang and r['m'] == m and r['part'] == part and r['best']]
                if c:
                    b = min(c, key=lambda r: r['best'][0]); keys[part] = (b['marks'], b['before'], b['best'][1], b['best'][2])
            if len(keys) < 2:
                rows_out.append(dict(text=name, lang=lang, m=m, note='no key keeps 60% of signs')); continue
            t12, n12 = heldout(name, lang, m, keys['h1'], 'h2'); t21, n21 = heldout(name, lang, m, keys['h2'], 'h1')
            p1, p2 = positions(name, lang, m, keys['h1']), positions(name, lang, m, keys['h2'])
            both = [(a, b) for a, b in zip(p1, p2) if a is not None and b is not None]
            agree = sum(a == b for a, b in both) / len(both) if both else 0.0
            row = dict(text=name, lang=lang, m=m, heldout=round((t12 + t21) / 2, 3), agreement=round(agree, 3), compared=len(both),
                       key_h1=keys['h1'], key_h2=keys['h2'])
            rows_out.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
    json.dump(rows_out, open(W + 'scan_summary.json', 'w'), ensure_ascii=False, indent=1)
