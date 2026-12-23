import sys, csv, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1279_lib import load
DL, T808, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
pages = {p['f']: p for p in load(DL + '/ivtff/ZL3b-n.txt')}
rows = []
for r in csv.DictReader(open(OUT + '/pass1/checks.csv')):
    case = r['case']
    if r['result'] == 'FAIL':
        pg = [p for p in re.findall(r'\d+', r['case'])]
        case = 'scripts/t1279_recount.py (F690 block); ZL3b-n.txt:%d f79v>f80r unchanged pair, membership differs' % pages['f80r']['ln']
    rows.append(['pass1 own conventions', r['row'], r['quantity'], r['order'], r['expected'], r['got'], r['result'], r['deciding'], case])
dec = {'S296': 'yes', 'S743': 'yes', 'S879': 'yes', 'S877': 'yes', 'S893': 'yes', 'S690': 'yes'}
for r in csv.DictReader(open(OUT + '/pass2/pass2.csv')):
    d = dec.get(r['row'], 'no')
    if r['result'] == 'n/a': d = 'no'
    rows.append(['pass2 reviewed conventions', r['row'], r['quantity'], r['order'], r['expected'], r['got'], r['result'], d, r['case']])
orders = {r['order']: r for r in csv.DictReader(open(T808 + '/orders.csv'))}
for nm, n in (('T14', 'N062'), ('T15', 'N036')):
    pass
# nesting: central sheet of the nested row sharing the named sequence's permutation
for nm, srow in (('T14', 'S062'), ('T15', 'S036')):
    lv = list(map(int, orders[srow]['leaves'].split()))
    perm = lv[0::2]
    central = perm[4]
    elig = {75, 76, 77, 78}
    lost = 1 if min(central, 159 - central) in elig else 0
    rows.append(['pass1 own conventions', 'R8', 'nested row with the same permutation: eligible M sheets turned central', nm,
                 '', lost, 'n/a', 'no', 'central sheet %d-%d' % (min(central, 159 - central), max(central, 159 - central))])
with open(OUT + '/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['reading', 'row', 'quantity', 'order', 'expected', 'got', 'result', 'deciding', 'failing_case'])
    w.writerows(rows)
fails = [r for r in rows if r[6] == 'FAIL']
print(len(rows), 'rows;', len(fails), 'FAIL')
for r in fails: print(r)
