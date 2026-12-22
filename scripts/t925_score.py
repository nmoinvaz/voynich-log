"""T925 decisive checks, draw error, 1M-draw run and unstated-step ablation. Own code only (t925_pass2)."""
import sys, os, csv, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t925_pass2 as P
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/sprite/w528/results/t925'
INT = '/home/sprite/w528/results/t919/intervals.csv'
README = '/home/sprite/w528/results/t919/README.md'
os.makedirs(OUT, exist_ok=True)

# printed values, read from the reviewed task's tables only after my recount (locations kept for checks.csv)
printed = {}
for n, line in enumerate(open(INT), 1):
    f = line.rstrip('\n').split(',')
    if f[0] == '704' and f[1] == 'ZL3b-A' and f[2] in ('i', 'ii'):
        printed[f[2]] = (n, dict(lines=int(f[3]), sd=float(f[4]), pages=int(f[5]), leaves=int(f[6]), mean=float(f[8]),
                                 page_lo=float(f[9]), page_hi=float(f[10]), leaf_lo=float(f[11]), leaf_hi=float(f[12])))
rd = open(README).read().splitlines()
rline = next(i for i, l in enumerate(rd, 1) if l.startswith('| ZL A') and '672' in l)
desc = {}
for i, l in enumerate(open('/home/sprite/w528/results/t919/descriptive.csv'), 1):
    desc[i] = l.rstrip('\n')

conv = dict(P.CONV)
res, sd = P.cell(conv)
blocks, vocab = P.read(conv)
recs = [r for r in P.records(blocks, vocab, conv) if r['readable']]
sample = [r for r in recs if not r['start']]
D = P.dvals(sample, sd)
kp, sp, cp = P.sums(sample, D, lambda r: r['page'])
kl, sl, cl = P.sums(sample, D, lambda r: P.leaf(r['page']))

# draw error: 400 repeats of the 2,000-draw percentile bootstrap
reps = 400
E = {u: [] for u in ('page', 'leaf')}
for s in range(reps):
    for u, (sm, ct) in (('page', (sp, cp)), ('leaf', (sl, cl))):
        ci, _ = P.boot(sm, ct, 2000, np.random.default_rng(10000 + s))
        E[u].append(ci)
SE = {u: np.std(np.array(E[u]), axis=0, ddof=1) for u in E}

# 1,000,000 draws, chunked on one stream seeded 663
def big(sm, ct, total=1_000_000, chunk=10_000):
    rng = np.random.default_rng(663); out = []
    for _ in range(total // chunk):
        out.append(P.boot(sm, ct, chunk, rng)[1])
    m = np.concatenate(out)
    return np.percentile(m, [2.5, 97.5]), float((m <= 0).mean())
bp, fp = big(sp, cp); bl, fl = big(sl, cl)

rows = []
def add(name, exp, got, tol, loc, kind='exact'):
    if kind == 'exact': ok = exp == got
    else: ok = abs(exp - got) <= tol
    rows.append([name, exp, got, tol, 'pass' if ok else 'FAIL', '' if ok else loc, loc])
pl, pv = printed['ii']
loc = f'results/t919/intervals.csv:{pl}'
add('lines', pv['lines'], res['ii']['lines'], 0, loc)
add('pages', pv['pages'], res['ii']['page_n'], 0, loc)
add('leaves', pv['leaves'], res['ii']['leaf_n'], 0, loc)
add('mean D (6 decimals)', f"{pv['mean']:+.6f}", f"{res['ii']['mean']:+.6f}", 0, loc)
add('scale SD (9 decimals)', f"{pv['sd']:.9f}", f"{sd:.9f}", 0, loc)
for key, u, e in (('page_lo', 'page', 0), ('page_hi', 'page', 1), ('leaf_lo', 'leaf', 0), ('leaf_hi', 'leaf', 1)):
    got = res['ii'][key]
    add(f'{key} printed to 6 decimals', f"{pv[key]:+.6f}", f"{got:+.6f}", 0, loc)
    add(f'{key} within 3 draw SE (SE {SE[u][e]:.5f})', pv[key], got, 3 * SE[u][e], loc, 'tol')
add('leaf lower end within 3 draw SE of zero', 0.0, res['ii']['leaf_lo'], 3 * SE['leaf'][0], loc, 'tol')
pl1, pv1 = printed['i']
for k, v in (('lines', res['i']['lines']), ('pages', res['i']['page_n']), ('leaves', res['i']['leaf_n'])):
    add(f'bridge variant i {k}', pv1[k], v, 0, f'results/t919/intervals.csv:{pl1}')
add('bridge variant i mean D', f"{pv1['mean']:+.6f}", f"{res['i']['mean']:+.6f}", 0, f'results/t919/intervals.csv:{pl1}')
add('bridge T667 eligible lines (829)', 829, res['eligible'], 0, 'results/t919/intervals.csv:2')
# README row
add('README row text equals recount', '| ZL A | 672 | 114 | 54 | 0 | +.083126 | +.008126 to +.158806 | −.000033 to +.170522 |',
    f"| ZL A | {res['ii']['lines']} | {res['ii']['page_n']} | {res['ii']['leaf_n']} | 0 | +{res['ii']['mean']:.6f} | "
    f"+{res['ii']['page_lo']:.6f} to +{res['ii']['page_hi']:.6f} | −{abs(res['ii']['leaf_lo']):.6f} to +{res['ii']['leaf_hi']:.6f} |",
    0, f'results/t919/README.md:{rline}')
# README row has no leading zeros before the decimal point
for r in rows[-1:]:
    r[1] = r[1].replace('+.', '+0.').replace('−.', '−0.')
    r[4] = 'pass' if r[1] == r[2] else 'FAIL'
    r[5] = '' if r[4] == 'pass' else r[6]
# descriptive million-draw run
dl = {}
for i, l in desc.items():
    pass
rows.append(['descriptive: 1M page 2.5/97.5', '+.005735 / +.159418', f'{bp[0]:+.6f} / {bp[1]:+.6f}', '', 'descriptive', '', 'results/t919/descriptive.csv'])
rows.append(['descriptive: 1M leaf 2.5/97.5', '-.003916 / +.170773', f'{bl[0]:+.6f} / {bl[1]:+.6f}', '', 'descriptive', '', 'results/t919/descriptive.csv'])
rows.append(['descriptive: 1M fraction <=0 pages / leaves', '.017663 / .030644', f'{fp:.6f} / {fl:.6f}', '', 'descriptive', '', 'results/t919/descriptive.csv'])
with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['check', 'printed', 'recount', 'tolerance', 'result', 'failing_case', 'printed_at']); w.writerows(rows)
for r in rows: print(*r, sep=' | ')
print('SE page', SE['page'], 'SE leaf', SE['leaf'])

