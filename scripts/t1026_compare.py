"""Compare the stdlib recount (t1026_recount) with T853's published numbers.
usage: t1026_compare.py DL REPO OUT [--sample]"""
import sys, os, csv, random, itertools
from fractions import Fraction
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1026_recount as R

R.set_priority()
DL, WT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SAMPLE = '--sample' in sys.argv
lm = R.page_map(DL + '/ivtff/ZL3b-n.txt')

PUB = {  # T853 README table: n, observed, expected, ratio, p
    ('IT2a', 'Pooled'): (18911, 642, 629.75, 1.019, .2740),
    ('IT2a', 'A'): (3266, 89, 88.78, 1.002, .5071),
    ('IT2a', 'B'): (15645, 553, 540.97, 1.022, .2646),
    ('ZL3b', 'Pooled'): (16856, 584, 557.54, 1.047, .0816),
    ('ZL3b', 'A'): (2977, 94, 78.81, 1.193, .0161),
    ('ZL3b', 'B'): (13879, 490, 478.73, 1.024, .2640),
}
WHICH = {'Pooled': None, 'A': {'A'}, 'B': {'B'}}
NAMES = ('IT2a', 'ZL3b')


def cfgs(**kw):
    c = dict(R.DEFAULT); c.update(kw); return c


def slots_for(name, cfg, mutate=None):
    return R.build(f'{DL}/ivtff/{name}-n.txt', lm, cfg, mutate)


def locus_map(name):
    return {L[2]: L[1] for L in R.read_lines(f'{DL}/ivtff/{name}-n.txt')}


def key(s, loc):
    return (s['sec'], s['page'], s['stratum'][1], s['stratum'][2], loc[s['ufile']], loc[s['lfile']], s['o'])


def published(name):
    c = Counter()
    for r in csv.DictReader(open(f'{WT}/results/t853/{name}_slots.csv')):
        c[(r['section'], r['page'], int(r['fifth']), int(r['parity']), int(r['upper']), int(r['lower']), int(r['offset']))] += 1
    return c


def slot_diff(name, cfg):
    loc = locus_map(name)
    sl = slots_for(name, cfg)
    by = {}
    for s in sl:
        by.setdefault(key(s, loc), []).append(s)
    mine = Counter({k: len(v) for k, v in by.items()})
    pub = published(name)
    extra = [(k, by[k][0]) for k in sorted(mine - pub)]
    missing = sorted(pub - mine)
    return sl, extra, missing


FINAL = cfgs()
rows = []   # checks.csv: check,reading,scope,expected,got,status,case


def chk(name, reading, scope, exp, got, ok, case=''):
    rows.append([name, reading, scope, exp, got, 'pass' if ok else 'FAIL', case])


res = {}
for nm in NAMES:
    sl, extra, missing = slot_diff(nm, FINAL)
    res[nm] = sl
    for scope, w in WHICH.items():
        n, o, e = R.summarize(sl, w)
        pn, po, pe, pr, pp = PUB[(nm, scope)]
        chk('eligible offsets', nm, scope, pn, n, n == pn)
        chk('paired gallows', nm, scope, po, o, o == po)
        chk('expectation 1 decimal', nm, scope, f'{pe:.1f}', f'{float(e):.1f}', f'{float(e):.1f}' == f'{pe:.1f}')
        chk('expectation 2 decimals', nm, scope, f'{pe:.2f}', f'{float(e):.2f}', f'{float(e):.2f}' == f'{pe:.2f}')
        chk('ratio 3 decimals', nm, scope, f'{pr:.3f}', f'{o / float(e):.3f}', f'{o / float(e):.3f}' == f'{pr:.3f}')
        t = R.exact_tail(sl, w, o)
        se = (pp * (1 - pp) / 10000) ** .5
        z = (pp - float(t)) / se
        chk('published p within 3 MC se of exact tail', nm, scope, f'{pp:.4f}', f'{float(t):.4f} (z={z:+.2f})', abs(z) <= 3)
    chk('slot set equals T853 slots (read after blind pass)', nm, 'Pooled', len(published(nm)), len(sl),
        not extra and not missing and len(sl) == sum(published(nm).values()))
    # no line both upper and lower within a stratum
    up, lo = defaultdict(set), defaultdict(set)
    for s in sl:
        up[s['stratum']].add(s['ufile']); lo[s['stratum']].add(s['lfile'])
    bad = [k for k in up if up[k] & lo[k]]
    chk('no line on both sides in a stratum', nm, 'Pooled', 0, len(bad), not bad)
    pw = [R.exact_tail(sl, WHICH['Pooled'], R.summarize(sl, None)[1]) > Fraction(5, 100)]
    chk('p > .05 so refuted at gated strength', nm, 'Pooled', 'True', pw[0], pw[0])

