"""T1577: controls, JSD and own-definition pair scoring. Args: DL OUT SEED [SEED ...]
Own trait definitions (unstated in the reviewed report): see README."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import t1577_voy as V, t1577_texts as T, t1577_traits as R, t1577_mix as M

DL, OUT = sys.argv[1], sys.argv[2]
SEEDS = [int(s) for s in sys.argv[3:]]
vsg = lambda w: tuple(V.signs(w)); lsg = lambda w: tuple(w)


def jsd(a, b):
    ta, tb = sum(a.values()), sum(b.values())
    s = 0.0
    for k in sorted(set(a) | set(b)):
        p, q = a.get(k, 0) / ta, b.get(k, 0) / tb
        m = (p + q) / 2
        if p: s += p / 2 * math.log2(p / m)
        if q: s += q / 2 * math.log2(q / m)
    return s


def bigrams(words, sg):
    c = Counter()
    for w in words:
        s = ('^',) + sg(w) + ('$',)
        c.update(zip(s, s[1:]))
    return c


def traits(lines, sg):
    return R.lean_traits(lines, sg)


pg = V.load(DL + '/ivtff/ZL3b-n.txt', loci='PLCR', brace='delete')
lay = {k: V.layout(pg, k) for k in 'AB'}
lens = {k: [len(l) for l in lay[k]] for k in 'AB'}
ids, bw = T.bible_words(DL + '/bible/Latin.xml')
lat = [w for v in bw for w in v]
lf = set(sorted(M.LATIN_FUNCTION, key=lambda w: -sum(1 for x in lat if x == w))[:190])
verns = {n: {i: T.words(t) for i, t in T.bible(DL + '/bible/%s.xml' % n)} for n in ('Italian', 'German')}
pl = T.pliny(DL + '/pliny/phi0978.phi001.perseus-lat2.xml')
tm = [w for l in T.timm(DL + '/timm/timm_generated_text.txt') for w in l]
voyT = {k: traits(lay[k], vsg) for k in 'AB'}
voyJ = jsd(bigrams([w for l in lay['A'] for w in l], vsg), bigrams([w for l in lay['B'] for w in l], vsg))
OFF = {'A': 0, 'B': 30000}   # B stream starts at word 30,000 (scorecard convention named in the report)


def layout_traits(stream, k, sg):
    return traits(R.pour(stream[OFF[k]:] if len(stream) > OFF[k] + 11559 else stream, lens[k]), sg)


TR = ['edge', 'R', 'halves', 'wp', 'types']
DIFF = {t: voyT['B'][t] - voyT['A'][t] for t in TR}


def score(ta, tb, floor_frac):
    s = []
    for t in TR:
        d = tb[t] - ta[t]
        if d * DIFF[t] > 0 and abs(d) >= floor_frac * abs(DIFF[t]):
            s.append(t)
    return s


res = {'voyT': voyT, 'voyJ': voyJ, 'DIFF': DIFF, 'lf_tokens': sum(1 for w in lat if w in lf), 'lf_size': len(lf)}
base = {}
base['bible'] = {k: layout_traits(lat, k, lsg) for k in 'AB'}
base['pliny'] = {k: layout_traits(pl, k, lsg) for k in 'AB'}
base['timm'] = {k: traits(R.pour(tm, lens[k]), vsg) for k in 'AB'}
res['base'] = base
res['seeds'] = {}
for seed in SEEDS:
    texts = {'Latin_0': (lat, {})}
    ctrl = {}
    for vn, vb in verns.items():
        for f in (.25, .5, .75, 1.0):
            tk, st = M.mix(ids, bw, vb, lf, set(), f, seed)
            texts[f'{vn}_{f}'] = (tk, st)
    tr = {}
    for name, (tk, st) in texts.items():
        tr[name] = {k: layout_traits(tk, k, lsg) for k in 'AB'}
    jb = {k: {name: bigrams(texts[name][0][OFF[k]:OFF[k] + sum(lens[k])] if k == 'B' else texts[name][0][:sum(lens[k])], lsg)
              for name in texts} for k in 'AB'}
    names = ['Latin_0'] + [n for n in texts if n != 'Latin_0']
    pairs = []
    for vn in verns:
        grp = ['Latin_0'] + [n for n in texts if n.startswith(vn)]
        pairs += [(x, y) for x in grp for y in grp if x != y]
    for f in (.25, .5, .75, 1.0):
        pairs += [(f'Italian_{f}', f'German_{f}'), (f'German_{f}', f'Italian_{f}')]
    assert len(pairs) == 48
    out = []
    for x, y in pairs:
        j = jsd(jb['A'][x], jb['B'][y])
        out.append(dict(x=x, y=y, jsd=j,
                        s0=score(tr[x]['A'], tr[y]['B'], 0.0), s25=score(tr[x]['A'], tr[y]['B'], .25)))
    res['seeds'][seed] = dict(tr=tr, pairs=out,
                              stats={n: (texts[n][1] if n != 'Latin_0' else {}) for n in texts})
json.dump(res, open(OUT + '/score_%s.json' % '_'.join(map(str, SEEDS)), 'w'), indent=1, sort_keys=True, default=str)
print('done', SEEDS, 'voy JSD', round(voyJ, 4), 'lf', res['lf_size'], res['lf_tokens'])
