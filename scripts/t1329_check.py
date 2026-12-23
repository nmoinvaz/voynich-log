#!/usr/bin/env python3
"""T1329: compare the recount (values.json) with T661's reported values under the tolerances in plan.md.
usage: t1329_check.py RUN_DIR OUT_CSV     (RUN_DIR holds values.json and counts.md of one variant)"""
import sys, json, math

R661 = 'results/t661/README.md'
F757 = 'findings.csv:758'
# reading -> quantity -> (value, where)
T = {
    'ZL3b': dict(paragraphs=(712, R661 + ':32'), order_can_change=(147, R661 + ':32'), triple_can_change=(45, R661 + ':32'),
                 obs_triples=(101, R661 + ':13'), exact_mean=(101.7772, R661 + ':13'), exact_p=(.641259, R661 + ':13'),
                 shuffle_p=(.633837, R661 + ':13'), obs_quads=(8, R661 + ':13'), quad_mean=(6.9950, R661 + ':13'),
                 quad_p=(.342966, R661 + ':13'), plant_target=(128, R661 + ':56'), plant_excess_sd=(7.419, R661 + ':56')),
    'IT2a': dict(paragraphs=(746, R661 + ':33'), order_can_change=(143, R661 + ':33'), triple_can_change=(43, R661 + ':33'),
                 obs_triples=(100, R661 + ':14'), exact_mean=(99.6131, R661 + ':14'), exact_p=(.513329, R661 + ':14'),
                 shuffle_p=(.517248, R661 + ':14'), obs_quads=(8, R661 + ':14'), quad_mean=(6.3857, R661 + ':14'),
                 quad_p=(.168383, R661 + ':14'), plant_target=(126, R661 + ':57'), plant_excess_sd=(7.648, R661 + ':57')),
}
F757V = {'ZL3b': dict(obs_triples=101, exact_mean=101.78, shuffle_p=.63), 'IT2a': dict(obs_triples=100, exact_mean=99.61, shuffle_p=.52)}
DECIDING = {'paragraphs', 'order_can_change', 'triple_can_change', 'obs_triples', 'exact_mean', 'exact_p', 'shuffle_p'}
KIND = dict(paragraphs='exact count', order_can_change='exact count', triple_can_change='exact count', obs_triples='exact count',
            obs_quads='exact count', plant_target='exact count', exact_mean='exact value', exact_p='exact value',
            plant_excess_sd='exact value', shuffle_p='draws', quad_mean='draws', quad_p='draws')
HALF = dict(exact_mean=5e-5, exact_p=5e-7, shuffle_p=5e-7, quad_mean=5e-5, quad_p=5e-7, plant_excess_sd=5e-4)


def tol(q, v, own):
    N = own['draws']
    if q in ('paragraphs', 'order_can_change', 'triple_can_change', 'obs_triples', 'obs_quads', 'plant_target'):
        return 0.0
    if q in ('exact_mean', 'exact_p', 'plant_excess_sd'):
        return HALF[q]
    if q in ('shuffle_p', 'quad_p'):
        se = math.sqrt(own[q] * (1 - own[q]) / N)
    else:
        se = own['quad_sd'] / math.sqrt(N)
    return 4 * math.sqrt(2) * se + HALF[q]


def main():
    run, outcsv = sys.argv[1:3]
    V = json.load(open(f'{run}/values.json'))
    lines = open(f'{run}/counts.md').read().split('\n')
    where = {}
    for i, l in enumerate(lines, 1):
        for name in V:
            if l.startswith(f'| {name} |'):
                where[name] = f'results/t1329/reviewed/counts.md:{i}'
    rows = [['id', 'reading', 'quantity', 'kind', 'target', 'own', 'tolerance', 'abs_diff', 'match', 'deciding', 'target_at', 'own_at']]
    n = 0
    bad = []
    for name in ('ZL3b', 'IT2a'):
        for q, (tv, tw) in T[name].items():
            own = V[name][q]
            tl = tol(q, tv, V[name])
            d = abs(own - tv)
            ok = d <= tl + 1e-12
            n += 1
            dec = q in DECIDING
            rows.append([f'c{n:02d}', name, q, KIND[q], tv, f'{own:.6f}' if isinstance(own, float) else own, f'{tl:.6f}', f'{d:.6f}', 'yes' if ok else 'NO', 'yes' if dec else 'no', tw, where[name]])
            if not ok:
                bad.append((dec, name, q, tw))
        for q, tv in F757V[name].items():
            own = V[name][q]
            half = .005
            tl = (tol(q, tv, V[name]) - HALF.get(q, 0) if q == 'shuffle_p' else 0.0) + half
            d = abs(own - tv)
            ok = d <= tl + 1e-12
            n += 1
            rows.append([f'c{n:02d}', name, q + ' (F757, 2 decimals)', KIND[q], tv, f'{own:.6f}' if isinstance(own, float) else own, f'{tl:.6f}', f'{d:.6f}', 'yes' if ok else 'NO', 'no', F757, where[name]])
            if not ok:
                bad.append((False, name, q + ' F757', F757))
    # the call
    z = V['ZL3b']
    for q in ('exact_p', 'shuffle_p'):
        ok = z[q] > .05
        n += 1
        rows.append([f'c{n:02d}', 'ZL3b', f'call: {q} > .05 (pairs only)', 'call', '>.05', f'{z[q]:.6f}', '', '', 'yes' if ok else 'NO', 'yes', R661 + ':19', where['ZL3b']])
        if not ok:
            bad.append((True, 'ZL3b', 'call ' + q, R661 + ':19'))
    ok = not (z['exact_p'] < .01 or z['shuffle_p'] < .01)
    n += 1
    rows.append([f'c{n:02d}', 'ZL3b', 'call: not runs (p < .01 fails)', 'call', '>=.01', f"{min(z['exact_p'], z['shuffle_p']):.6f}", '', '', 'yes' if ok else 'NO', 'yes', R661 + ':19', where['ZL3b']])
    if not ok:
        bad.append((True, 'ZL3b', 'call runs', R661 + ':19'))
    # controls (non-deciding)
    for name in ('ZL3b', 'IT2a'):
        v = V[name]
        for q, okv, tw in (('pairs_only_detected <= 1/20', v['pairs_only_detected'] <= 1, R661 + ':56'),
                           ('plant_detected >= 18/20', v['plant_detected'] >= 18, R661 + ':56'),
                           ('own controls pass', v['controls_pass'], 'results/t1329/plan.md')):
            n += 1
            rows.append([f'c{n:02d}', name, q, 'control', '', '', '', '', 'yes' if okv else 'NO', 'no', tw, where[name]])
            if not okv:
                bad.append((False, name, q, tw))
    with open(outcsv, 'w') as fh:
        for r in rows:
            fh.write(','.join('"%s"' % str(x) if ',' in str(x) else str(x) for x in r) + '\n')
    dec = [r for r in rows[1:] if r[9] == 'yes']
    print(f'rows {len(rows) - 1}, deciding {len(dec)}, deciding failing {sum(1 for b in bad if b[0])}, other failing {sum(1 for b in bad if not b[0])}')
    for b in bad:
        print('FAIL', b)


if __name__ == '__main__':
    main()
