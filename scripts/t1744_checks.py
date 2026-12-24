"""T1744: checks.csv from blind.csv. Usage: t1744_checks.py OUT"""
import csv
import os
import sys

out = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(out, 'blind.csv'))))
where = {'R3': 'scripts/t1744_blind.py:63 (GC2a paragraph lines: 3,892 here, 3,890 logged; twin tokens agree)'}
with open(os.path.join(out, 'checks.csv'), 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['row', 'quantity', 'target', 'mine', 'tolerance', 'result', 'deciding', 'failing_case'])
    for r in rows:
        w.writerow([r['row'], r['quantity'], r['target'], r['mine'], r['tolerance'], r['result'],
                    r['deciding'], where.get(r['row'], '') if r['result'] == 'fail' else ''])
