"""Compare T413b's report and F438 with the recount. Usage: t1461_checks.py REPORT.md SEEDS.json OUT.csv"""
import csv, json, math, statistics, sys

report, seeds_path, dest = sys.argv[1:]
res = json.load(open(seeds_path))
seeds = sorted(res, key=int)
first = res['1']
rows = []


def add(name, target, values, digits, deciding, drawn, beside):
    own = values[0]
    if isinstance(own, str):
        rows.append([name, target, own, 'exact', deciding, target == own, beside])
        return
    half = .5 * 10 ** -digits
    tol = 4 * math.sqrt(2) * statistics.stdev(values) + half if drawn else half
    rows.append([name, target, f'{own:.{digits + 2}f}' if digits else own, f'{tol:.4f}' if drawn else 'exact',
                 deciding, abs(float(target) - own) <= tol + 1e-9, beside])


names = {"Latin in the Voynich's lines": 'latin', 'Voynich ZL, 50% of last words swapped by length': 'swap',
         'Voynich ZL': 'ZL', 'Voynich IT2a': 'IT2a'}
for line in open(report, encoding='utf-8'):
    f = [x.strip() for x in line.strip().strip('|').split('|')]
    if f[0] not in names:
        continue
    text, lg = names[f[0]], f[1]
    p5, med, p95 = f[4].split(' / ')
    same_last, same_mid = f[7].split(' / ')
    para_n, para_z = f[8].split(', ')
    cols = [('n', f[2], 0), ('z', f[3], 2), ('p5', p5, 2), ('median', med, 2), ('p95', p95, 2), ('ratio', f[5], 2),
            ('call', f[6], 0), ('same_last', same_last, 3), ('same_mid', same_mid, 3), ('para_n', para_n, 0),
            ('para_z', para_z, 2)]
    for key, target, digits in cols:
        counted = key in ('n', 'para_n', 'call')
        drawn = key in ('z', 'p5', 'median', 'p95', 'ratio', 'para_z') or (text == 'swap' and key.startswith('same'))
        deciding = text in ('latin', 'swap') or counted
        values = [res[s][f'keep {text} {lg}'][key] for s in seeds]
        beside = first[f'delete {text} {lg}'][key]
        add(f'{text} {lg} {key}', int(target) if key in ('n', 'para_n') else target, values, digits, deciding, drawn,
            round(beside, 4) if isinstance(beside, float) else beside)

voy = [f'{t} {l}' for t in ('ZL', 'IT2a') for l in 'AB']
swaps = ['swap A', 'swap B']


def over(br, keys, field, fn):
    return [fn(res[s][f'{br} {k}'][field] for k in keys) for s in seeds]


for name, target, keys, field, fn, dec in [
        ('F438 Voynich ratio low', '1.03', voy, 'ratio', min, False),
        ('F438 Voynich ratio high', '1.25', voy, 'ratio', max, False),
        ('F438 swap ratio low', '0.43', swaps, 'ratio', min, True),
        ('F438 swap ratio high', '0.46', swaps, 'ratio', max, True),
        ('F438 Latin A z', '1.97', ['latin A'], 'z', min, True),
        ('F438 Latin A 5th pct', '2.15', ['latin A'], 'p5', min, True)]:
    add(name, target, over('keep', keys, field, fn), 2, dec, True, round(over('delete', keys, field, fn)[0], 4))


def outcomes(cells):
    out = {}
    for lg in 'AB':
        out[f'control Latin {lg}'] = 'pass' if cells[f'latin {lg}']['z'] >= cells[f'latin {lg}']['p5'] else 'fail'
        out[f'control swap {lg}'] = 'pass' if cells[f'swap {lg}']['z'] < cells[f'swap {lg}']['p5'] else 'fail'
    ok = all(v == 'pass' for v in out.values())
    out['controls overall'] = 'pass' if ok else 'fail'
    for lg in 'AB':
        a, b = cells[f'ZL {lg}']['call'], cells[f'IT2a {lg}']['call']
        out[f'layout {lg} verdict'] = ('control-failed' if not ok else 'supported' if a == b == 'weaker' else
                                       'refuted' if a == b == 'as mid-line' else 'undecided')
    return out


def pick(s, br):
    return outcomes({k[len(br) + 1:]: v for k, v in res[s].items() if k.startswith(br + ' ')})


logged = {'control Latin A': 'fail', 'control Latin B': 'pass', 'control swap A': 'pass', 'control swap B': 'pass',
          'controls overall': 'fail', 'layout A verdict': 'control-failed', 'layout B verdict': 'control-failed'}
own, other = pick('1', 'keep'), pick('1', 'delete')
for k, v in logged.items():
    rows.append([k, v, own[k], 'exact', True, v == own[k], other[k]])

with open(dest, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T413', 'recount', 'tolerance', 'deciding', 'pass', 'recount_braces_deleted'])
    w.writerows(rows)

dec = [r for r in rows if r[4]]
print(f'deciding {sum(r[5] for r in dec)}/{len(dec)}; other {sum(r[5] for r in rows if not r[4])}/{len(rows) - len(dec)}')
for r in rows:
    if not r[5]:
        print('FAIL', r)
for br in ('keep', 'delete'):
    for k in logged:
        print(br, k, {v: sum(pick(s, br)[k] == v for s in seeds) for v in sorted({pick(s, br)[k] for s in seeds})})
    for c in ('latin A', 'latin B'):
        for key in ('z', 'p5', 'ratio'):
            v = [res[s][f'{br} {c}'][key] for s in seeds]
            print(br, c, key, f'mean {statistics.mean(v):.3f} sd {statistics.stdev(v):.3f} range {min(v):.2f}..{max(v):.2f}')
