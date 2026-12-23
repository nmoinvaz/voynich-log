"""T1047: after the recount, compare line-level sets with results/t794/lines.csv and pairs.csv.
usage: t1047_crosscheck.py DLDIR T794DIR OUTDIR"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1047_recount as R

dl, t794, out = sys.argv[1:4]
R.DL = dl
R.STARTMODE = 'anywhere'
data = {n: R.load(os.path.join(dl, p)) for n, p in R.FILES}
z = data['ZL3b']
ed = {'ZL1b': '1b', 'ZL1c': '1c', 'ZL1r': '1r', 'ZL2b': '2b', 'ZL3a': '3a', 'IT2a': 'IT2a-n', 'GC2a': 'GC2a-n',
      'FG2a': 'FG2a-n', 'CD2a': 'CD2a-n'}
inv = {v: k for k, v in ed.items()}
ch = {n: set() for n in inv.values()}; ms = {n: set() for n in inv.values()}
lost = {n: set() for n in inv.values()}; gained = {n: set() for n in inv.values()}
with open(os.path.join(t794, 'lines.csv')) as f:
    for r in csv.DictReader(f):
        if r['mode'] != 'explicit' or r['edition'] not in inv:
            continue
        k = tuple(r['locus'].split('.'))
        if r['role_check'] == 'changed': ch[inv[r['edition']]].add(k)
        elif r['role_check'] == 'missing': ms[inv[r['edition']]].add(k)
with open(os.path.join(t794, 'pairs.csv')) as f:
    for r in csv.DictReader(f):
        if r['mode'] != 'explicit' or r['edition'] not in inv:
            continue
        a = tuple(r['upper'].split('.')); b = tuple(r['lower'].split('.'))
        if r['comparison'] == 'lost': lost[inv[r['edition']]].add((a, b))
        elif r['comparison'] == 'gained': gained[inv[r['edition']]].add((a, b))
rows = []
for n in sorted(inv.values(), key=lambda n: [x for x, _ in R.FILES].index(n)):
    c, m, ab, same = R.role_compare(z, data[n], 'E')
    lo, ga = R.link_compare(z, data[n], 'E')
    mine = {'role changed': {L['key'] for L, a, b in c}, 'role missing': {L['key'] for L in m + ab},
            'link lost': set(lo), 'link gained': set(ga)}
    theirs = {'role changed': ch[n], 'role missing': ms[n], 'link lost': lost[n], 'link gained': gained[n]}
    for q in mine:
        rows.append((n, q, len(mine[q]), len(theirs[q]), len(mine[q] - theirs[q]), len(theirs[q] - mine[q]),
                     'identical' if mine[q] == theirs[q] else 'DIFFERENT'))
with open(os.path.join(out, 'crosscheck_t794_csv.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow('source set mine t794 only_mine only_t794 status'.split())
    w.writerows(rows)
print(sum(r[-1] != 'identical' for r in rows), 'differing sets of', len(rows))
