"""Compare reviewed-convention recount with the logged reports. usage: t1742_checks.py RUN_DIR OUT_CSV"""
import csv
import json
import os
import re
import sys

# logged: (odd %, other %) from t153_before_ligature_fix.md ('del') and t153.md ('keep')
LOG = {
    'del': dict(file='results/t153_before_ligature_fix.md', words=34271, cut='+1.53',
                alt=(7.2, 1.4), lig=(5.5, 0.8), rare=(1.3, 0.3), space=(19.1, 13.1), it_diff=(13.4, 4.7),
                split=(37.9, 33.6), any=(58.5, 44.0)),
    'keep': dict(file='results/t153.md', words=34190, cut='+1.54',
                 alt=(7.3, 1.4), lig=(7.3, 0.5), rare=(1.0, 0.2), space=(19.1, 13.1), it_diff=(11.4, 4.3),
                 split=(39.3, 34.6), any=(60.2, 44.7)),
}
P2 = {'del': ['834|6.0%|5.0%|8.4%|10.5%|0.11', '44|11.4%|5.3%|81.8%|23.1%|0.085', '15|13.3%|5.0%|93.3%|29.1%|0.18', '59|11.9%|5.0%|78.0%|21.7%|0.028'],
      'keep': ['834|6.0%|5.0%|8.4%|10.5%|0.11', '44|11.4%|5.5%|81.8%|22.9%|0.096', '14|14.3%|5.1%|92.9%|28.9%|0.16', '58|12.1%|5.0%|77.6%|21.5%|0.025']}
DECIDING = {'del': True, 'keep': False}


def main():
    run, out = sys.argv[1:3]
    rows = [['loader', 'row', 'logged', 'mine', 'result', 'deciding', 'source']]
    for lig in ('del', 'keep'):
        d = json.load(open(os.path.join(run, '%s_bound.json' % lig)))
        L = LOG[lig]
        dec = 'yes' if DECIDING[lig] else 'no (committed loader, beside)'
        rows.append([lig, 'words matched', L['words'], d['words'], 'pass' if d['words'] == L['words'] else 'fail', dec, L['file']])
        c = '%+.2f' % d['cut']
        rows.append([lig, 'odd threshold', L['cut'], c, 'pass' if c == L['cut'] else 'fail', dec, L['file']])
        for k in ('alt', 'lig', 'rare', 'space', 'it_diff', 'any', 'split'):
            a, na, b, nb = d[k]
            for side, lg, h, n in (('odd', L[k][0], a, na), ('other', L[k][1], b, nb)):
                m = '%.1f' % (100.0 * h / n)
                rows.append([lig, '%s (%s) %d/%d' % (k, side, h, n), '%.1f' % lg, m, 'pass' if m == '%.1f' % lg else 'fail',
                             dec if k != 'split' else 'no (not named in task row)', L['file']])
        txt = open(os.path.join(run, 'part2_%s.md' % lig)).read()
        got = [re.sub(r'\s+', '', x) for x in re.findall(r'^\| [^|]*\|(.*)\|$', txt, re.M)]
        got = [x.strip('|') for x in got if re.match(r'^[0-9,]', x.strip('|'))]
        got = [g.replace(',', '') for g in got]
        for want, g, nm in zip(P2[lig], got, ('Dioscorides control', 'Herbal A', 'Herbal B', 'Herbal all')):
            rows.append([lig, 'part2 ' + nm, want, g, 'pass' if want == g else 'fail', 'no (exploratory)', L['file']])
        rows.append([lig, 'part2 gate outcome', 'control FAILS: abstain', 'control FAILS: abstain' if 'FAILS' in txt else 'passes',
                     'pass' if 'FAILS' in txt else 'fail', 'gate', L['file']])
    with open(out, 'w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(rows)
    bad = [r for r in rows[1:] if r[4] == 'fail']
    print(len(rows) - 1, 'rows', len(bad), 'fail')
    for r in bad:
        print(r)


main()
