# T2: letter slot = q*m + r exactly. Exhaustive over marks, base subsets and remainder assignments.
import sys, json, math, heapq, itertools, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np
from common import parse, sign_rank, texts
LAT = "abcdefghilmnopqrstuxyz"; LAT23 = "abcdefghiklmnopqrstuxyz"
GRC = "αβγδεζηθικλμνξοπρστυφχψω"; NUM27 = "αβγδεϛζηθικλμνξοπϙρστυφχψωϡ"
LANG = {'lat': (LAT, LAT23, 'lm_lat'), 'grc': (GRC, GRC, 'lm_grc'), 'num': (GRC, NUM27, 'lm_grc')}
PEN = math.log2(1e-4)
CONTROL = {('lat', 6): 'latin_m6', ('lat', 7): 'latin_m7', ('grc', 6): 'greek_m6', ('grc', 7): 'greek_m7', ('num', 9): 'greek_num'}
TRUE_BASES = {6: ['o','y','d','a','l','r'], 7: ['o','y','d','a','l','r','k'], 9: ['o','y','d','a','l','r','k','t','ch']}
_cache = {}
def model(lang):
    if lang in _cache: return _cache[lang]
    alpha, slots, f = LANG[lang]; A = len(alpha)
    txt = open(W + f + '.txt', encoding='utf-8').read(); ids = np.array([alpha.index(c) for c in txt])
    c2 = np.bincount(ids[:-1] * A + ids[1:], minlength=A * A).reshape(A, A) + 0.5
    lp2 = np.full((A + 1, A + 1), PEN); lp2[:A, :A] = np.log2(c2 / c2.sum(1, keepdims=True))
    raw = np.fromfile(W + f + '.bin', dtype=np.float32); lp5 = raw[A:]
    s2l = np.array([alpha.index(c) if c in alpha else A for c in slots])
    _cache[lang] = (A, lp2, lp5, s2l, len(slots)); return _cache[lang]

def units(name, M, before, bases, part):
    nulls = [s for s in sign_rank(name)[0] if s not in M and s not in bases] + ['_never_']
    return parse(name, M, 'count', before, nulls, False, part)
def encode(lines, bases, m, rows):  # unit -> id r*rows+q, invalid -> K
    K = m * rows; bi = {b: i for i, b in enumerate(bases)}; out = []
    for l in lines:
        seq = []
        for u in l:
            b, q = u.split('|'); q = int(q)
            seq.append(bi[b] * rows + q if b in bi and q < rows else K)
        out.append(seq)
    return out, K
def letter_maps(perms, m, rows, s2l, nslots, A):  # (nperm, K+1) letters for each unit id under each assignment
    K = m * rows; L = np.full((len(perms), K + 1), A)
    for r in range(m):
        for q in range(rows):
            slot = q * m + perms[:, r]
            L[:, r * rows + q] = np.where(slot < nslots, s2l[np.minimum(slot, nslots - 1)], A)
    return L
def pair_bits(seqs, K, L, lp2):
    B = collections.Counter(p for s in seqs for p in zip(s, s[1:]))
    ij = np.array(list(B.keys())); w = np.array(list(B.values()), dtype=float)
    out = np.empty(len(L))
    for a in range(0, len(L), 20000):
        out[a:a+20000] = -(lp2[L[a:a+20000][:, ij[:, 0]], L[a:a+20000][:, ij[:, 1]]] * w).sum(1) / w.sum()
    return out
def five_gram_bits(seqs, K, Lrow, lang):
    A, _, lp5, _, _ = model(lang); tot = 0.0; n = 0
    for s in seqs:
        x = [Lrow[u] for u in s]
        for j in range(len(x) - 4):
            win = x[j:j+5]
            if A in win: continue
            code = 0
            for t in win: code = code * A + t
            tot -= lp5[code]; n += 1
    return float(tot / max(n, 1)), n

