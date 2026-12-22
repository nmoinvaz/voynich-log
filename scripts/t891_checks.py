"""T891: compare the recount JSONs with results/t881/score.json; write results/t891/checks.csv."""
import sys, json, csv, os
from collections import Counter, defaultdict
sys.argv = ['x', None, None, '0', 'g3']
sys.path.insert(0, '/home/sprite/w494/scripts')
import t891_recount as R

W = '/home/sprite/w494'
sc = json.load(open(f'{W}/results/t881/score.json'))['readings']
readings = {'literal (1 char, all lines)': 'primary', 'glyph units cth/ckh/cph/cfh/ch/sh': 'g3',
            'glyph units + lines with slots': 'g3_pslots'}
rows = []


def add(cid, name, lang, ref, got, tol, reading, ok, where=''):
    rows.append(dict(id=cid, check=name, language=lang, t881=ref, recount=got, tolerance=tol,
                     reading=reading, pass_=ok, where=where))


for rname, tag in readings.items():
    rc = json.load(open(f'{W}/results/t891/recount_{tag}.json'))
    for lang, key in (('ZL', 'ZL'), ('IT2a', 'IT')):
        t, r = sc[key], rc[key]
        a, pl = t['adjacent']['all'], t['placebo']['all']
        ra, rp = r['adjacent']['all'], r['placebo']['all']
        gl = 'plan.md:20, t806_tie.py:40'
        add('c1', 'interior readable words', lang, t['interior_words'], r['meta']['readable'], 'exact', rname,
            t['interior_words'] == r['meta']['readable'])
        add('c2', 'pairs touching >=2', lang, a['pairs'], ra['pairs'], 'exact', rname, a['pairs'] == ra['pairs'])
        add('c3', 'adjacencies in them', lang, a['adjacencies'], ra['adjacencies'], 'exact', rname,
            a['adjacencies'] == ra['adjacencies'])
        add('c4', 'S', lang, round(a['S'], 3), round(ra['S'], 3), '3 decimals', rname,
            round(a['S'], 3) == round(ra['S'], 3), gl)
        d = abs(a['S_null'] - ra['S_null'])
        add('c5', 'S null mean', lang, round(a['S_null'], 4), round(ra['S_null'], 4), '3 dec, +-.001 (Monte Carlo)', rname,
            d <= .001 and round(a['S_null'], 3) == round(ra['S_null'], 3) or d <= .0005, gl)
        add('c6', 'S minus null', lang, round(a['S'] - a['S_null'], 3), round(ra['S'] - ra['S_null'], 3), '+-.001', rname,
            abs((a['S'] - a['S_null']) - (ra['S'] - ra['S_null'])) <= .001, gl)
        add('c7', 'adjacent p at 999 draws', lang, a['p'], ra['p999'], '.001', rname, ra['p999'] <= .001)
        add('c8a', 'placebo pairs', lang, pl['pairs'], rp['pairs'], 'exact', rname, pl['pairs'] == rp['pairs'],
            't881_order.py:132-141')
        add('c8b', 'placebo adjacencies', lang, pl['adjacencies'], rp['adjacencies'], 'exact', rname,
            pl['adjacencies'] == rp['adjacencies'], 't881_order.py:132-141')
        add('c9a', 'placebo S', lang, round(pl['S'], 3), round(rp['S'], 3), '3 decimals', rname,
            round(pl['S'], 3) == round(rp['S'], 3), 't881_order.py:132-141')
        add('c9b', 'placebo S null mean', lang, round(pl['S_null'], 4), round(rp['S_null'], 4), '+-.001', rname,
            abs(pl['S_null'] - rp['S_null']) <= .001)
        add('c9c', 'placebo p (1999 draws)', lang, pl['p'], round(rp['p'], 3), '+-.05 (Monte Carlo)', rname,
            abs(pl['p'] - rp['p']) <= .05)
        for part in 'AB':
            ta, ra_ = t['adjacent'][part], r['adjacent'][part]
            add('c11', f'Currier {part}: pairs, adjacencies, S', lang, f"{ta['pairs']}/{ta['adjacencies']}/{ta['S']:.3f}",
                f"{ra_['pairs']}/{ra_['adjacencies']}/{ra_['S']:.3f}", 'exact, exact, 3 dec', rname,
                (ta['pairs'], ta['adjacencies'], round(ta['S'], 3)) == (ra_['pairs'], ra_['adjacencies'], round(ra_['S'], 3)), gl)
        add('c10', 'exchange keeps page, edge glyphs; J unchanged', lang, 'claimed', r['meta']['invariants_ok'], 'exact', rname,
            r['meta']['invariants_ok'])
        add('c12', 'S unchanged by pair iteration order', lang, '', max(abs(v[0] - r['adjacent']['all']['S']) for v in r['meta']['plain_python'].values()),
            '1e-9', rname, all(abs(v[0] - ra['S']) < 1e-9 and v[1] == ra['pairs'] for v in r['meta']['plain_python'].values()))

# exact share of slots whose word the exchange changes (README: 57 to 58%)
rd = {'ZL': (.57, 'ZL3b-n.txt'), 'IT': (.58, 'IT2a-n.txt')}
for key, (claim, fn) in rd.items():
    S, _, _, _ = R.build(R.load(f'{W}/dl/ivtff/{fn}'))
    cells = defaultdict(Counter)
    for s in S:
        if not s['unread']:
            cells[(s['page'], s['first'], s['last'])][s['word']] += 1
    kept = sum(c * c / sum(cnt.values()) for cnt in cells.values() for c in cnt.values())
    n = sum(1 for s in S if not s['unread'])
    ex = 1 - kept / n
    add('c13', 'share of slots changed by the exchange, exact', 'ZL' if key == 'ZL' else 'IT2a', claim, round(ex, 4),
        'rounds to claim', 'glyph units', round(ex, 2) == claim)

# drawing gaps split words
w = R.clean_words('<%>kchsy.chydaiin.ol<->o,l,tchey.char.cfhar,am')
add('c14', 'drawing gap and comma split words (f1v.1)', 'ZL', "ol|o|l|tchey", '|'.join(w[2:6]), 'exact', 'parse', w[2:6] == ['ol', 'o', 'l', 'tchey'])
rows.sort(key=lambda r: (r['id'], r['language'], r['reading']))
with open(f'{W}/results/t891/checks.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['id', 'check', 'language', 'reading', 't881', 'recount', 'tolerance', 'pass_', 'where'])
    wr.writeheader()
    for r in rows:
        wr.writerow({k: r[k] for k in wr.fieldnames})
by = defaultdict(lambda: [0, 0])
for r in rows:
    by[r['reading']][0] += r['pass_']; by[r['reading']][1] += 1
print(dict(by))
for r in rows:
    if not r['pass_'] and r['reading'] == 'glyph units + lines with slots':
        print('FAIL', r)