# decision
dec_ok = all(R.exact_tail(res[nm], None, R.summarize(res[nm], None)[1]) > Fraction(5, 100) for nm in NAMES)
chk('decision: p<=.05 in neither reading', 'both', 'Pooled', 'refuted', 'refuted' if dec_ok else 'not refuted', dec_ok)

# blind reading (before the two fitted conventions): every failing case as file:line
blind_cases = []
for nm in NAMES:
    rev = {(L[0], L[1]): L[2] for L in R.read_lines(f'{DL}/ivtff/{nm}-n.txt')}
    for label, cfg in (('blind (fRos kept, <@> tag not stripped)', cfgs(page_re=r'f\w+', strip_at=False)),
                       ('fRos kept only', cfgs(page_re=r'f\w+')),
                       ('<@H=n> not stripped only', cfgs(strip_at=False))):
        sl, extra, missing = slot_diff(nm, cfg)
        n = len(sl)
        pn = PUB[(nm, 'Pooled')][0]
        chk(f'eligible offsets under {label}', nm, 'Pooled', pn, n, n == pn,
            '; '.join(f'{nm}-n.txt:{s["ufile"]}-{s["lfile"]} offset {k[6]}' for k, s in extra[:12]) +
            (f' ... +{len(extra) - 12}' if len(extra) > 12 else '') +
            ('; missing from recount (T853 slot) ' + '; '.join(
                f'{nm}-n.txt:{rev[(k[1], k[4])]}-{rev[(k[1], k[5])]} offset {k[6]}' for k in missing[:12]) +
             (f' ... +{len(missing) - 12}' if len(missing) > 12 else '') if missing else ''))
        if label.startswith('blind'):
            blind_cases.append((nm, extra, missing))

# toy: exhaust lower flag permutations
def toy():
    ok = True
    strata = [(6, 2, 3), (5, 3, 2)]
    tot = Counter()
    exp = Fraction(0)
    perms = [Counter(sum(1 for i in c if i < u) for c in itertools.combinations(range(n), l)) for n, u, l in strata]
    for n, u, l in strata:
        exp += Fraction(u * l, n)
    dist = Counter()
    for a, ca in perms[0].items():
        for b, cb in perms[1].items():
            dist[a + b] += ca * cb
    total = sum(dist.values())
    mean = sum(Fraction(k * v, total) for k, v in dist.items())
    # exact tail by convolution routine vs enumeration
    fake = []
    for si, (n, u, l) in enumerate(strata):
        for j in range(n):
            fake.append(dict(sec='A', stratum=('p', si, 0), u=1 if j < u else 0, l=1 if j < l else 0))
    for obs in range(0, 6):
        enum = Fraction(sum(v for k, v in dist.items() if k >= obs), total)
        ok &= enum == R.exact_tail(fake, None, obs)
    return mean == exp and ok, mean, exp

ok, mean, exp = toy()
chk('toy: enumeration mean equals sum u*l/n and exact tail equals enumeration', 'toy', '-', str(exp), str(mean), ok)

# negative control: one-space mutation (first two words of the lower line joined)
def merge(lw):
    return [lw[0] + lw[1]] + lw[2:] if len(lw) > 2 else lw
