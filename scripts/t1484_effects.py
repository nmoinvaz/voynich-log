"""Effect of the unstated steps, and one exploratory tie reading. Usage: t1484_effects.py ZL3b-n.txt"""
import math
import random
import sys

sys.path.insert(0, sys.path[0] or '.')
import t1484_judged as J, t1484_recount as R
lines = open(sys.argv[1], errors='replace').read().split('\n')
def rhos(g):
    J.glyphs, keep = g, J.glyphs
    rings = J.parse(lines, 'keep'); J.glyphs = keep
    out = [sum(not x['ok'] for r in rings for x in r[2])]
    for rule in ('first', 'last', 'default', None):
        out.append(round(R.stat(R.prepare(rings, [R.positions(r[2], rule) if rule else R.locus(r[2]) for r in rings])), 4))
    return out, rings
print('code', rhos(J.glyphs)[0])
def blind(t, l):
    g = R.glyphs(t, l)
    return g if '?' not in ''.join(g) else []
print('blind unreadable', rhos(blind)[0])
rings = rhos(J.glyphs)[1]
for label, w in (('all', lambda r: len(r[2])), ('readable', lambda r: sum(x['ok'] for x in r[2]))):
    print('angle_locus weight', label, sum(w(r) * math.sumprod(R.unit(R.positions(r[2], 'first')), R.unit(R.locus(r[2]))) for r in rings) / sum(map(w, rings)))
# exploratory: a tied gap that straddles 12:00 ordered first
pos, moved = [], []
for r in rings:
    a = sorted(x['angle'] for x in r[2]); mids = R.gap_mids(a)
    wrap = (360 - a[-1] + a[0]); mid = (a[-1] + wrap / 2) % 360
    if len(mids) > 1 and a[0] > 0 and any(abs(mid - m) < 1e-9 for m in mids):
        moved.append((r[0], r[1]))
        p = R.midranks([(x['angle'] - mid) % 360 for x in r[2]])
    else:
        p = R.positions(r[2], 'first')
    pos.append(p)
prep = R.prepare(rings, pos)
h, sd = R.perm(prep, 200000, random.Random(1))
print('straddle-first', len(moved), R.stat(prep), (h + 1) / 200001, moved)
