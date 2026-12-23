"""T1300 exploratory: shuffle p with 100,000 draws for the deciding rows, to place T623's 4,999-draw p.
usage: t1300_pcheck.py DATA OUT"""
import sys, random, collections, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import t1300_recount2 as R

DATA, OUT = sys.argv[1], sys.argv[2]
N = 100000
T623 = {('ZL', 'Pharmacy'): .0082, ('IT2a', 'Pharmacy'): .0504, ('ZL', 'Bath'): .0098, ('IT2a', 'Bath'): .0006}
lines = ['# T1300 exploratory: p with %d draws' % N, '',
         '| Reading | Group | p (%d draws) | MC SE | T623 p (4,999) | z of T623 p vs this p | Same side of .01 |' % N,
         '|---|---|---:|---:|---:|---:|---|']
for name, fn in (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
    paras, labs = R.read(DATA + '/' + fn)
    rec = [p for p in paras if p['sec'] == 'S' and p['lang'] == 'B']
    hb = [p for p in paras if p['sec'] == 'H' and p['lang'] == 'B']
    herbs = {w for p in hb for w in p['words']}
    size = sum(len(p['words']) for p in hb)
    sc = R.presence(rec, size, random.Random(3855))
    for g in ('Pharmacy', 'Bath'):
        chosen = [(pg, w) for pg, sec, lc, w in labs if R.GSEL[g](sec, lc)]
        own = {pg for pg, _ in chosen}
        rest = [p for p in paras if p['page'] not in own and p['sec'] != 'P'
                and not (p['sec'] in ('S', 'H') and p['lang'] == 'B')]
        freq = collections.Counter(w for p in rest for w in p['words'])
        el = {w for _, w in chosen if freq[w]}
        types = {w: (w in el, sc.get(w, 0.0) - int(w in herbs), (*R.band(freq[w], len(w)), w[0], w[-1])) for w in freq}
        lab = R.matched_set(types, lambda a: a)
        p = R.shuffle_p(types, lambda a: a, N, random.Random(130100), lab)
        se = math.sqrt(p * (1 - p) / N)
        t = T623[(name, g)]
        se_t = math.sqrt(t * (1 - t) / 4999)
        lines.append('| %s | %s | %.5f | %.5f | %.4f | %+.2f | %s |' % (name, g, p, se, t, (t - p) / se_t, 'yes' if (p <= .01) == (t <= .01) else 'no'))
        print(lines[-1], flush=True)
open(OUT + '/pcheck.md', 'w').write('\n'.join(lines) + '\n')
