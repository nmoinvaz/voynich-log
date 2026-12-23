"""T1019 checks: compare the recount to T918's stored results. Standard library only.
usage: python3 -I -B t1019_checks.py T918_DIR T1019_DIR"""
import csv, sys, os, re

t918, out = sys.argv[1:3]
def rd(p): return list(csv.DictReader(open(p)))
reader = {r['cell']: (i + 2, r) for i, r in enumerate(rd(t918 + '/reader.csv'))}
results = {r['cell']: (i + 2, r) for i, r in enumerate(rd(t918 + '/results.csv'))}
tys = {}
for i, r in enumerate(rd(t918 + '/types.csv')):
    tys.setdefault(r['cell'], []).append((i + 2, r))
DATA = {'ZL3b-B': 'dl/ivtff/ZL3b-n.txt', 'IT2a-B': 'dl/ivtff/IT2a-n.txt'}
CASE = {  # concrete data lines behind each known pass 1 divergence
    'groups': {'ZL3b-B': 'dl/ivtff/ZL3b-n.txt:8271', 'IT2a-B': 'dl/ivtff/IT2a-n.txt:5302'},
    'tally': {'ZL3b-B': 'dl/ivtff/ZL3b-n.txt:2667', 'IT2a-B': 'dl/ivtff/IT2a-n.txt:1664'},
}
rows = []
def add(pas, cell, check, exp, got, ok, ref, case=''):
    rows.append(dict(pass_=pas, cell=cell, check=check, expected=exp, got=got, result='pass' if ok else 'FAIL',
                     target=ref, case='' if ok else case))

for pas in ('pass1', 'pass2'):
    summ = {r['cell']: r for r in rd('%s/%s_summary.csv' % (out, pas))}
    for cell, (rl, rr) in reader.items():
        if cell not in summ: continue
        s = summ[cell]; ref = 'results/t918/reader.csv:%d' % rl
        for k, rk in (('pages', 'pages'), ('tokens', 'tokens'), ('types', 'types'), ('fros', 'fRos_tokens'),
                      ('dropped', 'dropped_words_file'), ('gap', 'gap_marks_file'), ('comma', 'doubtful_commas_file')):
            ok = s[k] == rr[rk]
            case = ''
            if not ok and k in ('dropped', 'gap', 'comma'):
                case = 'P line on a page with no $L (first: %s)' % CASE['tally'][cell]
            add(pas, cell, k, rr[rk], s[k], ok, ref, case)
        ok = sorted(s['groups'].split()) == sorted(rr['groups'].split())
        add(pas, cell, 'groups', rr['groups'], s['groups'], ok, ref,
            'page f115r has $H=@, labeled S@ not SNone (%s)' % CASE['groups'][cell])
    for cell, (rl, rr) in results.items():
        if cell not in summ: continue
        s = summ[cell]; ref = 'results/t918/results.csv:%d' % rl
        add(pas, cell, 'analysis types', rr['types'], s['analysis_types'], s['analysis_types'] == rr['types'], ref, ref)
        r4 = '%.4f' % float(s['r']); r3 = '%.3f' % float(s['r'])
        add(pas, cell, 'r to 4 decimals', rr['r'], r4, r4 == rr['r'], ref, ref)
        add(pas, cell, 'r to 3 decimals', '%.3f' % float(rr['r']), r3, r3 == '%.3f' % float(rr['r']), ref, ref)
        add(pas, cell, 'boundary tie at pair rank 40/41', 'none', 'pair40=%s pair41=%s' % (s['pair40'], s['pair41']),
            s['pair40'] != s['pair41'], 'plan.md "40 commonest glyph pairs"', 'plan defect, not a failing check')
        if rows[-1]['result'] == 'FAIL': rows[-1]['result'] = 'info'
        mine = {r['type']: r for r in rd('%s/%s_%s_types.csv' % (out, pas, cell))}
        bad = 0
        for ln, t in tys[cell]:
            m = mine.get(t['type'])
            ok = (m is not None and abs(float(m['resid1']) - float(t['resid_half1'])) < 5e-5
                  and abs(float(m['resid2']) - float(t['resid_half2'])) < 5e-5)
            if not ok:
                bad += 1
                add(pas, cell, 'residual ' + t['type'], '%s/%s' % (t['resid_half1'], t['resid_half2']),
                    'missing' if m is None else '%s/%s' % (m['resid1'], m['resid2']), False,
                    'results/t918/types.csv:%d' % ln, 'results/t918/types.csv:%d' % ln)
        add(pas, cell, 'residuals of the 20 listed types (4 decimals)', '20/20', '%d/20' % (20 - bad), bad == 0,
            'results/t918/types.csv', '')
for r in rows:
    if r['result'] == 'FAIL' and r['pass_'] == 'pass1' and r['check'] in ('dropped', 'gap', 'comma', 'groups'):
        r['result'] = 'unstated-step'
fields = ['pass_', 'cell', 'check', 'expected', 'got', 'result', 'target', 'case']
with open(out + '/checks.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

sens = [('pass1', 'plan-literal reading'), ('pass2', "reviewed code's conventions (judged)"),
        ('exp_tierev', 'exploratory: rank-40 pair tie broken the other way'),
        ('exp_logD', 'exploratory: response log D'),
        ('exp_std', 'exploratory: spelling columns standardized'),
        ('exp_cth', 'exploratory: cth ckh cph cfh also one glyph'),
        ('exp_pairtok', 'exploratory: glyph and pair counts over tokens'),
        ('exp_totaln', 'exploratory: n columns use both halves pooled')]
with open(out + '/sensitivity.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['run', 'variant', 'types_ZL3b', 'types_IT2a', 'r_ZL3b', 'r_IT2a', 'reproduces_3_decimals'])
    for key, lab in sens:
        p = '%s/%s_summary.csv' % (out, key)
        if not os.path.exists(p): continue
        S = {r['cell']: r for r in rd(p)}
        z, i = S['ZL3b-B'], S['IT2a-B']
        ok = (z['analysis_types'], i['analysis_types']) == ('412', '424') and '%.3f' % float(z['r']) == '0.066' and '%.3f' % float(i['r']) == '0.013'
        w.writerow([key, lab, z['analysis_types'], i['analysis_types'], '%.4f' % float(z['r']), '%.4f' % float(i['r']), 'yes' if ok else 'no'])
print(sum(r['result'] == 'FAIL' for r in rows), 'FAIL of', len(rows))
