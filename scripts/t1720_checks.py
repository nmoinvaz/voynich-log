"""Writes checks.csv and unstated.csv from judged.log."""
import csv, re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from t1720_compare import TARGET, rows, share_tol, write

ROOT = __file__.rsplit('/', 2)[0]
OUT = ROOT + '/results/t1720/'
GATE = r'found (\d+) false (\d+) range (\S+) (\S+) median (\S+)'
data = {}
for line in open(OUT + 'judged.log'):
    r, g, rest = line.rstrip().split(' ', 2)
    d = data.setdefault((r, g), {})
    if m := re.match(r'lines (\d+) used (\d+)', rest):
        d['l'], d['u'] = int(m[1]), int(m[2])
    elif m := re.match(r'(gate|owngate) ' + GATE, rest):
        d[m[1]] = [int(m[2]), int(m[3]), float(m[4]), float(m[5]), float(m[6])]
    elif m := re.match(r'z (\S+) ownmean (\S+) s (\S+)', rest):
        d['z'], d['ownmean'], d['s'] = map(float, m.groups())
    elif m := re.match(r'combined (\S+)', rest):
        d['c'] = float(m[1])
    elif m := re.match(r'z (\S+) used (\d+)', rest):
        d['oz'], d['ou'] = float(m[1]), int(m[2])

out = rows({k: (d['l'], d['u'], d['z'], d['s'], d['gate'][0], d['gate'][1])
            for k, d in data.items() if k in TARGET})

def add(name, target, mine, tol, ok):
    out.append(('no', name, target, mine, tol, ok))

RANGES = {('ZL3b', '1'): (3.8, 10.0, 6.7), ('ZL3b', '2'): (2.1, 5.8, 4.6), ('ZL3b', '3'): (2.7, 6.9, 4.2),
          ('IT2a', '1'): (2.8, 10.8, 6.2), ('IT2a', '2'): (1.9, 8.8, 4.9), ('IT2a', '3'): (2.8, 7.7, 5.2)}
for (r, h), target in RANGES.items():
    d = data[r, h]
    for name, t, o in zip(('planted z low', 'planted z high', 'planted z median'), target, d['gate'][2:]):
        add(f'{r} hand {h} {name}', t, o, .05, abs(t - o) <= .05)
    tf, tz = TARGET[r, h][3], TARGET[r, h][2]
    f = d['owngate'][0]
    tol = share_tol(tf, f)
    add(f'{r} hand {h} plants found, own seeds', tf, f, round(tol, 2), abs(f - tf) <= tol)
    tol = 4 * 2 ** .5 * d['s'] + .005
    add(f'{r} hand {h} observed z, mean of 20 own seeds', tz, d['ownmean'], round(tol, 3), abs(tz - d['ownmean']) <= tol)
for r, h, l, u in (('ZL3b', '5', 94, 70), ('ZL3b', 'A-1', 80, 71), ('IT2a', '5', 94, 70), ('IT2a', 'A-1', 80, 69)):
    d = data[r, h]
    add(f'{r} hand {h} lines', l, d['l'], 0, l == d['l'])
    add(f'{r} hand {h} lines of 6+ words', u, d['u'], 0, u == d['u'])
for r, c, z, u in (('ZL3b', 1.015, .012, 2624), ('IT2a', .171, -.255, 2604)):
    d = data[r, 'pooled'], data[r, 'onelayout']
    add(f'{r} pooled combined z', c, d[0]['c'], .0005, abs(c - d[0]['c']) <= .0005)
    add(f'{r} pooled one-layout z', z, d[1]['oz'], .0005, abs(z - d[1]['oz']) <= .0005)
    add(f'{r} pooled one-layout lines', u, d[1]['ou'], 0, u == d[1]['ou'])
write(OUT + 'checks.csv', out)
print(sum(x[0] == 'yes' for x in out), 'deciding,', sum(x[0] == 'yes' and not x[5] for x in out), 'fail;',
      sum(x[0] == 'no' for x in out), 'beside,', sum(x[0] == 'no' and not x[5] for x in out), 'fail')

UNSTATED = [
    ('locus lines read', 'any P locus; page needs $L A or B', 'guessed all P loci'),
    ('uncertain space (comma)', 'breaks a word', 'same'),
    ('<-> gap', 'breaks a word', 'same'),
    ('[a:b] and {..}', 'first reading; brace letters kept', 'same'),
    ('words with other than a-z', 'dropped', 'kept'),
    ('paragraph start', '<%>, an @ locus or a new page', '<%> or a new page'),
    ('paragraph end', '<$> not used to close a paragraph', '<$> closed it'),
    ('line order in a hand', 'all Currier A paragraphs then all B', 'file order'),
    ('glyph units', 'cth ckh cph cfh ch sh else one letter', 'same'),
    ('key statistic', 'one MI of opening with all glyphs of words 3-5; z from 1000 permutations', 'three MIs, one per word, z summed over sqrt 3'),
    ('permutation seed', 'Random(11)', 'own'),
    ('planted-key ranks', 'openings of all lines after the first, on the shuffled copy', 'openings of 6+ word lines'),
    ('planted-key lines', 'every line after the first; one draw per line', 'lines of 6+ words'),
    ('gate seeds', 'Random(691-READING-5-HAND-K), shared by the two copies', 'own'),
    ('median of 20', 'upper of the two middle values', 'mean of the two'),
]
with open(OUT + 'unstated.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(('step', 'convention taken from the reviewed code', 'blind guess'))
    w.writerows(UNSTATED)
