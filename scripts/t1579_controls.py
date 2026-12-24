"""T1579 controls: Latin poured into ZL's own lines, with and without plants, for T413d, T418a, T418b, T418f.
Usage: python3 -I -B scripts/t1579_controls.py DL OUT   (same two arguments as t1579_run.py)
Rates over NPOUR pours stand in for the reports' 20-pour counts. Null p of the page-head tests is the
normal approximation to the exact null (mean and variance exact); the Voynich rows use draws."""
import math
import random
import sys

sys.path.insert(0, 'scripts')
import t1579_run as R
import t1579_lib as T

NPOUR = 100
HET_DRAWS = 1000
out = []


def say(s):
    out.append(s)
    print(s, flush=True)


def plant(recs, rnd, bank_, q, where):
    res = []
    for r in recs:
        if not r['paras']:
            res.append(r)
            continue
        hit = False
        if where == 'head_all':
            idx = [0]
        elif where == 'head_recto':
            idx = [0] if r['side'] == 'r' else []
        elif where == 'head_herbal':
            idx = [0] if r['I'] == 'H' else []
        elif where == 'later_recto':
            idx = list(range(1, len(r['paras']))) if r['side'] == 'r' else []
        else:
            idx = []
        paras = [list(map(list, q_)) for q_ in r['paras']]
        for i in idx:
            if len(paras[i]) < 2 and where != 'later_recto' and False:
                continue
            paras[i][0] = [rnd.choice(bank_) if rnd.random() < q else w for w in paras[i][0]]
        r2 = dict(r)
        r2['paras'] = paras
        res.append(r2)
    return res


def p_t413d(recs, lang, meas):
    ps = R.page_set(recs, lang, meas)
    if len(ps) < 5:
        return None
    return R.clt_p(R.d_stats(ps)), R.d_stats(ps)['D']


def p_leaf(recs, lang, kind, rnd, draws=2000):
    S = R.side_vals(recs, lang, kind)
    r = R.leaf_row(S)
    return R.flip_p(r['d'], draws, rnd), r['dbar']


def het(recs, lang, rnd):
    ps = R.page_set(recs, lang, 'm1')
    secs = {}
    for p in ps:
        secs.setdefault(p['rec']['I'], []).append(p)
    tested = [s for s in secs if len(secs[s]) >= R.NMIN]
    allp = [p for s in tested for p in secs[s]]
    dl = [p['h'] - R.mean(p['l']) for p in allp]
    Dall = R.mean(dl)
    sizes = [len(secs[s]) for s in tested]
    i = 0
    Q = 0.0
    for sz in sizes:
        Q += sz * (R.mean(dl[i:i + sz]) - Dall) ** 2
        i += sz
    hit = 0
    for _ in range(HET_DRAWS):
        rnd.shuffle(dl)
        i = 0
        q = 0.0
        for sz in sizes:
            q += sz * (R.mean(dl[i:i + sz]) - Dall) ** 2
            i += sz
        if q >= Q - 1e-15:
            hit += 1
    ph = (hit + 1) / (HET_DRAWS + 1)
    rec = None
    if 'S' in secs and len(secs['S']) >= 5:
        st = R.d_stats(secs['S'])
        rec = R.clt_p(st)
    return ph, rec


def calibrate(recs_list, where, target, bank_, kind, lang, rnd):
    """q so that the mean added (planted minus unplanted) matches target"""
    lo, hi = 0.0, 1.0
    for _ in range(10):
        q = (lo + hi) / 2
        add = []
        for recs in recs_list:
            if kind == 'dbar':
                a = p_leaf(recs, lang, 'head', random.Random(1), 10)[1]
                b = p_leaf(plant(recs, rnd, bank_, q, where), lang, 'head', random.Random(1), 10)[1]
            elif kind == 'later':
                a = p_leaf(recs, lang, 'later', random.Random(1), 10)[1]
                b = p_leaf(plant(recs, rnd, bank_, q, where), lang, 'later', random.Random(1), 10)[1]
            else:
                a = p_t413d(recs, lang, 'm1')[1]
                b = p_t413d(plant(recs, rnd, bank_, q, where), lang, 'm1')[1]
            add.append(b - a)
        m = R.mean(add)
        if m < target:
            lo = q
        else:
            hi = q
    return (lo + hi) / 2


