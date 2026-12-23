"""T960 exploratory: effect of each unstated parse step on the T941 headline numbers.
usage: t960_sens.py DL OUT"""
import sys, os, csv
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t960_recount as R

dl, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
base = dict(R.CONV['reviewed'])
variants = [
    ('reviewed convention', {}),
    ('keep fRos and any page name', dict(page_re=r'[^.>,]+')),
    ('P0 lines only', dict(locus_any_p=False)),
    ('do not split on commas', dict(tok_split='.')),
    ('<-> and <~> not separators', dict(gap='join')),
    ('second alternative in [a:b]', dict(alt='second')),
    ('no ch/sh glyph units', dict(chsh=False)),
]
rows = []
for name, ch in variants:
    conv = dict(base, **ch)
    R.CHSH = conv.get('chsh', True)
    lang, Z = R.read_file(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), conv)
    _, I = R.read_file(os.path.join(dl, 'ivtff', 'IT2a-n.txt'), conv)
    cov, sites = R.compare(Z, I, lang, conv)
    t = R.tally(sites)
    h = R.margin_hash(t['strata'])
    rows.append([name, cov['equal'], cov['eligible'], t['xb'], t['nb'], t['xp'], t['np'], f"{float(t['E']):.3f}",
                 f"{float(t['p']):.4f}", len(t['strata']), int(h == R.CLAIM['hash'])])
with open(os.path.join(out, 'sensitivity.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['variant', 'equal_lines', 'eligible', 'bench_mismatch', 'bench', 'plain_mismatch', 'plain', 'E', 'upper_p', 'strata', 'hash_matches'])
    w.writerows(rows)
for r in rows:
    print(*r, sep=' | ')
