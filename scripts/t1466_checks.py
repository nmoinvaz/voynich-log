"""T1466: compare recount2.md with T422d's logged values (F481 / t422d.md). Writes checks.csv. Standard library only.
usage: python3 -I -B t1466_checks.py <out dir>"""
import csv, math, re, sys
out = sys.argv[1]
md = open(out + '/recount2.md', encoding='utf-8').read().split('\n')
SRC = 'scripts/t1466_recount2.py'

def rows(prefix):
    return [l for l in md if l.startswith(prefix)]

def table_row(name):
    r = [l for l in md if l.startswith('| ' + name + ' |') and l.count('|') > 5]
    assert len(r) == 1, name
    return [c.strip() for c in r[0].strip('|').split('|')]

TARGET = {
 'Voynich ZL': ['42 / 23', '0.548 / 0.515 / 0.652 / 0.607', '+0.033', (-0.143, 0.213), '2.79', (-11.33, 12.76), True,
                '2.071 / 1.223 / 1.609 / 1.534', '+0.848', (0.298, 1.306), '0.37', (-0.08, 0.95), False, 'undecided'],
 'Voynich IT2a': ['43 / 23', '0.558 / 0.548 / 0.696 / 0.586', '+0.010', (-0.167, 0.192), '3.79', (-12.16, 13.35), True,
                  '2.233 / 1.298 / 1.739 / 1.506', '+0.934', (0.416, 1.470), '0.22', (-0.28, 0.65), False, 'undecided'],
 'Latin, none plant, pour 1': ['42 / 23', '0.143 / 0.175 / 0.304 / 0.229', '-0.032', (-0.163, 0.108), '-1.70', (-12.75, 9.51), True,
                '1.238 / 1.301 / 1.478 / 1.931', '-0.063', (-0.408, 0.309), '-10.02', (-51.68, 48.13), True, 'none usable'],
 'Latin, none plant, pour 2': ['42 / 23', '0.119 / 0.214 / 0.043 / 0.122', '-0.095', (-0.202, 0.030), '0.97', (-3.10, 5.91), True,
                '1.714 / 1.563 / 1.957 / 1.729', '+0.151', (-0.293, 0.634), '1.10', (-7.80, 9.57), True, 'none usable'],
}
rec = []
def add(case, kind, deciding, target, own, ok, note=''):
    rec.append([case, kind, 'yes' if deciding else 'no', target, own, 'pass' if ok else 'FAIL', (SRC + ':' + note) if (not ok and note) else note])

def parse(name):
    c = table_row(name)
    def ci(s):
        m = re.match(r'([+-]?[\d.]+) \(([+-]?[\d.]+) to ([+-]?[\d.]+)\)( \(not usable\))?', s)
        return m[1], (float(m[2]), float(m[3])), bool(m[4])
    pages, icells = c[1], c[2]
    g, gci, _ = ci(c[3]); l, lci, nu = ci(c[4])
    ccells = c[5]; cg, cgci, _ = ci(c[6]); cl, clci, cnu = ci(c[7])
    return [pages, icells, g, gci, l, lci, nu, ccells, cg, cgci, cl, clci, cnu, c[8]]

spread = {}
for l in md:
    m = re.match(r'\| (ZL|IT2a|none 1|none 2) \| (init|count) \| (.*) \|$', l)
    if m:
        v = [tuple(float(x) for x in c.split(' ± ')) for c in m[3].split(' | ')]
        spread[(m[1], m[2])] = v

def tol_end(sd, last):
    return 4 * math.sqrt(2) * sd + last / 2

