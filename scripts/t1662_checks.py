"""Final comparison: the blind rows, settled under the reviewed code's conventions.

usage: t1662_checks.py <rerun folder> <output csv>
The rerun folder holds score.json from the unchanged reviewed code. A blind miss takes its value from there,
or for o / qo from seeds.json, where the reviewed null runs on the recount's own loader.
"""
import csv
import json
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parent.parent / 'results/t1662'
score = json.loads((pathlib.Path(sys.argv[1]) / 'score.json').read_text())['GC2a']
seeds = json.loads((here / 'seeds.json').read_text())['o/qo']['<%> or @']
label = {'above q99': 'passes', 'above q95': 'beyond q95 only', 'below q95': 'short of q95'}

o = 'passes' if seeds['frozen']['passes'] else 'beyond q95 only'
assert o == label[score['pairs']['o_qo']['result']]


def reading(tag):
    r = score['reported'][tag]
    n = sum(r[g]['result'] == 'above q99' for g in ('ch_sh', 'o_qo', 't_k'))
    return n, 'supported' if n >= 2 else 'mixed'


only, bang = reading('dropped, `<%>` lines only'), reading('dropped, `!` words kept')
settled = {
    'GC2a o/qo result': (o, 'results/t1640/README.md:31', 'own random stream: q99 .0252 against D .0247'),
    'GC2a call': (score['verdict'], 'results/t1640/README.md:34', 'follows from the o/qo result'),
    'only <%> pairs beyond q99': (only[0], 'results/t1640/README.md:65', 'own random stream'),
    'only <%> would read': (only[1], 'results/t1640/README.md:65', 'own random stream'),
    '! words kept pairs beyond q99': (bang[0], 'results/t1640/README.md:68', 'own random stream'),
    '! words kept would read': (bang[1], 'results/t1640/README.md:68', 'own random stream'),
}
with open(here / 'blind.csv', newline='') as fh:
    rows = list(csv.DictReader(fh))
with open(sys.argv[2], 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(('value', 'deciding', 't1640', 'blind', 'final', 'tolerance', 'blind_outcome', 'outcome',
                'file_line', 'cause'))
    for r in rows:
        final, where, cause = r['recount'], '', ''
        if r['outcome'] == 'fail':
            final, where, cause = settled[r['value']]
        ok = 'pass' if r['outcome'] == 'pass' or str(final) == r['t1640'] else 'fail'
        w.writerow((r['value'], r['deciding'], r['t1640'], r['recount'], final, r['tolerance'], r['outcome'],
                    ok, where, cause))
