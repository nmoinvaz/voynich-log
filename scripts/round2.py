# T4 (one row per word) and T5 (Hebrew per-letter, alphabetical and gematria), exhaustive, with controls.
import sys, json, math, heapq, itertools, collections, multiprocessing as mp
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import numpy as np
import strict
from common import texts, sign_rank
HEB = "אבגדהוזחטיכלמנסעפצקרשת"; HNUM27 = HEB + "#####"
strict.LANG.update({'heb': (HEB, HEB, 'lm_heb'), 'hebr': (HEB, HEB, 'lm_hebr'), 'hnum': (HEB, HNUM27, 'lm_heb'), 'hnumr': (HEB, HNUM27, 'lm_hebr')})
strict.CONTROL.update({('heb', 6): 'heb_m6', ('heb', 7): 'heb_m7', ('hnum', 9): 'hnum'})
RB = ['o', 'd', 'a', 'ch', 'k', 't', 'sh', 'e', 'i']; TAGS = ['y', 'n', 'l', 'r']
SPLIT = {'cth': ['t', 'ch'], 'ckh': ['k', 'ch'], 'cph': ['p', 'ch'], 'cfh': ['f', 'ch']}
def tag_of(word, clf):
    if clf == 'final': return word[-1], word[:-1], word
    if clf == 'initial': return word[0], word[1:], word
    if clf == 'gallows':
        w = [x for s in word for x in SPLIT.get(s, [s])]
        for i, s in enumerate(w):
            if s in 'ktpf': return s, w[:i] + w[i+1:], w
        return 'none', w, w
    stroke = 'e' if clf == 'ecount' else 'i'
    return str(min(word.count(stroke), 3)), [s for s in word if s != stroke], word
def prepared(name, clf, part):
    T = texts()[name]
    return [[tag_of(w, clf) for w in l] for l, sp in zip(T['lines'], T['split']) if sp == part]

_L = {}
def lmaps(lang, m):
    if (lang, m) not in _L:
        A, lp2, _, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m)
        perms = np.array(list(itertools.permutations(range(m))))
        _L[(lang, m)] = (perms, strict.letter_maps(perms, m, rows, s2l, nslots, A), rows)
    return _L[(lang, m)]
def unit_lines(P, classes, bases, rows):  # unit code r*rows+cidx, invalid = m*rows
    ci = {c: i for i, c in enumerate(classes)}; bi = {b: i for i, b in enumerate(bases)}; K = len(bases) * rows; out = []
    for l in P:
        seq = []
        for tag, letters, _ in l:
            c = ci.get(tag)
            for s in letters:
                if s in bi: seq.append(bi[s] * rows + c if c is not None else K)
        out.append(seq)
    return out, K
