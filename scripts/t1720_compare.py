"""Tolerances of plan.md and the target values, shared by both passes."""
import math

TARGET = {
    ('ZL3b', '1'): (1477, 811, -0.23, 20, 0), ('ZL3b', '2'): (1227, 916, 2.09, 18, 0),
    ('ZL3b', '3'): (1180, 797, -1.35, 17, 0), ('IT2a', '1'): (1477, 804, -0.85, 19, 0),
    ('IT2a', '2'): (1228, 914, 1.16, 16, 0), ('IT2a', '3'): (1179, 788, -1.24, 18, 0)}

def share_tol(t, o, n=20):
    pt, po = t / n, o / n
    if pt in (0, 1) or po in (0, 1):
        p = (t + o + 1) / (2 * n + 2)
        se = [math.sqrt(p * (1 - p) / n)] * 2
    else:
        se = [math.sqrt(p * (1 - p) / n) for p in (pt, po)]
    return 4 * math.hypot(*se) * n + .5

def rows(mine):
    """mine: {(reading, hand): (lines, used, z, s, found, false)}"""
    out = []
    for (r, h), (tl, tu, tz, tf, tx) in TARGET.items():
        l, u, z, s, f, x = mine[r, h]
        k = f'{r} hand {h} '
        out.append(('yes', k + 'lines', tl, l, 0, tl == l))
        out.append(('yes', k + 'lines used', tu, u, 0, tu == u))
        tol = 4 * math.sqrt(2) * s + .005
        out.append(('yes', k + 'observed z', tz, round(z, 3), round(tol, 3), abs(z - tz) <= tol))
        tol = share_tol(tf, f)
        out.append(('yes', k + 'plants found of 20', tf, f, round(tol, 2), abs(f - tf) <= tol))
        out.append(('yes', k + 'gate testable', tf >= 16, f >= 16, 0, (tf >= 16) == (f >= 16)))
        out.append(('yes', k + 'no key (z<3)', True, z < 3, 0, z < 3))
        tol = share_tol(tx, x)
        out.append(('no', k + 'false positives of 20', tx, x, round(tol, 2), abs(x - tx) <= tol))
    for r in ('ZL3b', 'IT2a'):
        hs = [mine[r, h] for h in '123']
        ok = [v for v in hs if v[4] >= 16]
        call = ('untestable' if len(ok) < 2 else 'shared' if all(v[2] < 3 for v in ok)
                else "one hand's" if sum(v[2] < 3 for v in ok) == 1 else 'mixed')
        out.append(('yes', r + ' call', 'shared', call, 0, call == 'shared'))
    return out

def write(path, out):
    import csv
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('deciding number target yours tolerance match'.split())
        for d, n, t, o, tol, ok in out:
            w.writerow((d, n, t, o, tol, 'pass' if ok else 'fail'))
