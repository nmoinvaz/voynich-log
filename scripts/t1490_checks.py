"""T1490: tolerance checks, unstated-step ablations and stand-in controls for the T304 recount.

Standard library only. Usage: t1490_checks.py DATA_DIR OUT_DIR
Writes OUT_DIR/summary.txt and OUT_DIR/checks.csv (no timestamps, so two runs are byte-identical).
"""
import csv
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1490_recount as r  # noqa: E402

REVIEWED = 't304_parallel.py'
BASE = dict(loader='B', merge='yes', wf='az', lines='words', start='pct', tilde='drop',
            topties='insertion', sheetF='yes', far='sample', dir='first', ciseed='11', draws='2000')
TARGET = {
    'A+B': dict(sheets=48, tokens=6049, near=.3269, far=.3235, diff=.0034, lo=-.0077, hi=.0127),
    'A': dict(sheets=28, tokens=1146, near=.3173, far=.3159, diff=.0013, lo=-.0109, hi=.0123),
    'B': dict(sheets=20, tokens=4903, near=.3292, far=.3251, diff=.0040, lo=-.0084, hi=.0151),
}
TASK_ROW = {'A+B': (.003, -.008, .013), 'A': (.001, None, None), 'B': (.004, None, None)}
FILLER = dict(units=60, tokens=13799, near=.3227, far=.3217, diff=.0010, lo=-.0078, hi=.0088)
PLANTED = dict(units=60, tokens=14529, near=.1966, far=.3093, diff=-.1128, lo=-.1193, hi=-.1060)
LINE = {'sheets': 'sheet loop t304_parallel.py:103-111', 'tokens': 'pair_sum t304_parallel.py:63-66',
        'near': 'score t304_parallel.py:74-79', 'far': 'far sample t304_parallel.py:114',
        'diff': 'score t304_parallel.py:74-79', 'lo': 'score t304_parallel.py:77-79',
        'hi': 'score t304_parallel.py:77-79'}


def prepare(path, opt):
    pages, order = r.load(path, opt['loader'], opt)
    use, data, top = r.build(pages, order, opt)
    return pages, use, data


def stats(pages, use, data, opt, seeds):
    reps = int(opt['draws'])
    base = int(opt['ciseed'])
    V = {L: r.group_rev(use, data, pages, L, opt) for L in 'AB'}
    out = {}
    for name, (near, far) in (('A+B', (V['A'][0] + V['B'][0], V['A'][1] + V['B'][1])), ('A', V['A']), ('B', V['B'])):
        los, his = [], []
        for k in range(seeds):
            o, lo, hi, nm, fm, nt = r.score_rev(near, far, base + k, reps)
            los.append(lo)
            his.append(hi)
            if k == 0:
                out[name] = dict(sheets=len(near), tokens=nt, near=nm, far=fm, diff=o, far_units=len(far))
        out[name]['lo'] = los[0]
        out[name]['hi'] = his[0]
        out[name]['los'] = los
        out[name]['his'] = his
    return out


def f4(x):
    return '%+.4f' % x


def standin(pages, use, data, opt):
    """Own controls on the real pages: heights shuffled within each page, and heights of tokens
    matched on the previous page of the sheet pulled to the match plus noise sd 0.1."""
    rng = random.Random(1490)
    null = {}
    for p in use:
        toks = [(w, h) for w, hs in sorted(data[p].items()) for h in hs]
        hs = [h for _, h in toks]
        rng.shuffle(hs)
        d = {}
        for (w, _), h in zip(toks, hs):
            d.setdefault(w, []).append(h)
        null[p] = d
    sheets = {}
    for p in use:
        if pages[p]['b'] is not None:
            sheets.setdefault((pages[p]['q'], pages[p]['b'], pages[p]['lang']), []).append(p)
    planted = {p: {w: list(hs) for w, hs in data[p].items()} for p in use}
    for ks in sheets.values():
        for j in range(1, len(ks)):
            a, b = ks[j - 1], ks[j]
            nd = {}
            for w, hs in sorted(data[b].items()):
                src = data[a].get(w)
                nd[w] = [min(0.999, max(0.001, rng.choice(src) + rng.gauss(0, 0.1))) if src else h for h in hs]
            planted[b] = nd
    return null, planted