def rows_job(args):
    name, lang, m, clf, truth = args
    A, lp2, _, _, _ = strict.model(lang); perms, L, rows = lmaps(lang, m)
    P = prepared(name, clf, 'train')
    tagc = collections.Counter(t for l in P for t, _, _ in l)
    classes = [t for t, _ in tagc.most_common(rows)]
    if len(classes) < rows: return dict(name=name, lang=lang, m=m, clf=clf, best=[], below=0, evaluated=0)
    sc = collections.Counter(s for l in P for _, letters, _ in l for s in letters)
    total = sum(len(w) for l in P for _, _, w in l); tagsigns = total - sum(sc.values())
    pool = [s for s, _ in sc.most_common(9)]
    best, below, ev = [], 0, 0
    tb = None
    for bases in itertools.combinations(pool, m):
        kept = (sum(sc[s] for s in bases) + tagsigns) / total
        if kept < 0.6: continue
        seqs, K = unit_lines(P, classes, list(bases), rows)
        B0 = collections.Counter(p for s in seqs for p in zip(s, s[1:]))
        ij0 = np.array(list(B0.keys())); w = np.array(list(B0.values()), dtype=float)
        for cp in itertools.permutations(range(rows)):
            remap = np.array([ (u // rows) * rows + cp[u % rows] for u in range(K)] + [K])
            i, j = remap[ij0[:, 0]], remap[ij0[:, 1]]
            bits = np.empty(len(L))
            for a in range(0, len(L), 20000):
                bits[a:a+20000] = -(lp2[L[a:a+20000][:, i], L[a:a+20000][:, j]] * w).sum(1) / w.sum()
            ev += len(bits)
            if truth is not None:
                tmap = {b: k for k, b in enumerate(RB[:m])}; tcls = {t: k for k, t in enumerate(TAGS[:rows])}
                if set(bases) == set(tmap) and all(tcls.get(c) == cp[k] for k, c in enumerate(classes)):
                    want = [tmap[b] for b in bases]
                    hit = np.where((perms == np.array(want)).all(1))[0]
                    if len(hit): tb = float(bits[hit[0]])
            for p in np.argsort(bits)[:20]:
                item = (-float(bits[p]), list(bases), list(cp), [int(v) for v in perms[p]], round(kept, 3))
                if len(best) < 20: heapq.heappush(best, item)
                else: heapq.heappushpop(best, item)
                all_bits = None
            if truth is not None: below_batch = bits
            if truth is not None and tb is None: pass
        # count of assignments better than truth computed after the loop from the kept list (see below)
    return dict(name=name, lang=lang, m=m, clf=clf, classes=classes, best=[(-b, bs, cp, pm, kp) for b, bs, cp, pm, kp in best], truth_bits=tb, evaluated=ev)
def rows_heldout(name, lang, m, clf, classes, bases, cp, pm):
    A, _, lp5, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m)
    seqs, K = unit_lines(prepared(name, clf, 'test'), classes, bases, rows)
    L = strict.letter_maps(np.array([pm]), m, rows, s2l, nslots, A)[0]
    remap = [(u // rows) * rows + cp[u % rows] for u in range(K)] + [K]
    return strict.five_gram_bits([[remap[u] for u in s] for s in seqs], K, L, lang)

if __name__ == '__main__':
    out = []
    # T5: Hebrew per letter, same machinery as T2
    t5 = [('heb', 6), ('heb', 7), ('hnum', 9), ('hebr', 6), ('hebr', 7), ('hnumr', 9)]
    jobs = []
    for lang, m in t5:
        ctrl = strict.CONTROL.get((lang, m)); tb = strict.truth(lang, m) if ctrl else None
        for name in ('voynich', 'surrogate') + ((ctrl,) if ctrl else ()):
            ranked, _ = sign_rank(name)
            marks = [(s,) for s in ranked[:16]] + ([('k', 't', 'p', 'f')] if all(g in ranked for g in 'ktp') else [])
            for M in marks:
                for before in (True, False): jobs.append((name, lang, m, M, before, tb if name == ctrl else None))
    # T4: one row per word
    t4 = [('lat', 6), ('lat', 7), ('grc', 6), ('grc', 7), ('num', 9), ('heb', 6), ('heb', 7), ('hnum', 9), ('hebr', 6), ('hebr', 7), ('hnumr', 9)]
    rjobs = []
    for lang, m in t4:
        for name in ('voynich', 'surrogate'):
            for clf in ('final', 'initial', 'gallows', 'ecount', 'icount'): rjobs.append((name, lang, m, clf, None))
        if not lang.endswith('r'): rjobs.append((f'rw_{lang}{m}', lang, m, 'final', True))
    print('T5 jobs', len(jobs), ' T4 jobs', len(rjobs), flush=True)
    with mp.get_context('fork').Pool(10) as pool:
        r5 = pool.map(strict.job, jobs, chunksize=1)
        r4 = pool.map(rows_job, rjobs, chunksize=1)
    json.dump(dict(t5=r5, t4=r4), open(W + 'round2_raw.json', 'w'))
    for lang, m in t5:
        A, lp2, lp5, s2l, nslots = strict.model(lang); rows = math.ceil(nslots / m); ctrl = strict.CONTROL.get((lang, m))
        for name in ('voynich', 'surrogate') + ((ctrl,) if ctrl else ()):
            rs = [r for r in r5 if r['name'] == name and r['lang'] == lang and r['m'] == m]
            cand = sorted([c for r in rs for c in r['best']], key=lambda c: c[0])[:20]; res = []
            for bits, M_, bf, bases, pm, kept in cand:
                M = (M_,) if M_ != 'ktpf' else ('k', 't', 'p', 'f')
                seqs, K = strict.encode(strict.units(name, M, bf, bases, 'test'), bases, m, rows)
                b5, n5 = strict.five_gram_bits(seqs, K, strict.letter_maps(np.array([pm]), m, rows, s2l, nslots, A)[0], lang)
                res.append(dict(pair=round(bits, 3), test=round(b5, 3), windows=n5, marks=M_, before=bf, key=dict(zip(bases, pm)), kept=kept))
            row = dict(test='T5', lang=lang, m=m, text=name, evaluated=sum(r['evaluated'] for r in rs), best=min(res, key=lambda x: x['test']))
            if name == ctrl:
                row['better_than_truth'] = sum(r['below'] for r in rs)
                row['truth_found'] = any(x['marks'] == 'e' and x['before'] and x['key'] == {b: i for i, b in enumerate(strict.TRUE_BASES[m])} for x in res[:5])
            out.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
    for lang, m in t4:
        names = [('voynich', c) for c in ('final', 'initial', 'gallows', 'ecount', 'icount')] + [('surrogate', c) for c in ('final', 'initial', 'gallows', 'ecount', 'icount')]
        if not lang.endswith('r'): names.append((f'rw_{lang}{m}', 'final'))
        for name, clf in names:
            r = next(x for x in r4 if x['name'] == name and x['lang'] == lang and x['m'] == m and x['clf'] == clf)
            if not r['best']: continue
            res = []
            for bits, bases, cp, pm, kept in sorted(r['best'], key=lambda c: c[0]):
                b5, n5 = rows_heldout(name, lang, m, clf, r['classes'], bases, cp, pm)
                res.append(dict(pair=round(bits, 3), test=round(b5, 3), windows=n5, key=dict(zip(bases, pm)), rows=dict(zip(r['classes'], cp)), kept=kept))
            row = dict(test='T4', lang=lang, m=m, text=name, tag=clf, evaluated=r['evaluated'], best=min(res, key=lambda x: x['test']))
            if name.startswith('rw_'):
                tkey = {b: i for i, b in enumerate(RB[:m])}; trow = {t: i for i, t in enumerate(TAGS)}
                row['truth_pair_bits'] = r['truth_bits']; row['top_pair_bits'] = res[0]['pair'] if res else None
                row['truth_found'] = any(x['key'] == tkey and all(trow.get(c) == v for c, v in x['rows'].items()) for x in sorted(res, key=lambda x: x['pair'])[:5])
            out.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
    json.dump(out, open(W + 'round2_summary.json', 'w'), ensure_ascii=False, indent=1)
