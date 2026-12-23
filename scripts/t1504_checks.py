"""Compare T627's numbers with the recount. Usage: t1504_checks.py RESULTS_T1504 T627_CONTROLS OUT.csv"""
import csv, json, math, sys
from pathlib import Path


def se(p, q, n, m):
    if p in (0, 1) or q in (0, 1):
        x = (p * n + q * m + 1) / (n + m + 2)
        return math.sqrt(x * (1 - x) / n), math.sqrt(x * (1 - x) / m)
    return math.sqrt(p * (1 - p) / n), math.sqrt(q * (1 - q) / m)


def main(d, target, out):
    d = Path(d)
    T = json.load(open(target))
    runs = {k: json.load(open(d / f'{f}.json')) for k, f in
            (('judged', 'reviewed_committed_target'), ('own', 'reviewed_committed_own'),
             ('old', 'reviewed_old_target'), ('blind', 'recount_committed'))}
    rows = []

    def add(name, tv, get, kind, deciding, tol_arg=None):
        vals = {}
        for k, r in runs.items():
            try:
                vals[k] = get(r)
            except KeyError:
                vals[k] = None
        def judge(v):
            if v is None:
                return '', False
            if kind == 'exact':
                return 0, v == tv
            if kind == 'printed':
                return tol_arg, abs(v - tv) <= tol_arg
            if kind == 'count':
                n = tol_arg
                a, b = se(tv / n, v / n, n, n)
                tol = 4 * n * math.hypot(a, b) + .5
            else:  # mean: (half digit, sd name or SE_T)
                half, own_se, target_se = tol_arg
                e = own_se(runs['judged'])
                tol = 4 * math.hypot(target_se if target_se is not None else e, e) + half
            return round(tol, 4), abs(v - tv) <= tol
        tol, ok = judge(vals['judged'])
        rows.append([name, tv, vals['judged'], tol, 'yes' if deciding else 'no', 'pass' if ok else 'fail',
                     vals['own'], 'pass' if judge(vals['own'])[1] else 'fail', vals['old'], vals['blind']])

    for name, key, v in (('label tokens', 'label_tokens', 964), ('running-text tokens', 'pool', 32280),
                         ('running o-word tokens', 'running_o', 6862), ('label o-word tokens', 'label_o', 513),
                         ('label o one-off types', 'label_o_oneoffs', 323)):
        add(name, v, lambda r, key=key: r[key], 'exact', True)
    add('established share, running o-words (%)', 54.1, lambda r: round(100 * r['established_running_o'], 1), 'exact', True)
    add('recurring share, running o-words, T613 baseline (%)', 82, lambda r: round(100 * r['recurring_running_o_t613']),
        'printed', False, .5)
    se_of = lambda key: lambda r: r[key]['sd'] / math.sqrt(r[key]['n'])
    add('null one-off o-words per sample', 95.0, lambda r: r['null_oneoff_n']['mean'], 'mean', False,
        (.05, se_of('null_oneoff_n'), None))
    add('null one-off established share (%)', 33.2, lambda r: 100 * r['null_oneoff_share_pooled'], 'mean', False,
        (.05, lambda r: 100 * se_of('null_oneoff_share')(r), None))
    per = lambda k, f: [t[k][f] for t in T['power']['trials']]
    sd = lambda x: (sum((v - sum(x) / len(x)) ** 2 for v in x) / (len(x) - 1)) ** .5
    cells = {'0.30': T['power'], **{f"{c['share']:.2f}": c for c in T['sweep']}}
    for share, c in cells.items():
        pct = f'{float(share):.0%}'
        if 'detected' not in c:
            add(f'{pct} infeasible', True, lambda r, s=share: 'infeasible' in r['power'][s], 'exact', True)
            continue
        for k in ('tokens', 'oneoffs'):
            add(f'{pct} detected of 20, {k}', c['detected'][k], lambda r, s=share, k=k: r['power'][s]['detected'][k],
                'count', True, 20)
            est = lambda f, s=share, k=k: lambda r: r['power'][s][f][k]['sd'] / math.sqrt(20)
            add(f'{pct} mean difference, {k}', c['mean_diff'][k], lambda r, s=share, k=k: r['power'][s]['diff'][k]['mean'],
                'mean', False, (0, est('diff'), sd(per(k, 'diff')) / math.sqrt(20) if share == '0.30' else None))
            add(f'{pct} mean n, {k}', c['mean_n'][k], lambda r, s=share, k=k: r['power'][s]['count'][k]['mean'],
                'mean', False, (0, est('count'), sd(per(k, 'n')) / math.sqrt(20) if share == '0.30' else None))
    add('smallest share reaching 18 of 20 in both', T['smallest_share_18_of_20'], lambda r: r['smallest_share'], 'exact', True)
    for k in ('halves', 'oneoffs'):
        add(f'calibration {k}, p < .05 of 1,000', T[f'calibration_{k}']['hits'], lambda r, k=k: r[f'calibration_{k}'],
            'count', True, 1000)
        add(f'calibration {k} passes 2-8%', True, lambda r, k=k: 20 <= r[f'calibration_{k}'] <= 80, 'exact', True)
    add('calibration mean one-off o-words', T['calibration_oneoffs']['mean_oneoff_o_words'],
        lambda r: r['calibration_oneoff_n']['mean'], 'mean', False, (.0005, se_of('calibration_oneoff_n'), None))
    power_ok = lambda r: min(r['power']['0.30']['detected'].values()) >= 18
    add('power gate passes', False, power_ok, 'exact', True)
    add('call is control-failed, labels unscored', True, lambda r: not (
        power_ok(r) and 20 <= r['calibration_halves'] <= 80 and 20 <= r['calibration_oneoffs'] <= 80), 'exact', True)
    j = runs['judged']['trials30']
    fields = [(a[k][f], b[k][f]) for a, b in zip(j, T['power']['trials']) for k in b for f in b[k]]
    rows.append(['controls.json 30% trial fields equal', len(fields), sum(abs(a - b) < 1e-12 for a, b in fields), 0, 'no',
                 'pass' if all(abs(a - b) < 1e-12 for a, b in fields) else 'fail', '', '', '', ''])
    add('text: share of planted words with 2-3 glyphs, "about half" (%)', 50,
        lambda r: round(100 * r['power']['0.30']['short_remainder_share'], 1), 'printed', False, 10)
    add('text: share of natural o-words with 2-3 glyphs, "about half" (%)', 50,
        lambda r: round(100 * r['short_natural_o'], 1), 'printed', False, 10)
    add('text: planted remainder established about as often as natural, 54 (%)', 54,
        lambda r: round(100 * r['power']['0.30']['planted_established_share'], 1), 'printed', False, 5)
    with open(out, 'w', newline='') as h:
        w = csv.writer(h, lineterminator='\n')
        w.writerow('name,T627,recount,tolerance,deciding,pass,own_seeds,own_seeds_pass,braces_deleted,blind'.split(','))
        w.writerows(rows)
    dec = [r for r in rows if r[4] == 'yes']
    print('deciding', len(dec), 'pass', sum(r[5] == 'pass' for r in dec), 'own seeds pass', sum(r[7] == 'pass' for r in dec))
    print('all', len(rows), 'pass', sum(r[5] == 'pass' for r in rows))
    for r in rows:
        if r[5] == 'fail' or r[7] == 'fail':
            print('FAIL', r)


main(*sys.argv[1:])
