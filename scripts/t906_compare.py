"""T906: compare the recount to T890's result files. Usage: t906_compare.py IVTFF_DIR T890_DIR OUTDIR"""
import sys, os, csv
IV, T890, OUT = sys.argv[1:4]
sys.argv = [sys.argv[0], IV, OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t906_recount as R

def rd(name):
    return list(csv.DictReader(open(os.path.join(T890, name))))

def sig3(x):
    return float('%.3g' % float(x))

checks = []
def add(group, item, theirs, mine, kind):
    """kind: 'count' exact; 'num' equal to 3 significant figures"""
    if kind == 'count':
        ok = int(float(theirs)) == int(mine)
    else:
        t, m = float(theirs), float(mine)
        s_ = str(theirs)
        dec = len(s_.split('.')[1]) if '.' in s_ else 0
        ok = sig3(t) == sig3(m) or round(m, dec) == round(t, dec)
    checks.append((group, item, theirs, mine, 'pass' if ok else 'FAIL'))

data = {}
for rdg, fn in R.FILES.items():
    fl = R.read_first_lines(os.path.join(IV, fn))
    data[rdg] = fl
res = {}
for rdg, fl in data.items():
    for kind, lab in (('pf', 'p/f'), ('t', 't'), ('k', 'k')):
        res[(rdg, lab, False)] = R.run(R.prep(fl, kind, False))
        res[(rdg, lab, True)] = R.run(R.prep(fl, kind, True))

# results.csv (decisive)
for row in rd('results.csv'):
    r = res[(row['reading'], row['mark'], False)]
    g = 'results.csv ' + row['reading'] + ' ' + row['mark']
    add(g, 'lines', row['lines'], r['lines'], 'count')
    add(g, 'pairs', row['pairs'], r['pairs'], 'count')
    for k in ('expected', 'sd', 'oe', 'p', 'upper'):
        add(g, k, row[k], r[k], 'num')
for row in rd('beside_k.csv'):
    r = res[(row['reading'], 'k', False)]
    g = 'beside_k.csv ' + row['reading']
    add(g, 'lines', row['lines'], r['lines'], 'count')
    add(g, 'pairs', row['pairs'], r['pairs'], 'count')
    for k in ('expected', 'sd', 'oe', 'p', 'upper'):
        add(g, k, row[k], r[k], 'num')
for row in rd('beside_commas_joined.csv'):
    r = res[(row['reading'], row['mark'], True)]
    g = 'beside_commas_joined.csv ' + row['reading'] + ' ' + row['mark']
    add(g, 'lines', row['lines'], r['lines'], 'count')
    add(g, 'pairs', row['pairs'], r['pairs'], 'count')
    for k in ('expected', 'sd', 'oe', 'p', 'upper'):
        add(g, k, row[k], r[k], 'num')
# separators
name = {'space': 'space', 'comma': 'comma', 'drawing gap': 'gap'}
for row in rd('beside_gaps.csv'):
    r = res[(row['reading'], 'p/f', False)]
    s = name[row['separator']]
    g = 'beside_gaps.csv %s %s' % (row['reading'], row['separator'])
    add(g, 'pairs', row['pairs'], r['sep_obs'][s], 'count')
    add(g, 'expected', row['expected'], r['sep_exp'][s], 'num')
# profile: fitted weights and shares (fit lines)
for row in rd('profile.csv'):
    lab = row['mark']
    r = res[(row['reading'], lab, False)]
    b = int(row['fifth']) - 1
    g = 'profile.csv %s %s fifth %s' % (row['reading'], lab, row['fifth'])
    # marked and slots per fifth
    recs = R.prep(data[row['reading']], {'p/f': 'pf', 't': 't', 'k': 'k'}[lab])
    mk = sl = 0
    for rc in recs:
        for i, v in enumerate(rc['marks']):
            if R.binof(i, rc['n']) == b:
                sl += 1; mk += v
    add(g, 'marked', row['marked'], mk, 'count')
    add(g, 'slots', row['slots'], sl, 'count')
    add(g, 'weight', row['weight'], r['w'][b], 'num')
# margins
for row in rd('margins.csv'):
    lab = row['mark']
    recs = R.prep(data[row['reading']], {'p/f': 'pf', 't': 't', 'k': 'k'}[lab])
    g = 'margins.csv %s %s' % (row['reading'], lab)
    add(g, 'lines', row['lines'], len(recs), 'count')
    add(g, 'lines_k2', row['lines_k2'], sum(1 for x in recs if sum(x['marks']) >= 2), 'count')
    add(g, 'marked', row['marked'], sum(sum(x['marks']) for x in recs), 'count')
    add(g, 'slots', row['slots'], sum(x['n'] for x in recs), 'count')
    add(g, 'max_slots', row['max_slots'], max(x['n'] for x in recs), 'count')
    # flat-weight expectation and sd
    E = V = 0.0
    for x in recs:
        d = R.pair_dist([1.0] * x['n'], sum(x['marks']))
        mu = sum(k * v for k, v in enumerate(d))
        E += mu; V += sum(k * k * v for k, v in enumerate(d)) - mu * mu
    add(g, 'expected_flat', row['expected_flat'], E, 'num')
    add(g, 'sd_flat', row['sd_flat'], V ** .5, 'num')
# T890 checks.csv: first lines and sha
import hashlib
for row in rd('checks.csv'):
    rdg = row['reading']
    if row['check'] == 'first lines':
        add('checks.csv ' + rdg, 'first lines', row['value'], len(data[rdg]), 'count')
    if row['check'] == 'sha256':
        mine = hashlib.sha256(open(os.path.join(IV, R.FILES[rdg]), 'rb').read()).hexdigest()
        checks.append(('checks.csv ' + rdg, 'sha256', row['value'][:12], mine[:12], 'pass' if mine == row['value'] else 'FAIL'))
# verdict under the plan's table
pf = [res[(x, 'p/f', False)] for x in ('ZL', 'IT2a')]
tt = [res[(x, 't', False)] for x in ('ZL', 't' and 'IT2a')]
first = all(r['oe'] >= 1.15 and r['p'] <= .01 for r in pf)
if first:
    ex = lambda r: r['pairs'] - r['expected']
    half = [ex(t) >= .5 * ex(p) for p, t in zip(pf, tt)]
    verdict = 'explained-by-control' if any(half) else 'supported'
elif all(r['upper'] < 1.12 for r in pf):
    verdict = 'refuted'
else:
    verdict = 'undecided'
checks.append(('verdict.txt', 'verdict from recount', open(os.path.join(T890, 'verdict.txt')).read().strip(), verdict,
               'pass' if verdict == open(os.path.join(T890, 'verdict.txt')).read().strip() else 'FAIL'))
with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['group', 'item', 't890', 't906', 'result'])
    w.writerows(checks)
n = len(checks); bad = [c for c in checks if c[4] != 'pass']
print(n, 'checks', len(bad), 'fail')
for c in bad:
    print(c)
