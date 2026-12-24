"""Compare T296's printed values with the recount: results/t1739/checks.csv."""
import csv

D = 'results/t1739/'
main = {r['text']: r for r in csv.DictReader(open(D + 'main.csv'))}
sd = {(r['text'], r['stat']): float(r['sd']) for r in csv.DictReader(open(D + 'spread.csv')) if r['n'] in ('40', '20') and r['stat'].startswith(('boot_', 'draw_'))}

TARGETS = {
    'B-kept': ('B', 2204, 5579, -.029, -.045, -.015),
    'A-kept': ('A', 1082, 733, -.051, -.082, -.011),
    'filler': ('filler', 6612, 14095, -.005, -.012, .002),
    'planted': ('planted', 6612, 14095, -.022, -.029, -.015),
}
out, ok = [], True

def add(name, target, got, tol, passed):
    global ok
    ok &= passed
    out.append((name, target, got, tol, 'yes', 'yes' if passed else 'no'))

for key, (label, *t) in TARGETS.items():
    r = main[key]
    for stat, target in zip(('lines', 'pairs', 'delta', 'lo', 'hi'), t):
        got = float(r[stat])
        if stat in ('lines', 'pairs'):
            add(f'{label}_{stat}', target, int(got), 'exact', got == target)
        elif label in 'BA' and stat == 'delta':
            add(f'{label}_{stat}', f'{target:.3f}', r[stat], 'last digit', f'{got:.3f}' == f'{target:.3f}')
        else:
            src = 'draw' if label in ('filler', 'planted') else 'boot'
            tol = 4 * 2 ** .5 * sd[key, f'{src}_{stat}'] + .0005
            add(f'{label}_{stat}', f'{target:.3f}', r[stat], f'{tol:.4f}', abs(got - target) <= tol)

f, p, b = main['filler'], main['planted'], main['B-kept']
add('gate_filler_interval_includes_0', 'pass', f"{f['lo']} to {f['hi']}", 'exact', float(f['lo']) <= 0 <= float(f['hi']))
add('gate_planted_interval_below_0', 'pass', p['hi'], 'exact', float(p['hi']) < 0)
add('call_on_B', 'supported', 'supported' if float(b['hi']) < 0 else 'not supported', 'exact', float(b['hi']) < 0)

with open(D + 'checks.csv', 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(('name', 'target', 'recount', 'tolerance', 'deciding', 'pass'))
    w.writerows(out)
print(len(out), 'rows,', sum(x[-1] == 'yes' for x in out), 'pass; verdict', 'supported' if ok else 'refuted')