def check_row(key, label, deciding):
    own = parse(key); tg = TARGET[key]
    sk = {'Voynich ZL': 'ZL', 'Voynich IT2a': 'IT2a', 'Latin, none plant, pour 1': 'none 1', 'Latin, none plant, pour 2': 'none 2'}[key]
    names = ['pages', 'init cells', 'init gap', 'init gap CI', 'init lambda', 'init lambda CI', 'init not usable',
             'count cells', 'count gap', 'count gap CI', 'count lambda', 'count lambda CI', 'count not usable', 'reading']
    for i, n in enumerate(names):
        t, o = tg[i], own[i]
        case = f'{label} {n}'
        if n.endswith('CI'):
            meas = n.split()[0]; col = 0 if 'gap' in n else 2
            ok = True; det = []
            for j, e in enumerate(('lo', 'hi')):
                sd = spread[(sk, meas)][col + j][1]; last = .001 if 'gap' in n else .01
                d = abs(o[j] - t[j]); tl = tol_end(sd, last); ok &= d <= tl
                det.append(f'{e} {t[j]:+.3f} vs {o[j]:+.3f} (diff {d:.3f}, tol {tl:.3f})')
            add(case, 'draw interval end', deciding, t, o, ok, '; '.join(det))
        else:
            ok = (t == o)
            add(case, 'exact', deciding, t, o, ok)

for k in TARGET:
    check_row(k, k, k.startswith('Voynich'))

# descriptive
for name, tl, ts in (('Voynich ZL', '43.0 / 41.4 / 52.6 / 53.7', '0.055 / 0.032 / 0.035 / 0.032'), ('Voynich IT2a', '44.2 / 42.0 / 55.0 / 54.1', '0.057 / 0.033 / 0.035 / 0.031')):
    c = table_row(name)
    # descriptive table rows share the name prefix; pick the one with 3 cells
    r = [l for l in md if l.startswith('| ' + name + ' |') and l.count('|') == 4][0]
    cc = [x.strip() for x in r.strip('|').split('|')]
    add(f'{name} length', 'exact', True, tl, cc[1], tl == cc[1])
    add(f'{name} rest-of-line share', 'exact', True, ts, cc[2], ts == cc[2])

# planted rows
PL = {'Latin, entry plant, pour 1': ('entry', 1, 'entry', ['0.405', '0.175', '0.652', '0.538'], ['2.548', '1.301', '2.957', '3.179']),
      'Latin, entry plant, pour 2': ('entry', 2, 'entry', ['0.405', '0.214', '0.391', '0.481'], ['2.857', '1.563', '3.174', '3.156']),
      'Latin, page-only plant, pour 1': ('page-only', 1, 'undecided', ['0.405', '0.175', '0.609', '0.229'], ['2.548', '1.301', '2.739', '1.931']),
      'Latin, page-only plant, pour 2': ('page-only', 2, 'ordinary', ['0.405', '0.214', '0.652', '0.122'], ['2.857', '1.563', '3.565', '1.729'])}
pl_sp = {}
for l in md:
    m = re.match(r'\| (entry|page-only) \| (\d) \| (.*) \|$', l)
    if m and ' ± ' in l:
        pl_sp[(m[1], int(m[2]))] = [tuple(float(x) for x in c.split(' ± ')) for c in m[3].split(' | ')]
for key, (mode, pour, rd, ic, cc) in PL.items():
    c = table_row(key); own_i = [x.strip() for x in c[2].split('/')]; own_c = [x.strip() for x in c[5].split('/')]
    sp = pl_sp[(mode, pour)]  # init op, rp, rl, count op, rp, rl
    for meas, tgt, own, base in (('init', ic, own_i, 0), ('count', cc, own_c, 3)):
        for idx, nm, sidx in ((0, 'O page', 0), (1, 'O later', None), (2, 'R page', 1), (3, 'R later', 2)):
            t, o = float(tgt[idx]), float(own[idx])
            case = f'{key} {meas} {nm}'
            if idx == 1 or (mode == 'page-only' and idx == 3):
                add(case, 'exact (unplanted)', False, tgt[idx], own[idx], tgt[idx] == own[idx])
            else:
                sd = sp[base + sidx][1]; tl = tol_end(sd, .001)
                add(case, 'draw cell (planted)', False, tgt[idx], own[idx], abs(t - o) <= tl,
                    f'diff {abs(t-o):.3f} tol {tl:.3f}')
    add(f'{key} reading', 'call', True, rd, c[8], rd == c[8])

