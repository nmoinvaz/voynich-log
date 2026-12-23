"""T1126 stage 3: compare the recount with the published T442f values and write checks.csv and table.md.

Standard library only. Usage: t1126_d_checks.py RUNDIR UNSTATED_JSON OUTDIR
RUNDIR holds counts.json and mc.json from t1126_b_recount.py. Published values are typed in from
results/t442/t442f_GC.md, results/t442/summary.md, results/t439/t439e.md and results/t439/t439b.md.
Rule: exact values must match; a draw-based value passes if |published - mean of replicates| <= 3 SD of
one replicate (the published run is one draw from that spread). Deterministic.
"""
import csv
import json
import os
import statistics
import sys

REV = 'scripts/t442f_t439e.py'
EXACT = [
    ('GC held-out paragraphs', 'GC_heldout.0', 148, 'results/t442/t442f_GC.md:5'),
    ('GC held-out pages', 'GC_heldout.1', 57, 'results/t442/t442f_GC.md:5'),
    ('shared with ZL (T439b set + T439e set)', 'shared_with_ZL', 131, 'results/t442/summary.md'),
    ('ZL T439b set overlap', 'overlap.ZL.0', 97, 'results/t442/t442f_GC.md:7'),
    ('ZL T439e set overlap', 'overlap.ZL.1', 34, 'results/t442/t442f_GC.md:7'),
    ('IT2a T439b set overlap', 'overlap.IT2a.0', 115, 'results/t442/t442f_GC.md:7'),
    ('IT2a T439e set overlap', 'overlap.IT2a.1', 9, 'results/t442/t442f_GC.md:7'),
    ('in neither ZL set', 'in_neither_ZL', 17, 'results/t442/t442f_GC.md:7'),
    ('pipeline control: ZL held-out paragraphs', 'ZL_heldout.0', 75, 'results/t439/t439e.md:5'),
    ('pipeline control: ZL held-out pages', 'ZL_heldout.1', 47, 'results/t439/t439e.md:5'),
    ('pipeline control: IT2a held-out paragraphs', 'IT2a_heldout.0', 14, 'results/t439/t439e.md:21'),
    ('pipeline control: IT2a held-out pages', 'IT2a_heldout.1', 11, 'results/t439/t439e.md:21'),
    ('pipeline control: ZL T439b paragraphs', 'ZL_T439b_set', 273, 'results/t439/t439b.md:5'),
    ('pipeline control: IT2a T439b paragraphs', 'IT2a_T439b_set', 344, 'results/t439/t439b.md:21'),
]