def main():
    data_dir, out_dir = sys.argv[1], sys.argv[2]
    path = data_dir.rstrip('/') + '/ivtff/ZL3b-n.txt'
    os.makedirs(out_dir, exist_ok=True)
    log = []
    rows = []

    def add(group, row, deciding, target, own, tol, result, where):
        rows.append([group, row, deciding, target, own, tol, result, where])

    # reviewed-convention recount, 20 bootstrap seeds for the endpoint SE
    pages, use, data = prepare(path, BASE)
    S = stats(pages, use, data, BASE, 20)
    log.append('## recount under the reviewed code conventions, loader B (braces keep letters), seed 11 plus 19 more')
    for name in ('A+B', 'A', 'B'):
        s = S[name]
        log.append('%s sheets=%d tokens=%d near=%.6f far=%.6f diff=%s ci=%s..%s far_units=%d' % (
            name, s['sheets'], s['tokens'], s['near'], s['far'], f4(s['diff']), f4(s['lo']), f4(s['hi']), s['far_units']))
        sd_lo = statistics.stdev(S[name]['los'])
        sd_hi = statistics.stdev(S[name]['his'])
        log.append('%s endpoint SE over 20 seeds: lo %.5f hi %.5f; seed means lo %s hi %s' % (
            name, sd_lo, sd_hi, f4(statistics.mean(S[name]['los'])), f4(statistics.mean(S[name]['his']))))
        t = TARGET[name]
        dec = 'yes'
        for key in ('sheets', 'tokens'):
            ok = s[key] == t[key]
            add('voynich ' + name, key, dec, t[key], s[key], 'exact', 'PASS' if ok else 'FAIL', LINE[key])
        for key in ('near', 'far', 'diff'):
            own = round(s[key], 4)
            ok = abs(own - t[key]) < 1e-9
            add('voynich ' + name, key, dec, '%.4f' % t[key], '%.6f' % s[key], 'last printed digit', 'PASS' if ok else 'FAIL', LINE[key])
        for key, sd in (('lo', sd_lo), ('hi', sd_hi)):
            se_t = sd * math.sqrt(2000 / 2000)
            tol = 4 * math.sqrt(se_t ** 2 + sd ** 2) + 0.00005
            gap = abs(s[key] - t[key])
            dec2 = 'yes' if name == 'A+B' else 'no'
            add('voynich ' + name, 'ci_' + key, dec2, '%.4f' % t[key], '%.6f' % s[key], '%.5f' % tol,
                'PASS' if gap <= tol else 'FAIL', LINE[key])
            add('voynich ' + name, 'ci_%s_printed_digits' % key, 'no', '%.4f' % t[key], '%.6f' % s[key],
                'same seed 11 stream', 'PASS' if abs(round(s[key], 4) - t[key]) < 1e-9 else 'FAIL', LINE[key])
        d3, lo3, hi3 = TASK_ROW[name]
        ok = abs(round(s['diff'], 3) - d3) < 1e-9 and (lo3 is None or (abs(round(s['lo'], 3) - lo3) < 1e-9 and abs(round(s['hi'], 3) - hi3) < 1e-9))
        add('task row', name + ' to 3 places', 'no', d3 if lo3 is None else '%s (%s to %s)' % (d3, lo3, hi3),
            round(s['diff'], 3) if lo3 is None else '%s (%s to %s)' % (round(s['diff'], 3), round(s['lo'], 3), round(s['hi'], 3)),
            'last printed digit', 'PASS' if ok else 'FAIL', 'tasks.csv T305, findings.csv F306')
    ab = S['A+B']
    call = 'supported' if ab['hi'] < 0 else 'reversed' if ab['lo'] > 0 else 'not supported'
    add('call', 'Voynich A+B call', 'yes', 'not supported', call, 'rule', 'PASS' if call == 'not supported' else 'FAIL', 'main t304_parallel.py:131')
    se_hi = statistics.stdev(S['A+B']['his'])
    seeds_incl = sum(1 for k in range(20) if S['A+B']['los'][k] <= 0 <= S['A+B']['his'][k])
    log.append('A+B CI includes 0 in %d of 20 seeds' % seeds_incl)
    add('call', 'A+B CI includes 0 over 20 seeds', 'no', '20/20', '%d/20' % seeds_incl, 'count', 'PASS' if seeds_incl == 20 else 'FAIL', 'main t304_parallel.py:131')

    # printed control rows
    log.append('## controls, taken as printed (the reports do not define the scribe text)')
    for name, c in (('FILLER', FILLER), ('PLANTED', PLANTED)):
        d = round(c['near'] - c['far'], 4)
        ok = abs(d - c['diff']) <= 0.00011
        add('control ' + name, 'printed near - far vs printed diff', 'no', '%.4f' % c['diff'], '%.4f' % d, 'rounding 0.0001', 'PASS' if ok else 'FAIL', 'main t304_parallel.py:127')
        inside = c['lo'] <= c['diff'] <= c['hi']
        add('control ' + name, 'diff inside its printed CI', 'no', 'yes', 'yes' if inside else 'no', 'printed', 'PASS' if inside else 'FAIL', 'main t304_parallel.py:127')
        sd_boot = (c['hi'] - c['lo']) / 3.92
        se_end = 0.0598 * sd_boot
        log.append('%s CI %s..%s, bootstrap sd about %.5f, endpoint SE about %.5f' % (name, f4(c['lo']), f4(c['hi']), sd_boot, se_end))
    se = 0.0598 * (FILLER['hi'] - FILLER['lo']) / 3.92
    gap = min(abs(FILLER['lo']), abs(FILLER['hi']))
    add('control FILLER', 'gate: CI includes 0 (margin in SE of an endpoint)', 'yes', 'includes 0', 'includes 0, margin %.0f SE' % (gap / se),
        '4 SE', 'PASS' if FILLER['lo'] <= 0 <= FILLER['hi'] and gap > 4 * se else 'FAIL', 'main t304_parallel.py:129')
    se = 0.0598 * (PLANTED['hi'] - PLANTED['lo']) / 3.92
    add('control PLANTED', 'gate: CI upper end below 0 (margin in SE of an endpoint)', 'yes', 'below 0', 'upper %.4f, margin %.0f SE' % (PLANTED['hi'], abs(PLANTED['hi']) / se),
        '4 SE', 'PASS' if PLANTED['hi'] < 0 and abs(PLANTED['hi']) > 4 * se else 'FAIL', 'main t304_parallel.py:129')
    log.append('Scribe controls not rebuilt: T286 and T287 reports name S79 fabriquer2 and REGLAGES.json settings but not the generator.')

    # unstated-step ablations
    log.append('## unstated steps flipped one at a time from the reviewed conventions (A+B; seed 11)')
    flips = [('loader=A (brace letters deleted)', dict(loader='A')), ('merge=no (sub-pages f85r1.. kept apart)', dict(merge='no')),
             ('wf=any (any word without ?)', dict(wf='any')), ('lines=all (empty lines count)', dict(lines='all')),
             ('start=marker (@ or * only)', dict(start='marker')), ('tilde=sep (<~> splits words)', dict(tilde='sep')),
             ('topties=text (ties by spelling)', dict(topties='text')), ('sheetF=no (no leaf-letter filter)', dict(sheetF='no')),
             ('far=all (every far pair)', dict(far='all')), ('dir=both (a to b and b to a)', dict(dir='both')),
             ('ciseed=1490', dict(ciseed='1490'))]
    abl = []
    for label, ch in flips:
        o = dict(BASE)
        o.update(ch)
        pg2, us2, da2 = prepare(path, o)
        s = stats(pg2, us2, da2, o, 1)['A+B']
        log.append('%-42s sheets=%d tokens=%d near=%.4f far=%.4f diff=%s ci=%s..%s' % (
            label, s['sheets'], s['tokens'], s['near'], s['far'], f4(s['diff']), f4(s['lo']), f4(s['hi'])))
        abl.append((label, s))
    o = dict(BASE)
    o['merge'] = 'no'
    for label, ch in (('first pass as logged: all own conventions (see first_pass/)', None),):
        pass

    # own stand-in controls on the real pages
    log.append('## stand-in controls on the real Voynich pages (exploratory)')
    null, planted = standin(pages, use, data, BASE)
    for label, dd in (('shuffled heights within page (null)', null), ('in-step plant, sd 0.1 (positive)', planted)):
        s = stats(pages, use, dd, BASE, 1)['A+B']
        log.append('%-40s sheets=%d tokens=%d near=%.4f far=%.4f diff=%s ci=%s..%s' % (
            label, s['sheets'], s['tokens'], s['near'], s['far'], f4(s['diff']), f4(s['lo']), f4(s['hi'])))
        if 'null' in label:
            add('stand-in control', 'null CI includes 0', 'no', 'includes 0', '%s..%s' % (f4(s['lo']), f4(s['hi'])), 'rule',
                'PASS' if s['lo'] <= 0 <= s['hi'] else 'FAIL', 'scripts/t1490_checks.py standin')
        else:
            add('stand-in control', 'planted CI below 0', 'no', 'below 0', '%s..%s' % (f4(s['lo']), f4(s['hi'])), 'rule',
                'PASS' if s['hi'] < 0 else 'FAIL', 'scripts/t1490_checks.py standin')

    with open(os.path.join(out_dir, 'summary.txt'), 'w') as f:
        f.write('\n'.join(log) + '\n')
    with open(os.path.join(out_dir, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['group', 'row', 'deciding', 'target', 'own', 'tolerance', 'result', 'reviewed_location'])
        w.writerows(rows)
    print('\n'.join(log))
    print(sum(1 for x in rows if x[6] == 'FAIL'), 'FAIL of', len(rows))


if __name__ == '__main__':
    main()