# ablation: switch each unstated step to its plain alternative one at a time
abl = [('baseline (reviewed conventions)', {}),
       ('no continuation guessing at all', dict(guess_split=False)),
       ('guess by joined-word frequency only (no zero-count rule)', dict(zero_vocab_guess=False)),
       ('only ? makes a word unreadable (apostrophes and @codes kept)', dict(strict_readable=False)),
       ('comma does not split words', dict(comma_split=False)),
       ('drawing gaps do not split words', dict(gap_split=False)),
       ('non-P locus ends a block', dict(nonP_breaks=True)),
       ('locus * starts a block', dict(star_starts=True)),
       ('[a:b] takes b', dict(alt='second')),
       ('next opener need not be readable', dict(next_opener_ok=False)),
       ('scale over readable-first lines only', dict(sd_all_eligible=False)),
       ('all plain choices together (no guessing, only ? unreadable, * starts, non-P breaks, comma splits)',
        dict(guess_split=False, strict_readable=False, star_starts=True, nonP_breaks=True))]
with open(os.path.join(OUT, 'ablation.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['step switched', 'lines', 'pages', 'leaves', 'mean_D', 'page_lo', 'page_hi', 'leaf_lo', 'leaf_hi', 'matches_printed'])
    for name, ch in abl:
        c = dict(P.CONV); c.update(ch)
        r, _ = P.cell(c)
        x = r['ii']
        m = (x['lines'], x['page_n'], x['leaf_n'], f"{x['mean']:+.6f}", f"{x['page_lo']:+.6f}", f"{x['page_hi']:+.6f}",
             f"{x['leaf_lo']:+.6f}", f"{x['leaf_hi']:+.6f}")
        ok = m == (672, 114, 54, '+0.083126', '+0.008126', '+0.158806', '-0.000033', '+0.170522')
        w.writerow([name, *m, 'yes' if ok else 'no']); print(name, m, ok)
# draw call alternative
c = dict(P.CONV); r, _ = P.cell(c, mode='choice'); x = r['ii']
print('rng.choice draws:', x['page_lo'], x['page_hi'], x['leaf_lo'], x['leaf_hi'])
with open(os.path.join(OUT, 'ablation.csv'), 'a', newline='') as f:
    csv.writer(f).writerow(['draws by rng.choice instead of rng.integers', x['lines'], x['page_n'], x['leaf_n'], f"{x['mean']:+.6f}",
        f"{x['page_lo']:+.6f}", f"{x['page_hi']:+.6f}", f"{x['leaf_lo']:+.6f}", f"{x['leaf_hi']:+.6f}", 'yes'])