def get(d, path):
    for k in path.split('.'):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def main():
    rundir, unst, outd = sys.argv[1:4]
    os.makedirs(outd, exist_ok=True)
    cnt = json.load(open(os.path.join(rundir, 'counts.json')))
    mc = json.load(open(os.path.join(rundir, 'mc.json')))
    rows = []

    def add(kind, name, pub, mine, tol, status, loc):
        rows.append([kind, name, pub, mine, tol, status, loc])

    for name, path, pub, loc in EXACT:
        v = get(cnt, path)
        add('exact', name, pub, v, '0', 'pass' if v == pub else 'FAIL', loc if v == pub else REV + ' (reviewed) vs ' + loc)
    sh = cnt['voynich_share']
    add('exact', 'Voynich share in [.4,.7) (79/148)', '0.534', '%.3f' % sh, '0.0005',
        'pass' if round(sh, 3) == .534 else 'FAIL', 'results/t442/t442f_GC.md:17')
    add('exact', 'full last lines share (fill>=.9) 25/148', '0.169', '%.3f' % (cnt['voynich_full'][0] / cnt['voynich_full'][1]),
        '0.0005', 'pass' if round(cnt['voynich_full'][0] / cnt['voynich_full'][1], 3) == .169 else 'FAIL',
        'results/t442/t442f_GC.md:19')
    reps = mc['reps']

    def series(path):
        return [get(r, path) for r in reps]
    ss = mc['same_seed']
    same = [
        ('H Voynich', ss['V']['H'], .218), ('H lo', ss['V']['lo'], .126), ('H hi', ss['V']['hi'], .308),
        ('pour share', ss['V']['p'], .316), ('plan plant H', ss['plan']['H'], .086),
        ('plan plant lo', ss['plan']['lo'], .062), ('plan plant hi', ss['plan']['hi'], .110),
        ('second pour H', ss['null']['H'], -.007), ('second pour lo', ss['null']['lo'], -.035),
        ('second pour hi', ss['null']['hi'], .024), ('plan plant paragraphs', ss['plan']['n'], 734),
    ]
    for name, mine, pub in same:
        ok = (mine == pub) if isinstance(pub, int) else round(mine, 3) == pub
        add('same seed (4396), own code', name, pub, ('%d' % mine) if isinstance(pub, int) else '%+.3f' % mine, '3 decimals',
            'pass' if ok else 'FAIL', 'results/t442/t442f_GC.md:11-17')
    tests = [
        ('H Voynich', 'V.H', .218), ('H interval low', 'V.lo', .126), ('H interval high', 'V.hi', .308),
        ('pour share', 'V.p', .316), ('plan plant H (bar)', 'plan.H', .086), ('plan plant lo', 'plan.lo', .062),
        ('plan plant hi', 'plan.hi', .110), ('second pour H', 'null.H', -.007), ('second pour lo', 'null.lo', -.035),
        ('second pour hi', 'null.hi', .024),
    ]
    stats = []
    for name, path, pub in tests:
        x = series(path)
        mean, sd = statistics.mean(x), statistics.stdev(x)
        z = (pub - mean) / sd
        ok = abs(z) <= 3
        stats.append((name, pub, mean, sd, z, ok))
        add('draw-based, own seeds (%d reps)' % len(reps), name, '%+.3f' % pub, '%+.3f' % mean,
            'SD %.3f; z %+.2f; 3 SD' % (sd, z), 'pass' if ok else 'FAIL', 'results/t442/t442f_GC.md:11-17')
    # verdict stability across own-seed draws (descriptive; the task's rule does not test it)
    ctrl = sum(r['ctrl'] for r in reps)
    plan_fail = sum(not r['plan']['lo'] > 0 for r in reps)
    null_fail = sum(not (r['null']['lo'] <= 0 <= r['null']['hi']) for r in reps)
    ok_reps = [r for r in reps if r['ctrl']]
    sup = sum(r['V']['lo'] > r['plan']['H'] for r in ok_reps)
    ref = sum(r['V']['hi'] < r['plan']['H'] for r in ok_reps)
    und = len(ok_reps) - sup - ref
    n = len(reps)
    add('verdict stability (note)', 'controls pass in own-seed draws', 'pass', '%d/%d (plan plant CI excludes 0 fails %d; second pour CI includes 0 fails %d)' % (ctrl, n, plan_fail, null_fail), '', 'note', 'scripts/t442f_t439e.py:62')
    add('verdict stability (note)', 'among control-passing draws: supported / undecided / refuted', 'supported', '%d / %d / %d of %d' % (sup, und, ref, len(ok_reps)), '', 'note', 'scripts/t442f_t439e.py:71-72')
    add('verdict stability (note)', 'supported in all %d draws incl. control failures' % n, 'supported', '%d/%d' % (sup, n), '', 'note', 'scripts/t442f_t439e.py:62-72')
    u = json.load(open(unst))
    add('unstated step', 'held-out by cause of unclean line (native ?, @code only, table dropout only)', 'GC uncertainty marks',
        '%d / %d / %d of 148' % (u['held_out_by_cause_of_unclean']['has_native_?'], u['held_out_by_cause_of_unclean']['has_@code_no_?'],
                                 u['held_out_by_cause_of_unclean']['only_table_dropout']), '', 'plan defect',
        'scripts/t434_load.py:33,36 (clean = every token a-z after the learned EVA table)')
    with open(os.path.join(outd, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['kind', 'check', 'published', 'recount', 'tolerance', 'status', 'file:line'])
        w.writerows(rows)
    md = ['| Quantity | Published | Own-seed mean (%d reps) | SD | z | Same seed 4396 |' % len(reps), '|---|---:|---:|---:|---:|---:|']
    same_by = {n: m for n, m, _ in same}
    key = {'H Voynich': 'H Voynich', 'H interval low': 'H lo', 'H interval high': 'H hi', 'pour share': 'pour share',
           'plan plant H (bar)': 'plan plant H', 'plan plant lo': 'plan plant lo', 'plan plant hi': 'plan plant hi',
           'second pour H': 'second pour H', 'second pour lo': 'second pour lo', 'second pour hi': 'second pour hi'}
    for name, pub, mean, sd, z, ok in stats:
        md.append('| %s | %+.3f | %+.3f | %.3f | %+.2f | %+.3f |' % (name, pub, mean, sd, z, same_by[key[name]]))
    open(os.path.join(outd, 'table.md'), 'w').write('\n'.join(md) + '\n')


if __name__ == '__main__':
    main()