# tallies
txt = '\n'.join(md)
m = re.search(r'Readings out of 10: (.*)', txt)
tally = {}
for part in m[1].split(', '):
    mm = re.match(r'(\S+) plant -> (.*) (\d+)$', part); tally[(mm[1], mm[2])] = int(mm[3])
def count_check(case, ht, ho, deciding=True):
    pb = (ht + ho + 1) / 22; se = 10 * math.sqrt(pb * (1 - pb) / 10); tl = 4 * math.sqrt(2) * se + .5
    add(case, 'draw count over 10 pours', deciding, ht, ho, abs(ht - ho) <= tl, f'diff {abs(ht-ho)} tol {tl:.1f}')
count_check('entry plant reads entry /10', 10, tally.get(('entry', 'entry'), 0))
count_check('none plant reads none usable /10', 10, tally.get(('none', 'none usable'), 0))
count_check('page-only plant reads ordinary /10', 5, tally.get(('page-only', 'ordinary'), 0))
count_check('page-only plant reads undecided /10', 5, tally.get(('page-only', 'undecided'), 0))
ctl_fail_own = not (tally.get(('entry', 'entry'), 0) >= 8 and tally.get(('page-only', 'ordinary'), 0) >= 8 and tally.get(('page-only', 'entry'), 0) <= 1 and tally.get(('none', 'entry'), 0) <= 1)
add('controls call: FAIL (page-only ordinary 5 < 8)', 'call', True, 'FAIL', 'FAIL' if ctl_fail_own else 'pass', ctl_fail_own)
add('overall call: control-failed', 'call', True, 'control-failed', 'control-failed' if ctl_fail_own else 'other', ctl_fail_own)

# exploratory
def cellvals(name, col):
    c = table_row(name); return [float(x) for x in c[col].split('/')]
def desc(name):
    r = [l for l in md if l.startswith('| ' + name + ' |') and l.count('|') == 4][0]
    cc = [x.strip() for x in r.strip('|').split('|')]
    return [float(x) for x in cc[1].split('/')], [float(x) for x in cc[2].split('/')]
for name, sh, cnt in (('Voynich ZL', (.032, .032, .055), (1.53, 1.22)), ('Voynich IT2a', (.031, .033, .057), (1.51, 1.30))):
    ln, sv = desc(name); cc = cellvals(name, 5)
    add(f'{name} recipe later share = other later share, page head higher', 'exploratory', False, sh, (sv[3], sv[1], sv[0]), (round(sv[3], 3), round(sv[1], 3), round(sv[0], 3)) == (sh[0], sh[1], sh[2]))
    add(f'{name} count per line recipe later vs other later', 'exploratory', False, cnt, (round(cc[3], 2), round(cc[1], 2)), (round(cc[3], 2), round(cc[1], 2)) == cnt)
    add(f'{name} recipe later lines about 30% longer', 'exploratory', False, '~30%', f'{100*(ln[3]/ln[1]-1):.1f}%', 25 <= 100 * (ln[3] / ln[1] - 1) <= 35)
    tl_ = '0.37' if name.endswith('ZL') else '0.22'; ol_ = table_row(name)[7].split(' ')[0]
    add(f'{name} count lambda {tl_} (quarter to third of the way)', 'exploratory', False, tl_, ol_, tl_ == ol_)

with open(out + '/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['case', 'kind', 'deciding', 'target', 'own', 'result', 'location_or_detail'])
    w.writerows([[str(x) for x in r] for r in rec])
n = len(rec); fails = [r for r in rec if r[5] == 'FAIL']
print(n, 'checks', len(fails), 'FAIL'); [print(r) for r in fails]
