"""T1744: judge my values against T1732's logged ones. Usage: t1744_blind.py DL OUT PAIRS TABLE"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1744_load as L  # noqa: E402
import t1744_tokens as T  # noqa: E402


def witness_counts(dl, pairs, table):
    gc = L.load_gc_table(table)
    tw = T.twin_maps(pairs)
    out = {}
    for f, g, hi, bang, locs in (('IT2a', None, '?', False, '@+'), ('ZL3b', None, '#', False, None),
                                 ('GC2a', gc, '?', True, None)):
        lines, _ = L.read_ivtff(os.path.join(dl, 'ivtff', f + '-n.txt'))
        n = tk = 0
        for p, num, l, t, x in lines:
            if not t.startswith('P') or (locs and l not in locs):
                continue
            w = L.words_of(x, 'keep', g, hi, bang)
            rd = [v for v in w if '?' not in v]
            if len(rd) < 4:
                continue
            n += 1
            tk += sum(1 for v in rd[1:-1] if v in tw)
        out[f] = (n, tk)
    return out


def pooled_tol(ct, nt, co, no, half):
    pbar = (ct + co + 1) / (nt + no + 2)
    se = math.sqrt(pbar * (1 - pbar) / nt)
    se2 = math.sqrt(pbar * (1 - pbar) / no)
    return 4 * math.sqrt(se * se + se2 * se2) + half


def main(dl, out, pairs, table):
    J = lambda n: json.load(open(os.path.join(out, n)))  # noqa: E731
    al, sc, se = J('alignment.json'), J('score.json'), J('null_se.json')
    ctl, cal, fc = J('control.json'), J('calibration.json'), J('forecast.json')
    wc = witness_counts(dl, pairs, table)
    rows = []

    def exact(rid, desc, target, mine, deciding='yes', digits=None):
        if digits is None:
            ok = mine == target
        else:
            ok = round(mine, digits) == target
        rows.append([rid, desc, target, mine if digits is None else round(mine, digits + 3), 'exact',
                     'pass' if ok else 'fail', deciding])

    def band(rid, desc, target, mine, tol, deciding='yes', kind='draw'):
        ok = abs(mine - target) <= tol
        rows.append([rid, desc, target, round(mine, 6), '%.6f' % tol, 'pass' if ok else 'fail',
                     deciding])

    exact('R1', 'IT2a paragraph lines', 3833, wc['IT2a'][0])
    exact('R2', 'ZL3b paragraph lines', 3897, wc['ZL3b'][0])
    exact('R3', 'GC2a paragraph lines (post hoc not deciding)', 3890, wc['GC2a'][0], 'no')
    exact('R4', 'IT2a twin tokens', 5987, wc['IT2a'][1])
    exact('R5', 'ZL3b twin tokens', 6129, wc['ZL3b'][1])
    exact('R6', 'GC2a twin tokens', 6489, wc['GC2a'][1])
    exact('R7', 'ZL3b tokens agreeing with IT2a', 5699, al['agree_ZL3b'])
    exact('R8', 'GC2a tokens agreeing with IT2a', 5685, al['agree_GC2a'])
    exact('R9', 'lines of different word count, ZL3b', 1115, al['diff_wc_ZL3b'])
    exact('R10', 'lines of different word count, GC2a', 1711, al['diff_wc_GC2a'])
    exact('R11', 'loci absent in witnesses (ZL3b + GC2a)', 0, al['absent_ZL3b'] + al['absent_GC2a'])
    exact('R12', 'consensus twin tokens', 5506, al['consensus'])
    exact('R13', 'disagree twin tokens', 481, al['disagree'])
    exact('R14', 'consensus on lines of equal word count', 2516, al['consensus_same_wc_lines'], 'no')
    exact('R15', 'consensus on other lines', 2990, al['consensus_other_lines'], 'no')
    exact('R16', 'consensus cells', 298, al['cells_consensus'])
    exact('R17', 'consensus pairs', 534, al['pairs_consensus'])
    exact('R18', 'all-token cells', 323, al['cells_all'])
    exact('R19', 'all-token pairs', 574, al['pairs_all'])
    exact('R20', 'consensus pairs e', 416, al['pairs_consensus_e'], 'no')
    exact('R21', 'consensus pairs i', 118, al['pairs_consensus_i'], 'no')
    exact('R22', 'consensus pairs Currier B', 533, al['pairs_consensus_B'], 'no')
    exact('R23', 'all-token pairs e', 440, al['pairs_all_e'], 'no')
    exact('R24', 'all-token pairs i', 134, al['pairs_all_i'], 'no')
    d = sc['deciding']
    exact('R25', 'mean product, consensus', .934, d['mean_product'], digits=3)
    exact('R26', 'mean product, all tokens', 1.042, sc['all_tokens']['mean_product'], digits=3)
    exact('R27', 'mean product e, consensus', .476, sc['consensus_e']['mean_product'], 'no', 3)
    exact('R28', 'mean product i, consensus', 2.549, sc['consensus_i']['mean_product'], 'no', 3)
    exact('R29', 'mean product e, all', .533, sc['all_e']['mean_product'], 'no', 3)
    exact('R30', 'mean product i, all', 2.714, sc['all_i']['mean_product'], 'no', 3)
    for rid, key, tgt, nm in (('R31', 'median', -.011, 'null median'), ('R32', 'q99', .228, 'null q99'),
                              ('R33', 'max', .487, 'null max')):
        sdv = se[key][1]
        mine = {'median': d['null_median'], 'q99': d['null_q99'], 'max': d['null_max']}[key]
        band(rid, nm + ' (consensus); SE %.4f' % sdv, tgt, mine, 4 * math.sqrt(2) * sdv + .0005)
    for rid, key, desc, dec in (('R34', 'deciding', 'p consensus', 'yes'),
                                ('R35', 'consensus_e', 'p e consensus', 'no'),
                                ('R36', 'consensus_i', 'p i consensus', 'no'),
                                ('R37', 'all_tokens', 'p all tokens', 'no')):
        h = sc[key]['hits']
        band(rid, desc, .0001, sc[key]['p'], pooled_tol(0, 10000, h, 10000, .00005), dec)
    for rid, desc, tgt, nt, obj, key, bar_ok in (
            ('R38', 'control copies with p<.01', 20, 20, ctl, 'p_below_.01', lambda c: c >= 18),
            ('R39', 'calibration copies with p<.01', 0, 20, cal, 'p_below_.01', lambda c: c <= 1),
            ('R40', 'forecast copies with p<.01', 1000, 1000, fc, 'p_below_.01', lambda c: c >= 970)):
        c = obj[key]
        n = obj['copies']
        tol = pooled_tol(tgt, nt, c, n, .5 / n)
        band(rid, desc, tgt / nt, c / n, tol)
        rows.append([rid + 'g', desc + ': own gate outcome', 'pass', 'pass' if bar_ok(c) else 'fail',
                     'bar', 'pass' if bar_ok(c) else 'fail', 'yes'])
    call = 'supported' if (d['p'] < .01) else ('refuted' if d['p'] > .05 else 'mixed')
    rows.append(['R41', 'call from my p', 'supported', call, 'exact',
                 'pass' if call == 'supported' else 'fail', 'yes'])
    with open(os.path.join(out, 'blind.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['row', 'quantity', 'target', 'mine', 'tolerance', 'result', 'deciding'])
        w.writerows(rows)
    bad = [r for r in rows if r[5] == 'fail' and r[6] == 'yes']
    print(len(rows), 'rows;', len(bad), 'deciding failures')
    for r in rows:
        if r[5] == 'fail':
            print(r)


if __name__ == '__main__':
    main(*sys.argv[1:5])
