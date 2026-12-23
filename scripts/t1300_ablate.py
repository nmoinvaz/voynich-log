"""T1300 exploratory: flip one unstated step at a time from the reviewed convention to my blind guess.
usage: t1300_ablate.py DATA OUT (run with the same two arguments as t1300_recount2.py)"""
import sys, re, random, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import t1300_recount2 as R

DATA, OUT = sys.argv[1], sys.argv[2]


BASE = R.toks_of


def toks_apos(text):
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text).replace('<->', '.')
    t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.').replace("'", '')
    return [tuple(R.GLY.findall(x)) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]


def toks_gap(text):
    return BASE(text.replace("<~>", "."))


def toks_nocomma(text):
    t = text.replace(',', '')
    return BASE(t)


def band_blind(n, ln):
    return n.bit_length(), 0 if ln <= 3 else 1 if ln <= 5 else 2 if ln <= 7 else 3


def presence_single(S, size, rng, ndraw=200):
    f = collections.Counter()
    for _ in range(ndraw):
        seen = set(rng.choice(S)['words'])
        f.update(seen)
    return {w: c / ndraw for w, c in f.items()}


def presence_herbfrac(S, size, rng, ndraw=200):
    return R.presence(S, size, rng, ndraw)


def run(fn, g='Pharmacy'):
    paras, labs = R.read(fn)
    rec = [p for p in paras if p['sec'] == 'S' and p['lang'] == 'B']
    hb = [p for p in paras if p['sec'] == 'H' and p['lang'] == 'B']
    herbs = {w for p in hb for w in p['words']}
    size = sum(len(p['words']) for p in hb)
    sc = R.presence(rec, size, random.Random(3855))
    chosen = [(pg, w) for pg, sec, lc, w in labs if R.GSEL[g](sec, lc)]
    own = {pg for pg, _ in chosen}
    rest = [p for p in paras if p['page'] not in own and p['sec'] != 'P'
            and not (p['sec'] in ('S', 'H') and p['lang'] == 'B')]
    freq = collections.Counter(w for p in rest for w in p['words'])
    if ABL == 'refall':
        for pg, sec, lc, w in labs:
            if pg not in own and sec != 'P' and not (sec in 'SH'):
                freq[w] += 1
    eligible = {w for _, w in chosen if freq[w]}
    types = {}
    for w in freq:
        fb, lb = R.band(freq[w], len(w))
        types[w] = (w in eligible, sc.get(w, 0.0) - int(w in herbs), (fb, lb, w[0], w[-1]))
    r = R.analyze(types, 0, random.Random(1))
    return '%d/%d same %.2f both %.2f' % (r['matched'], r['eligible'], 100 * r['same'], 100 * r['both'])


lines = ['# T1300 ablation (exploratory): one unstated step flipped to the blind guess',
         '', 'Pharmacy, no shuffle draws. Reviewed convention is the first row.', '',
         '| Step flipped | ZL | IT2a |', '|---|---|---|']
base_toks, base_band, base_pres, base_read = R.toks_of, R.band, R.presence, R.read
variants = [
    ('none (reviewed)', {}),
    ('apostrophe removed, word kept', {'toks_of': toks_apos}),
    ('drawing gap <~> as a separator', {'toks_of': toks_gap}),
    ('comma not a separator', {'toks_of': toks_nocomma}),
    ('frequency bands log2, length bands 1-3/4-5/6-7/8+', {'band': band_blind}),
    ('recipe sample: one matched paragraph per draw', {'presence': presence_single}),
    ('reference text includes other sections\' labels', {'ABL': 'refall'}),
]
for name, patch in variants:
    cells = []
    for fn in (DATA + '/ZL3b-n.txt', DATA + '/IT2a-n.txt'):
        R.toks_of, R.band, R.presence = base_toks, base_band, base_pres
        ABL = patch.get('ABL')
        for k in ('toks_of', 'band', 'presence'):
            if k in patch:
                setattr(R, k, patch[k])
        cells.append(run(fn))
    lines.append('| %s | %s | %s |' % (name, cells[0], cells[1]))
open(OUT + '/ablation.md', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
