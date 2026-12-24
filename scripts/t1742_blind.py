"""Write blind.csv from a census json. usage: t1742_blind.py CENSUS_JSON OUT_CSV VARIANT"""
import csv
import json
import sys

LOGGED = [  # key, label, odd, other (percent), as printed in t153_before_ligature_fix.md
    ('alt', 'alternative reading', 7.2, 1.4), ('lig', 'ligature or odd glyph dropped', 5.5, 0.8),
    ('rare', 'rare glyph code', 1.3, 0.3), ('space', 'uncertain space next to it', 19.1, 13.1),
    ('it_diff', 'IT reads it differently', 13.4, 4.7), ('any', 'any flag', 58.5, 44.0)]
NOT_DECIDING = [('split', 'IT splits the line differently', 37.9, 33.6)]


def main():
    js, out, var = sys.argv[1:4]
    d = json.load(open(js))
    r = d[var]
    rows = [['row', 'logged', 'mine', 'tolerance', 'result', 'deciding']]
    rows.append(['words matched', 34271, d['words'], 'exact', 'pass' if d['words'] == 34271 else 'fail', 'yes'])
    rows.append(['odd threshold', '+1.53', '%+.2f' % r['thr'], 'exact to 2 decimals', 'pass' if '%+.2f' % r['thr'] == '+1.53' else 'fail', 'yes (after scorer is read)'])
    for dec, lst in (('yes', LOGGED), ('no', NOT_DECIDING)):
        for key, label, lo, lb in lst:
            a, na, b, nb = r[key]
            for side, logged, h, n in (('odd', lo, a, na), ('other', lb, b, nb)):
                mine = '%.1f' % (100.0 * h / n)
                rows.append(['%s (%s)' % (label, side), '%.1f' % logged, mine, 'rounds to printed', 'pass' if mine == '%.1f' % logged else 'fail', dec])
    with open(out, 'w', newline='') as f:
        csv.writer(f).writerows(rows)
    for x in rows:
        print(x)


main()