for nm in NAMES:
    sl = slots_for(nm, FINAL, merge)
    n, o, e = R.summarize(sl, None)
    base = R.summarize(res[nm], None)
    chk('one-space mutation changes slots or hits', nm, 'Pooled', f'not {base[0]}/{base[1]}', f'{n}/{o}', (n, o) != (base[0], base[1]))

os.makedirs(OUT, exist_ok=True)
with open(OUT + '/checks.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['check', 'reading', 'scope', 'expected', 'got', 'status', 'failing_cases_file_line'])
    w.writerows(rows)

# unstated-step toggles
tog = [
    ('numbered folios only (fRos excluded)', 'every page with a $L value, fRos kept', {'page_re': r'f\w+'}),
    ('<@H=n> style tags removed from the text', 'tag left in, line unreadable', {'strip_at': False}),
    ('comma splits words', 'comma kept inside the word', {'comma_splits': False}),
    ('[a:b] takes the first reading', 'second reading', {'bracket': 'second'}),
    ('{xy} keeps xy when a-z', 'braced word unreadable', {'brace': 'unreadable'}),
    ('paragraph starts at an explicit <%> line', 'first P line of a page also starts one', {'start_rule': 'explicit_or_first'}),
    ('ch and sh are one glyph', 'two glyphs each', {'digraphs': False}),
    ('parity of zero-based ordinal among all P lines on the page', 'parity of the locus number', {'parity_src': 'locus'}),
    ('fifth uses lower width of glyphs plus spaces', 'glyphs only', {'fifth_width': 'glyph_only'}),
]
with open(OUT + '/unstated.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['convention taken', 'alternative', 'IT2a offsets', 'IT2a pairs', 'IT2a expected', 'ZL3b offsets', 'ZL3b pairs', 'ZL3b expected'])
    base = []
    for nm in NAMES:
        n, o, e = R.summarize(res[nm], None); base += [n, o, f'{float(e):.2f}']
    w.writerow(['(final reading)', '-'] + base)
    for label, alt, kw in tog:
        out = []
        for nm in NAMES:
            n, o, e = R.summarize(slots_for(nm, cfgs(**kw)), None); out += [n, o, f'{float(e):.2f}']
        w.writerow([label, alt] + out)

# sampled cross-check with random.Random
if SAMPLE:
    out = ['reading,scope,observed,sampled_p,exact_tail']
    for nm in NAMES:
        st = R.tables(res[nm])
        items = [(sec, n, u, l) for (n, u, l, h, sec) in st.values() if u and l]
        rng = random.Random(f'1026:{nm}')
        obs = {k: R.summarize(res[nm], w)[1] for k, w in WHICH.items()}
        ge = Counter()
        for _ in range(9999):
            tot = Counter()
            for sec, n, u, l in items:
                tot[sec] += sum(1 for x in rng.sample(range(n), l) if x < u)
            for k in ('A', 'B'):
                if tot[k] >= obs[k]: ge[k] += 1
            if tot['A'] + tot['B'] >= obs['Pooled']: ge['Pooled'] += 1
        for k, w in WHICH.items():
            out.append(f'{nm},{k},{obs[k]},{(ge[k] + 1) / 10000:.4f},{float(R.exact_tail(res[nm], w, obs[k])):.4f}')
    open(OUT + '/sampled.csv', 'w', newline='').write('\n'.join(out) + '\n')

# exact tails table
with open(OUT + '/exact.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['reading', 'scope', 'offsets', 'pairs', 'expected', 'ratio', 'exact_upper_tail', 'T853_sampled_p'])
    for nm in NAMES:
        for scope, wh in WHICH.items():
            n, o, e = R.summarize(res[nm], wh)
            w.writerow([nm, scope, n, o, f'{float(e):.4f}', f'{o / float(e):.3f}', f'{float(R.exact_tail(res[nm], wh, o)):.4f}', PUB[(nm, scope)][4]])
print('fail:', [r for r in rows if r[5] == 'FAIL'][:8].__len__(), 'rows', len(rows))
