#!/usr/bin/env python3
"""Compare the recount with T1652's README, row by row, under the tolerances in results/t1658/plan.md.

Usage: t1658_compare.py RUN_DIR BLIND_JSON
"""
import csv, json, math, os, subprocess, sys

REF, README, PLAN = '0e8157d4', 'results/t1652/README.md', 'results/t1652/plan.md'
OWN = {'adopted': 'results/t1658/recount.json', 'blind': 'results/t1658/blind/recount.json'}
N = 10000


def four_se(hits_t, n_t, hits_o, n_o, half):
    pt, po = hits_t / n_t, hits_o / n_o
    if {hits_t, hits_o} & {0, n_t, n_o} or min(pt, po) <= 1 / (min(n_t, n_o) + 1):
        pt = po = (hits_t + hits_o + 1) / (n_t + n_o + 2)
    return 4 * math.sqrt(pt * (1 - pt) / n_t + po * (1 - po) / n_o) + half


def line_of(lines, path):
    """1-based line of the value at this key path in an indented, key-sorted JSON dump."""
    step = len(lines[1]) - len(lines[1].lstrip())
    i = 0
    for depth, key in enumerate(path, 1):
        if isinstance(key, int):
            i += key + 1
            continue
        head = ' ' * (step * depth) + json.dumps(key) + ':'
        while not lines[i].startswith(head):
            i += 1
    return i + 1


def lines_of(ref, path):
    return subprocess.run(['git', 'show', f'{ref}:{path}'], capture_output=True, check=True,
                          encoding='utf-8').stdout.splitlines()