def main():
    words = R.latin_words()
    pf, long_ = R.bank(words)
    say('Latin words %d, p/f-initial %d, 9+ letters %d' % (len(words), len(pf), len(long_)))
    zl = T.load('%s/ivtff/ZL3b-n.txt' % R.DL)
    base = R.records(zl, 'written')
    rnd = random.Random(1579)
    pours = [R.pour(base, words, random.Random(5000 + i)) for i in range(NPOUR)]
    res = {}

    # T413d
    say('\n## T413d controls (Latin poured into ZL lines, %d pours)' % NPOUR)
    for lang in 'AB':
        for meas in ('m1', 'm2'):
            ps = [p_t413d(r, lang, meas) for r in pours]
            fa = sum(1 for p, d in ps if p <= 0.05)
            say('Latin %s %s: pours with p<=.05: %d/%d; mean D %+.4f' % (lang, meas, fa, NPOUR, R.mean([d for p, d in ps])))
            res['t413d', lang, meas, 'fa'] = fa
    qL = {}
    for lang in 'AB':
        qL[lang] = 0.27
        pl = [plant(r, rnd, long_, qL[lang], 'head_all') for r in pours]
        ps = [p_t413d(r, lang, 'm2') for r in pl]
        det = sum(1 for p, d in ps if p <= 0.005)
        say('Long words planted in page heads (q %.2f) %s m2: p<=.005 in %d/%d; mean D %+.3f' % (qL[lang], lang, det, NPOUR, R.mean([d for p, d in ps])))
        res['t413d', lang, 'plant', 'det'] = det
        ps1 = [p_t413d(r, lang, 'm1') for r in pl]
        say('   same pours, m1 p<=.05: %d/%d' % (sum(1 for p, d in ps1 if p <= 0.05), NPOUR))

    # T418a (A)
    say('\n## T418a controls (A, %d pours)' % NPOUR)
    ps = [p_leaf(r, 'A', 'head', random.Random(i), 2000) for i, r in enumerate(pours)]
    fa = sum(1 for p, d in ps if p <= 0.05)
    say('negative: false alarms %d/%d; mean dbar %+.4f' % (fa, NPOUR, R.mean([d for p, d in ps])))
    res['t418a', 'neg'] = fa
    q = calibrate(pours[:10], 'head_recto', 0.0114, pf, 'dbar', 'A', random.Random(9))
    pl = [plant(r, random.Random(700 + i), pf, q, 'head_recto') for i, r in enumerate(pours)]
    ps2 = [p_leaf(r, 'A', 'head', random.Random(i), 2000) for i, r in enumerate(pl)]
    det = sum(1 for p, d in ps2 if p <= 0.05)
    add = R.mean([b[1] - a[1] for a, b in zip(ps, ps2)])
    say('plant recto page heads: q calibrated %.3f for mean added +0.0114 (got %+.4f); detected %d/%d' % (q, add, det, NPOUR))
    res['t418a', 'plant'] = det
    say('   with the report\'s q .08: ')
    pl = [plant(r, random.Random(700 + i), pf, 0.08, 'head_recto') for i, r in enumerate(pours)]
    ps3 = [p_leaf(r, 'A', 'head', random.Random(i), 2000) for i, r in enumerate(pl)]
    say('   q .08: mean added %+.4f; detected %d/%d' % (R.mean([b[1] - a[1] for a, b in zip(ps, ps3)]), sum(1 for p, d in ps3 if p <= 0.05), NPOUR))
    res['t418a', 'plant08'] = sum(1 for p, d in ps3 if p <= 0.05)

    # T418b
    say('\n## T418b controls (%d pours)' % NPOUR)
    hs = [(het(r, 'A', random.Random(i)), het(r, 'B', random.Random(i + 1))) for i, r in enumerate(pours)]
    say('no plant: heterogeneity A p<=.05 %d, B %d; recipes excess (B S) %d of %d' % (
        sum(1 for a, b in hs if a[0] <= .05), sum(1 for a, b in hs if b[0] <= .05),
        sum(1 for a, b in hs if b[1] is not None and b[1] <= .05), NPOUR))
    res['t418b', 'neg'] = (sum(1 for a, b in hs if a[0] <= .05), sum(1 for a, b in hs if b[0] <= .05), sum(1 for a, b in hs if b[1] is not None and b[1] <= .05))
    qb = calibrate(pours[:10], 'head_all', 0.0186, pf, 'd', 'B', random.Random(11))
    pl = [plant(r, random.Random(900 + i), pf, qb, 'head_all') for i, r in enumerate(pours)]
    hs2 = [(het(r, 'A', random.Random(i)), het(r, 'B', random.Random(i + 1))) for i, r in enumerate(pl)]
    say('uniform plant (q %.3f for mean added D +0.0186 in B): recipes excess found %d/%d; heterogeneity A %d, B %d' % (
        qb, sum(1 for a, b in hs2 if b[1] is not None and b[1] <= .05), NPOUR,
        sum(1 for a, b in hs2 if a[0] <= .05), sum(1 for a, b in hs2 if b[0] <= .05)))
    res['t418b', 'uni'] = (sum(1 for a, b in hs2 if b[1] is not None and b[1] <= .05), sum(1 for a, b in hs2 if a[0] <= .05), sum(1 for a, b in hs2 if b[0] <= .05))
    pl = [plant(r, random.Random(1100 + i), pf, 2 * qb, 'head_herbal') for i, r in enumerate(pours)]
    hs3 = [het(r, 'B', random.Random(i + 1)) for i, r in enumerate(pl)]
    say('herbal-only plant (q %.3f): heterogeneity B detected %d/%d' % (2 * qb, sum(1 for b in hs3 if b[0] <= .05), NPOUR))
    res['t418b', 'herb'] = sum(1 for b in hs3 if b[0] <= .05)

    # T418f (B)
    say('\n## T418f controls (B, %d pours)' % NPOUR)
    ps = [p_leaf(r, 'B', 'later', random.Random(i), 2000) for i, r in enumerate(pours)]
    say('negative: false alarms %d/%d; mean dbar %+.4f' % (sum(1 for p, d in ps if p <= 0.05), NPOUR, R.mean([d for p, d in ps])))
    res['t418f', 'neg'] = sum(1 for p, d in ps if p <= 0.05)
    q = calibrate(pours[:10], 'later_recto', 0.0138, pf, 'later', 'B', random.Random(13))
    pl = [plant(r, random.Random(1300 + i), pf, q, 'later_recto') for i, r in enumerate(pours)]
    ps2 = [p_leaf(r, 'B', 'later', random.Random(i), 2000) for i, r in enumerate(pl)]
    say('plant recto later heads: q calibrated %.3f for mean added +0.0138 (got %+.4f); detected %d/%d' % (
        q, R.mean([b[1] - a[1] for a, b in zip(ps, ps2)]), sum(1 for p, d in ps2 if p <= 0.05), NPOUR))
    res['t418f', 'plant'] = sum(1 for p, d in ps2 if p <= 0.05)
    open('%s/controls.md' % R.OUT, 'w').write('\n'.join(out) + '\n')
    with open('%s/controls.csv' % R.OUT, 'w') as fh:
        fh.write('key,value\n')
        for k, v in res.items():
            fh.write('%s,%s\n' % ('.'.join(k), v if not isinstance(v, tuple) else '/'.join(map(str, v))))


if __name__ == '__main__':
    main()
