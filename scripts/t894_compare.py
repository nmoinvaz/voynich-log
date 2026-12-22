"""T894: line-by-line comparison of the recount (results/t894/lines_firstany.csv, lines_fros_firstany.csv)
with results/t874/margins.csv, plus a check that comment-internal commas do not change the clean split.
usage: t894_compare.py RESULTS_DIR T874_MARGINS OUT_CSV"""
import csv, sys, os
rd, marg, out = sys.argv[1:4]
want = {}
for r in csv.DictReader(open(marg)):
    want[(r['reading'], r['page'], int(r['locus']))] = (int(r['interior']), int(r['ending_m']))
res = []
fa = {}
for r in csv.DictReader(open(os.path.join(rd, 'lines_firstany.csv'))):
    fa[(r['reading'], r['page'], int(r['number']))] = (r['file'], int(r['file_line']))
for tag, fn in (('firstany', 'lines_firstany.csv'), ('strict', 'lines_strict.csv'), ('fros_firstany', 'lines_fros_firstany.csv')):
    got = {}
    for r in csv.DictReader(open(os.path.join(rd, fn))):
        got[(r['reading'], r['page'], int(r['number']))] = (int(r['interior']), int(r['interior_m']), r['file'], int(r['file_line']))
    only_got = sorted(k for k in got if k not in want)
    only_want = sorted(k for k in want if k not in got)
    diff = sorted(k for k in got if k in want and got[k][:2] != want[k])
    print(tag, 'recount lines', len(got), 'T874 margin rows', len(want), 'only recount', len(only_got), 'only T874', len(only_want), 'value diffs', len(diff))
    for k in only_got:
        res.append((tag, 'only_in_recount', *k, got[k][2], got[k][3], got[k][0], got[k][1]))
    for k in only_want:
        res.append((tag, 'only_in_T874', *k, *fa.get(k, ('', '')), *want[k]))
    for k in diff:
        res.append((tag, 'value_differs', *k, got[k][2], got[k][3], got[k][0], got[k][1]))
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['variant', 'case', 'reading', 'page', 'number', 'file', 'file_line', 'interior', 'interior_m'])
    w.writerows(res)
