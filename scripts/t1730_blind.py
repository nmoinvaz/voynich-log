"""Build blind.csv from results/t1730 json against the T1716 targets. usage: t1730_blind.py OUT"""
import json, math, sys, csv
out = sys.argv[1]
rows = []
PHI = 0.02665


def rnd(x, d):
    return round(x + 1e-12, d)


def exact(name, own, tgt, d, deciding=True, note=''):
    ok = rnd(own, d) == tgt
    rows.append([name, own if isinstance(own, int) else '%.*f' % (d + 2, own), tgt, 'exact to %d digits' % d, 'pass' if ok else 'FAIL', 'deciding' if deciding else 'not deciding', note])


def tol(name, own, tgt, tolv, d, deciding=True, note=''):
    ok = abs(own - tgt) <= tolv
    rows.append([name, '%.*f' % (d + 2, own), tgt, 'abs diff <= %.4f' % tolv, 'pass' if ok else 'FAIL', 'deciding' if deciding else 'not deciding', note])


def pooled(name, h_t, n_t, h_o, n_o, deciding=True, d=0, lo_digit=None, bar=None, kind='count'):
    pbar = (h_t + h_o + 1) / (n_t + n_o + 2)
    se = math.sqrt(pbar * (1 - pbar) / n_t) , math.sqrt(pbar * (1 - pbar) / n_o)
    t = 4 * math.sqrt(se[0] ** 2 + se[1] ** 2) + 0.5 / max(n_t, n_o)
    diff = abs(h_t / n_t - h_o / n_o)
    ok = diff <= t
    rows.append([name, '%d/%d' % (h_o, n_o), '%d/%d' % (h_t, n_t), 'prop diff %.4f <= %.4f (pooled SE)' % (diff, t), 'pass' if ok else 'FAIL', 'deciding' if deciding else 'not deciding', ''])


for f in ['IT2a']:
    c = json.load(open(f'{out}/cells_{f}.json'))
    ck = json.load(open(f'{out}/loadercheck_{f}.json'))
    exact('IT2a mid-line twin tokens', ck['mid_twin_tokens'], 9642, 0)
    exact('IT2a tokens in two pairs', ck['in_two_pairs'], 4450, 0)
    a = ck['t1663_lang']
    exact('T1663 cells (V>=2)', a['cells'], 311, 0)
    exact('T1663 pages', a['pages'], 148, 0)
    exact('T1663 cells ch/sh', a['by_pair']['ch'], 132, 0)
    exact('T1663 cells o/qo', a['by_pair']['o'], 89, 0)
    exact('T1663 cells t/k', a['by_pair']['t'], 90, 0)
    exact('T1663 mean z2', a['mean_z2'], 3.544, 3)
    exact('T1663 mean z2 Currier A', a['by_lang']['A'][1], 1.84, 2, False)
    exact('T1663 mean z2 Currier B', a['by_lang']['B'][1], 4.22, 2, False)
    b = ck['t1663_sechand']
    exact('T1663 cells section+hand', b['cells'], 233, 0)
    exact('T1663 mean z2 section+hand', b['mean_z2'], 2.85, 2)
    exact('twin pairs (edges)', c['edges'], 1413, 0)

    sc = json.load(open(f'{out}/score_{f}.json'))
    g = sc['lang']['groups']
    exact('mean product', g['all']['obs'], 0.413, 3)
    exact('mean product ch/sh', g['pair:ch']['obs'], 0.470, 3)
    exact('mean product o/qo', g['pair:o']['obs'], 0.564, 3)
    exact('mean product t/k', g['pair:t']['obs'], 0.176, 3)
    exact('edges ch/sh', g['pair:ch']['n_edges'], 200, 0)
    exact('edges o/qo', g['pair:o']['n_edges'], 711, 0)
    exact('edges t/k', g['pair:t']['n_edges'], 502, 0)
    exact('edges A', g['lang:A']['n_edges'], 13, 0)
    exact('edges B', g['lang:B']['n_edges'], 1400, 0)
    exact('mean product A', g['lang:A']['obs'], 0.743, 3, False)
    exact('mean product B', g['lang:B']['obs'], 0.410, 3, False)
    a = g['all']
    pooled('p of mean product (floor)', 0, 10000, a['hits'], a['draws'] if 'draws' in a else sc['lang']['draws'])
    sd = a['null_sd']
    N = 10000
    se_q = math.sqrt(0.0099 / N) * sd / PHI
    tol('null q99', a['q99'], 0.109, 4 * math.sqrt(2) * se_q + 0.0005, 3)
    se_m = 1.2825 * sd / math.sqrt(2 * math.log(N))
    tol('null max', a['max'], 0.216, 4 * math.sqrt(2) * se_m + 0.0005, 3)
    w = sc['section_hand']
    gw = w['groups']['all']
    tol('within section+hand null mean (exact own)', w['exact_null_mean'], 0.191, 4 * gw['null_sd'] / math.sqrt(N) + 0.0005, 3)
    pooled('within section+hand p (floor)', 0, 10000, gw['hits'], sc['section_hand']['draws'])
    for nm, k, tp in [('ch/sh', 'pair:ch', 0.0009), ('o/qo', 'pair:o', 0.0001), ('t/k', 'pair:t', 0.0022)]:
        gg = g[k]
        pooled('p ' + nm, round(tp * 10001 - 1), 10000, gg['hits'], 10000, False)
    for nm, k, tp in [('ch/sh', 'pair:ch', 0.0063), ('o/qo', 'pair:o', 0.0002), ('t/k', 'pair:t', 0.0018)]:
        gg = w['groups'][k]
        pooled('within p ' + nm, round(tp * 10001 - 1), 10000, gg['hits'], 10000, False)
    for fn, tg in [('calibration', 0), ('forecast', 1000), ('control', 20)]:
        try:
            r = json.load(open(f'{out}/{fn}_{f}.json'))
        except FileNotFoundError:
            continue
        pooled(f'gate {fn}: copies with p<.01', tg, r['copies'], r['p_below_01'], r['copies'])