def job(args):
    name, lang, m, M, before, truth_bits = args
    A, lp2, _, s2l, nslots = model(lang); rows = math.ceil(nslots / m)
    ranked, cnt = sign_rank(name); total = sum(cnt.values())
    pool = [s for s in ranked if s not in M][:9]
    perms = np.array(list(itertools.permutations(range(m))))
    best = []; below = 0; evaluated = 0
    for bases in itertools.combinations(pool, m):
        kept = sum(cnt[s] for s in list(M) + list(bases)) / total
        if kept < 0.6: continue
        seqs, K = encode(units(name, M, before, bases, 'train'), list(bases), m, rows)
        L = letter_maps(perms, m, rows, s2l, nslots, A); bits = pair_bits(seqs, K, L, lp2)
        evaluated += len(bits)
        if truth_bits is not None: below += int((bits < truth_bits - 1e-9).sum())
        for p in np.argsort(bits)[:20]:
            item = (-bits[p], ''.join(M), before, bases, tuple(int(v) for v in perms[p]), round(kept, 3))
            if len(best) < 20: heapq.heappush(best, item)
            else: heapq.heappushpop(best, item)
    return dict(name=name, lang=lang, m=m, best=[(-b, M_, bf, list(bs), list(pm), kp) for b, M_, bf, bs, pm, kp in best], below=below, evaluated=evaluated)

def truth(lang, m):
    name = CONTROL[(lang, m)]; A, lp2, _, s2l, nslots = model(lang); rows = math.ceil(nslots / m)
    bases = TRUE_BASES[m]; perms = np.array([list(range(m))])
    seqs, K = encode(units(name, ('e',), True, bases, 'train'), bases, m, rows)
    return float(pair_bits(seqs, K, letter_maps(perms, m, rows, s2l, nslots, A), lp2)[0])

if __name__ == '__main__':
    combos = [('lat', 6), ('lat', 7), ('grc', 6), ('grc', 7), ('num', 9)]
    jobs = []
    for lang, m in combos:
        tb = truth(lang, m); ctrl = CONTROL[(lang, m)]
        for name in ('voynich', 'surrogate', ctrl):
            ranked, _ = sign_rank(name)
            marks = [(s,) for s in ranked[:16]] + ([('k', 't', 'p', 'f')] if 'k' in ranked and 't' in ranked and 'p' in ranked else [])
            for M in marks:
                for before in (True, False):
                    jobs.append((name, lang, m, M, before, tb if name == ctrl else None))
        print(f'{lang} m={m}: truth bits/pair on {ctrl} = {tb:.3f}', flush=True)
    print('jobs', len(jobs), flush=True)
    if '--rescore' in sys.argv: res = json.load(open(W + 'strict_raw.json'))
    else:
        with mp.get_context('fork').Pool(10) as pool:
            res = pool.map(job, jobs, chunksize=1)
        json.dump(res, open(W + 'strict_raw.json', 'w'))
    # merge and rescore the best 20 per (text, lang, m) with the 5-gram model on held-out lines
    summary = []
    for lang, m in combos:
        A, lp2, lp5, s2l, nslots = model(lang); rows = math.ceil(nslots / m); ctrl = CONTROL[(lang, m)]
        for name in ('voynich', 'surrogate', ctrl):
            rs = [r for r in res if r['name'] == name and r['lang'] == lang and r['m'] == m]
            cand = sorted([c for r in rs for c in r['best']], key=lambda c: c[0])[:20]
            rescored = []
            for bits, M_, bf, bases, pm, kept in cand:
                M = (M_,) if M_ != 'ktpf' else ('k', 't', 'p', 'f')
                seqs, K = encode(units(name, M, bf, bases, 'test'), bases, m, rows)
                L = letter_maps(np.array([pm]), m, rows, s2l, nslots, A)[0]
                b5, n5 = five_gram_bits(seqs, K, L, lang)
                rescored.append(dict(pair_bits=round(bits, 3), test_bits=round(b5, 3), windows=n5, marks=''.join(M), before=bf, bases=bases, remainders=pm, kept=kept))
            row = dict(lang=lang, m=m, text=name, evaluated=sum(r['evaluated'] for r in rs), best_test=min(rescored, key=lambda x: x['test_bits']), top_pair=rescored[0])
            if name == ctrl:
                row['truth_rank'] = sum(r['below'] for r in rs) + 1
                row['truth_in_top5'] = any(x['marks'] == 'e' and x['before'] and x['bases'] == TRUE_BASES[m] and x['remainders'] == list(range(m)) for x in rescored[:5])
            summary.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    json.dump(summary, open(W + 'strict_summary.json', 'w'), ensure_ascii=False, indent=1)
