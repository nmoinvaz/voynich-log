"""T908: compare recount CSVs with results/t896/result.csv. usage: t908_compare.py T896_RESULT RES_DIR IVTFF_DIR"""
import sys, os, csv, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t908_recount as R
ref_path, res, ivt = sys.argv[1:4]
rd = lambda p: {(r['reading'], r['arm'], r['closer']): r for r in csv.DictReader(open(p))}
ref = rd(ref_path)
def cmp(mine, tag):
    out = []
    for key, r in ref.items():
        m = mine[key]
        dec = key[1] == 'primary'
        cnt = all(int(r[c]) == int(m[c]) for c in ('pairs_m', 'pairs_x', 'strata'))
        if r['d'] == '':
            out.append((tag, *key, dec, cnt, '', '', '', '', '', 'empty arm', cnt)); continue
        d4 = abs(float(r['d']) - float(m['d'])); s4 = abs(float(r['se']) - float(m['se']))
        d2 = f"{float(r['d']):.2f}" == f"{float(m['d']):.2f}"; s2 = f"{float(r['se']):.2f}" == f"{float(m['se']):.2f}"
        out.append((tag, *key, dec, cnt, f'{d4:.4f}', f'{s4:.4f}', d2, s2, '', '', cnt and d2 and s2))
    return out
rows = []
for tag, fn in (('code_convention', 'recount_final.csv'), ('page_groups', 'recount_pagegroups.csv'), ('pass1_char_units', 'recount_pass1.csv')):
    rows += cmp(rd(os.path.join(res, fn)), tag)
with open(os.path.join(res, 'checks.csv'), 'w') as f:
    w = csv.writer(f)
    w.writerow('convention,reading,arm,closer,decisive,counts_exact,abs_diff_d,abs_diff_se,d_2dp,se_2dp,_,note,pass'.split(','))
    w.writerows(rows)
# p-values (final, Monte Carlo): consistent within 3 binomial SE of 20,000 draws
fin = rd(os.path.join(res, 'recount_final.csv'))
pr = []
for key, r in ref.items():
    if r['d'] == '' or not fin[key]['p_high']: continue
    a, b = float(r['p_high']), float(fin[key]['p_high'])
    tol = 3 * math.sqrt(max(a * (1 - a), 1e-9) / 20000) + 1 / 20000
    pr.append((*key, a, b, abs(a - b) <= tol))
with open(os.path.join(res, 'p_checks.csv'), 'w') as f:
    w = csv.writer(f); w.writerow('reading,arm,closer,p_high_t896,p_high_t908_20000draws,within_3se'.split(',')); w.writerows(pr)
# gate m-pair counts and README verdict rule
R.OPT.update(units='compound', apos='unit', nolang='one')
extra = []
for rdg, fn, want in (('ZL3b', 'ZL3b-n.txt', 213), ('IT2a', 'IT2a-n.txt', 224)):
    pages, _ = R.load(os.path.join(ivt, fn)); pairs = R.build(pages)
    n = sum(1 for p in pairs if p['closer'] == 'm' and p['gap'] != 'd')
    extra.append((rdg, 'm pairs outside drawing gaps (gate.csv m_pairs)', n, want, n == want))
for rdg in ('ZL3b', 'IT2a'):
    lo = min(float(fin[(rdg, 'primary', x)]['d']) for x in 'rln'); xs = min('rln', key=lambda x: float(fin[(rdg, 'primary', x)]['d']))
    se = float(fin[(rdg, 'primary', xs)]['se'])
    extra.append((rdg, f'smallest d ({xs}) + 1.96 SE < .25 (refuted rule)', f'{lo + 1.96*se:.3f}', '<0.25', lo + 1.96 * se < .25))
with open(os.path.join(res, 'extra_checks.csv'), 'w') as f:
    w = csv.writer(f); w.writerow('reading,check,mine,expected,pass'.split(',')); w.writerows(extra)
for e in extra: print(e)
for tag in ('code_convention', 'page_groups', 'pass1_char_units'):
    sub = [r for r in rows if r[0] == tag]
    dec = [r for r in sub if r[4]]
    print(tag, 'all rows pass', sum(r[-1] is True for r in sub), '/', len(sub), '| decisive pass', sum(r[-1] is True for r in dec), '/', len(dec),
          '| max |dd|', max((float(r[6]) for r in sub if r[6] != ''), default=0), 'max |dse|', max((float(r[7]) for r in sub if r[7] != ''), default=0))
print('p within 3se', sum(p[-1] for p in pr), '/', len(pr))
for r in rows:
    if r[0] != 'code_convention' and r[4] and r[-1] is not True: print(r)