def main():
    run_dir, blind_json = sys.argv[1], sys.argv[2]
    text = {README: lines_of(REF, README), PLAN: lines_of(REF, PLAN)}

    def at(anchor, doc=README):
        found = [i for i, line in enumerate(text[doc], 1) if anchor in line]
        assert found, anchor
        return f'{doc}:{found[0]}'

    rows = []

    json_lines = {}

    def own_at(conv, path):
        return f'{OWN[conv]}:{line_of(json_lines[conv], path)}'

    def exact(conv, row, deciding, name, target, own, anchor, path, doc=README):
        rows.append([conv, row, deciding, name, target, own, 'exact', 'yes' if own == target else 'NO',
                     at(anchor, doc), own_at(conv, path)])

    def drawn(conv, row, deciding, name, target, own, diff, tol, anchor, path):
        rows.append([conv, row, deciding, name, target, own, f'{tol:.6g}', 'yes' if diff <= tol else 'NO',
                     at(anchor), own_at(conv, path)])

    for conv, path in (('adopted', os.path.join(run_dir, 'recount.json')), ('blind', blind_json)):
        with open(path, encoding='utf-8') as fh:
            json_lines[conv] = fh.read().splitlines()
        r = json.loads('\n'.join(json_lines[conv]))
        a, main_row = r['all'], '| IT2a (deciding) |'
        d = 'yes' if conv == 'adopted' else 'no'
        exact(conv, 'D1', d, 'IT2a twin pairs', 18, r['pairs'], '18 pairs in IT2a', ['pairs'], PLAN)
        exact(conv, 'D2', d, 'IT2a tokens sh', 1799, a['sh'], main_row, ['all', 'sh'])
        exact(conv, 'D2', d, 'IT2a tokens ch', 2555, a['ch'], main_row, ['all', 'ch'])
        exact(conv, 'D3', d, 'IT2a q after sh', 626, a['q_sh'], main_row, ['all', 'q_sh'])
        exact(conv, 'D3', d, 'IT2a q after ch', 527, a['q_ch'], main_row, ['all', 'q_ch'])
        exact(conv, 'D4', d, 'IT2a unstratified', '+14.17', f"{a['unstrat']:+.2f}", main_row, ['all', 'unstrat'])
        exact(conv, 'D4', d, 'IT2a stratified', '+14.12', f"{a['strat']:+.2f}", main_row, ['all', 'strat'])
        exact(conv, 'D5', d, 'IT2a share', '0.997', f"{a['share']:.3f}", main_row, ['all', 'share'])
        tol = four_se(0, N, a['hits'], a['perms'], .00005)
        drawn(conv, 'D6', d, 'IT2a p', '.0001', f"{a['p']:.4f}", abs(a['p'] - .0001), tol, main_row, ['all', 'p'])
        passed = r['planted_pass']
        tol = four_se(20, 20, passed, 20, .025)
        drawn(conv, 'D7', d, 'IT2a planted copies passing of 20', 20, passed, abs(passed - 20) / 20, tol,
              '| IT2a | .963 |', ['planted_pass'])
        exact(conv, 'D8', d, 'IT2a forecast share', '0.963', f"{r['forecast']['share']:.3f}",
              '| IT2a | .963 |', ['forecast', 'share'])
        for lang, row, sh, ch, gap, unstrat, share, mean, anchor in (
                ('A', 'D9', 551, 925, '+8.97', '+8.95', '1.002', 2.02, '| IT2a | A |'),
                ('B', 'D10', 1224, 1604, '+14.64', '+14.79', '0.990', 3.35, '| IT2a | B |')):
            v = r['lang'][lang]
            exact(conv, row, d, f'IT2a {lang} tokens sh', sh, v['sh'], anchor, ['lang', lang, 'sh'])
            exact(conv, row, d, f'IT2a {lang} tokens ch', ch, v['ch'], anchor, ['lang', lang, 'ch'])
            exact(conv, row, d, f'IT2a {lang} stratified', gap, f"{v['strat']:+.2f}", anchor, ['lang', lang, 'strat'])
            exact(conv, '-', 'no', f'IT2a {lang} unstratified', unstrat, f"{v['unstrat']:+.2f}", anchor,
                  ['lang', lang, 'unstrat'])
            exact(conv, '-', 'no', f'IT2a {lang} share', share, f"{v['share']:.3f}", anchor, ['lang', lang, 'share'])
            diff = abs(v['null_mean_drawn'] - mean)
            tol = 4 * math.sqrt(2 / N) * v['null_sd_exact'] + .005
            drawn(conv, '-', 'no', f'IT2a {lang} null mean', mean, f"{v['null_mean_drawn']:+.2f}", diff, tol,
                  anchor, ['lang', lang, 'null_mean_drawn'])
            tol = four_se(0, N, v['hits'], v['perms'], .00005)
            drawn(conv, '-', 'no', f'IT2a {lang} p', '.0001', f"{v['p']:.4f}", abs(v['p'] - .0001), tol, anchor,
                  ['lang', lang, 'p'])
        call = ('control-failed' if passed < 18 else
                'refuted' if a['p'] > .05 or a['strat'] < a['unstrat'] / 4 else
                'supported' if a['p'] < .01 and a['strat'] >= a['unstrat'] / 2 else 'mixed')
        exact(conv, 'D11', d, "call under T1652's verdict table", 'supported', call, 'Verdict: supported', ['all', 'p'])
        tol = 4 * math.sqrt(2 / N) * a['null_sd_exact'] + .005
        drawn(conv, '-', 'no', 'IT2a null mean', 3.77, f"{a['null_mean_drawn']:+.2f}",
              abs(a['null_mean_drawn'] - 3.77), tol, main_row, ['all', 'null_mean_drawn'])
        if conv == 'blind':
            continue
        f, flat = r['forecast'], r['flat']
        exact(conv, '-', 'no', 'IT2a planted gap', '5.36', f"{f['added_gap']:.2f}", '| IT2a | 5.36 points |',
              ['forecast', 'added_gap'], PLAN)
        exact(conv, '-', 'no', 'IT2a needed gap', '3.01', f"{f['needed_gap']:.2f}", '| IT2a | 5.36 points |',
              ['forecast', 'needed_gap'], PLAN)
        exact(conv, '-', 'no', 'IT2a strata with a positive gap, of 10', 10, a['positive'], '10 strata that hold',
              ['all', 'positive'])
        gaps = [c['strat'] for c in r['planted']]
        mean = sum(gaps) / len(gaps)
        var = sum((x - mean) ** 2 for x in gaps) / (len(gaps) - 1)
        tol = 4 * math.sqrt(2 * var / len(gaps)) + .005
        drawn(conv, '-', 'no', 'IT2a planted copies mean gap', 9.63, f'{mean:+.2f}', abs(mean - 9.63), tol,
              'averages +9.63', ['planted_mean_gap'])
        for name, rd, pre, strat_t, unstrat_t, share_t, anchors in (
                ('IT2a', r, [], 10.35, 11.54, '0.897', ('+10.35 stratified', '+11.54 unstratified', 'share 0.897')),
                ('GC2a', r['gc2a'], ['gc2a'], 9.88, 10.79, '0.915', ('+9.88', '+10.79', '.915'))):
            u = rd['flat']['strat'] - rd['flat']['null_mean_drawn']
            st = rd['all']['strat'] - rd['all']['null_mean_drawn']
            for what, t, own, block, anchor in (('stratified', strat_t, st, 'all', anchors[0]),
                                                ('unstratified', unstrat_t, u, 'flat', anchors[1])):
                tol = 4 * math.sqrt(2 / N) * rd[block]['null_sd_exact'] + .005
                drawn(conv, '-', 'no', f'{name} corrected {what}', t, f'{own:+.2f}', abs(own - t), tol, anchor,
                      pre + [block, 'null_mean_drawn'])
            exact(conv, '-', 'no', f'{name} corrected share', share_t, f'{st / u:.3f}', anchors[2],
                  pre + ['all', 'null_mean_drawn'])
        for b, (word, nxt) in enumerate(zip(('+16.01', '+9.78', '+15.49', '+13.91', '+16.99'),
                                            ('+8.00', '+16.17', '+11.10', '+14.92', '+15.54')), 1):
            anchor = f'| {b} (leftmost) |' if b == 1 else f'| {b} | {word}'
            exact(conv, '-', 'no', f'IT2a gap, word fifth {b}', word, f"{r['by_bin']['bin'][b - 1]:+.2f}", anchor,
                  ['by_bin', 'bin', b - 1])
            exact(conv, '-', 'no', f'IT2a gap, next-word fifth {b}', nxt, f"{r['by_bin']['nbin'][b - 1]:+.2f}",
                  anchor, ['by_bin', 'nbin', b - 1])
        g, gmain = r['gc2a'], '| GC2a (exploratory) |'
        ga = g['all']
        for name, t, own, key in (('tokens sh', 1877, ga['sh'], 'sh'), ('tokens ch', 2874, ga['ch'], 'ch'),
                                  ('q after sh', 641, ga['q_sh'], 'q_sh'), ('q after ch', 574, ga['q_ch'], 'q_ch'),
                                  ('unstratified', '+14.18', f"{ga['unstrat']:+.2f}", 'unstrat'),
                                  ('stratified', '+14.18', f"{ga['strat']:+.2f}", 'strat'),
                                  ('share', '1.000', f"{ga['share']:.3f}", 'share')):
            exact(conv, '-', 'no', f'GC2a {name}', t, own, gmain, ['gc2a', 'all', key])
        exact(conv, '-', 'no', 'GC2a twin pairs', 19, g['pairs'], '19 in GC2a', ['gc2a', 'pairs'], PLAN)
        drawn(conv, '-', 'no', 'GC2a p', '.0001', f"{ga['p']:.4f}", abs(ga['p'] - .0001),
              four_se(0, N, ga['hits'], ga['perms'], .00005), gmain, ['gc2a', 'all', 'p'])
        drawn(conv, '-', 'no', 'GC2a null mean', 4.31, f"{ga['null_mean_drawn']:+.2f}",
              abs(ga['null_mean_drawn'] - 4.31), 4 * math.sqrt(2 / N) * ga['null_sd_exact'] + .005, gmain,
              ['gc2a', 'all', 'null_mean_drawn'])
        exact(conv, '-', 'no', 'GC2a forecast share', '0.978', f"{g['forecast']['share']:.3f}", '| GC2a | .978 |',
              ['gc2a', 'forecast', 'share'])
        drawn(conv, '-', 'no', 'GC2a planted copies passing of 20', 19, g['planted_pass'],
              abs(g['planted_pass'] - 19) / 20, four_se(19, 20, g['planted_pass'], 20, .025), '| GC2a | .978 |',
              ['gc2a', 'planted_pass'])
        for lang, sh, ch, unstrat, strat, anchor in (('A', 543, 1009, '+9.14', '+9.28', '| GC2a | A |'),
                                                     ('B', 1308, 1840, '+14.52', '+14.50', '| GC2a | B |')):
            v = g['lang'][lang]
            for name, t, own, key in (('tokens sh', sh, v['sh'], 'sh'), ('tokens ch', ch, v['ch'], 'ch'),
                                      ('unstratified', unstrat, f"{v['unstrat']:+.2f}", 'unstrat'),
                                      ('stratified', strat, f"{v['strat']:+.2f}", 'strat')):
                exact(conv, '-', 'no', f'GC2a {lang} {name}', t, own, anchor, ['gc2a', 'lang', lang, key])

    with open(os.path.join(run_dir, 'checks.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['conventions', 'row', 'deciding', 'quantity', 'target', 'own', 'tolerance', 'match',
                    'target_at', 'own_at'])
        w.writerows(rows)
    for conv in ('adopted', 'blind'):
        mine = [x for x in rows if x[0] == conv]
        print(conv, len(mine), 'rows,', sum(x[7] == 'NO' for x in mine), 'fail')
        for x in mine:
            if x[7] == 'NO':
                print('  ', x[1], x[3], x[4], x[5], x[8])


if __name__ == '__main__':
    main()