with open(f'{out}/blind.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['value', 'own', 'target', 'tolerance', 'result', 'role', 'note'])
    w.writerows(rows)
for r in rows:
    print(','.join(map(str, r)))

# GC2a (exploratory; added after IT2a rows were saved) and size test
f = 'GC2a'
rows2 = []
rows_save = rows
rows = rows2
c = json.load(open(f'{out}/cells_{f}.json'))
ck = json.load(open(f'{out}/loadercheck_{f}.json'))
exact('GC2a lines (T1607)', ck['lines'], 3840, 0)
exact('GC2a twin pairs (edges)', c['edges'], 1618, 0)
a = ck['t1663_lang']
exact('GC2a T1663 cells', a['cells'], 321, 0)
exact('GC2a T1663 mean z2', a['mean_z2'], 3.57, 2)
exact('GC2a T1663 mean z2 ch/sh..', a['by_lang']['A'][1], 1.77, 2, False)
exact('GC2a T1663 mean z2 B', a['by_lang']['B'][1], 4.33, 2, False)
sc = json.load(open(f'{out}/score_{f}.json'))
g = sc['lang']['groups']
exact('GC2a mean product', g['all']['obs'], 0.411, 3)
exact('GC2a mean product ch/sh', g['pair:ch']['obs'], 0.517, 3, False)
exact('GC2a mean product o/qo', g['pair:o']['obs'], 0.540, 3, False)
exact('GC2a mean product t/k', g['pair:t']['obs'], 0.150, 3, False)
exact('GC2a mean product A (18 pairs)', g['lang:A']['obs'], 0.182, 3, False)
exact('GC2a mean product B', g['lang:B']['obs'], 0.413, 3, False)
a = g['all']
pooled('GC2a p (floor)', 0, 10000, a['hits'], sc['lang']['draws'])
sd = a['null_sd']
tol('GC2a null q99', a['q99'], 0.099, 4 * math.sqrt(2) * math.sqrt(0.0099 / 10000) * sd / PHI + 0.0005, 3)
tol('GC2a null max', a['max'], 0.185, 4 * math.sqrt(2) * 1.2825 * sd / math.sqrt(2 * math.log(10000)) + 0.0005, 3, False)
w = sc['section_hand']['groups']['all']
pooled('GC2a within p (floor)', 0, 10000, w['hits'], sc['section_hand']['draws'], False)
for fn, tg in [('calibration', 0), ('forecast', 1000), ('control', 20)]:
    r = json.load(open(f'{out}/{fn}_{f}.json'))
    pooled(f'GC2a gate {fn}', tg, r['copies'], r['p_below_01'], r['copies'])
r = json.load(open(f'{out}/size_IT2a.json'))
pooled('size: IT2a independent copies p<.01 (own 1000 draws/copy)', 7, 1000, r['p_below_01'], 1000, False)
pooled('size: IT2a independent copies p<=.05', 49, 1000, r['p_le_05'], 1000, False)
tol('size: largest mean product', r['obs_max'], 0.148, 4 * math.sqrt(2) * 0.012 + 0.0005, 3, False, 'SE of a maximum guessed as .012; not deciding')
rows = rows_save + rows2
with open(f'{out}/blind.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['value', 'own', 'target', 'tolerance', 'result', 'role', 'note'])
    w.writerows(rows)
print('--- GC2a and size')
for r in rows2:
    print(','.join(map(str, r)))
