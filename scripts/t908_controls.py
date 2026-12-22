"""T908 controls on the recount code. usage: t908_controls.py IVTFF_DIR OUT_DIR"""
import sys, os, itertools, math, random, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t908_recount as R

ivt, out = sys.argv[1], sys.argv[2]
R.OPT.update(units='compound', apos='unit', nolang='one')
rows = []
def rec(name, value, expect, ok): rows.append((name, value, expect, ok)); print(name, value, expect, ok, flush=True)

# C1 exact enumeration on a toy: 2 strata, check d is mean-zero under exchange and SE formula = exact SD
toy = [([1.0, 4.0], [2.0, 0.0, 3.0]), ([5.0], [1.0, 2.0, 9.0])]
d0, se0, pm, px, ns = R.mh(toy)
nums, den = [], sum(len(a) * len(b) / (len(a) + len(b)) for a, b in toy)
opts = []
for a, b in toy:
    v = a + b; k = len(a); mu = sum(v) / len(v)
    opts.append([sum(c) - k * mu for c in itertools.combinations(v, k)])
tot = [sum(t) for t in itertools.product(*opts)]
mean = sum(tot) / len(tot); sd = math.sqrt(sum((t - mean) ** 2 for t in tot) / len(tot))
rec('C1 exact null mean of numerator', f'{mean:.2e}', '0', abs(mean) < 1e-9)
rec('C1 formula SE vs exact SD of d under exchange', f'{se0:.6f} vs {sd/den:.6f}', 'equal', abs(se0 - sd / den) < 1e-9)

# C2 parse unit tests
cases = [("ol<->oltchey.char", ['ol', 'oltchey', 'char'], ['d', 's']), ("[{cto}:@194;]a.b,c", ['cto' + 'a', 'b', 'c'], ['s', 'c'])]
for txt, w, g in cases:
    _, t = R.clean(txt); ws, gs = R.split_words(t)
    rec('C2 parse ' + txt, f'{ws} {gs}', f'{w} {g}', ws == w and gs == g)
rec('C2 units cthres', R.units('cthres'), "['cth','r','e','s']", R.units('cthres') == ['cth', 'r', 'e', 's'])
rec('C2 units c\'y', R.units("c'y"), "['c', \"'\", 'y']", R.units("c'y") == ['c', "'", 'y'])
rec('C2 units @130;chy', R.units('@130;chy'), "['@130;','ch','y']", R.units('@130;chy') == ['@130;', 'ch', 'y'])

for rd, fn in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
    pages, _ = R.load(os.path.join(ivt, fn)); pairs = R.build(pages)
    # C3 score scale: mean start score - mean mid score = 1 (rebuild per language)
    from collections import Counter
    # C4 shift equivariance
    S = R.strata_for(pairs, 'l'); d1, se1, *_ = R.mh(S)
    S2 = [([a + .5 for a in sm], sx) for sm, sx in S]; d2, se2, *_ = R.mh(S2)
    rec(f'C4 {rd} shift m scores by .5: d change', f'{d2-d1:.6f}', '0.5', abs(d2 - d1 - .5) < 1e-9)
    # C5 label shuffle within strata: z should be ~N(0,1)
    rnd = random.Random(7); zs = []
    for _ in range(300):
        SS = []
        for sm, sx in S:
            v = sm + sx; rnd.shuffle(v); SS.append((v[:len(sm)], v[len(sm):]))
        d, se, *_ = R.mh(SS); zs.append(d / se)
    mz, sz = statistics.mean(zs), statistics.pstdev(zs)
    rec(f'C5 {rd} shuffled labels z mean/sd (300)', f'{mz:.2f}/{sz:.2f}', 'about 0/1', abs(mz) < .2 and .85 < sz < 1.15)
    # C6 planted effect: m arm replaced by x-arm scores of the same stratum drawn + .5 -> d near .5
    rnd = random.Random(9); ds = []
    for _ in range(100):
        SS = []
        for sm, sx in S:
            v = sm + sx; rnd.shuffle(v); SS.append(([a + .5 for a in v[:len(sm)]], v[len(sm):]))
        ds.append(R.mh(SS)[0])
    rec(f'C6 {rd} planted +.5, mean d (100)', f'{statistics.mean(ds):.3f}', '0.5 within .05', abs(statistics.mean(ds) - .5) < .05)

import csv
with open(os.path.join(out, 'controls.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['control', 'value', 'expected', 'passed']); w.writerows([(a, str(b), c, d) for a, b, c, d in rows])
print('ALL PASS' if all(r[3] for r in rows) else 'CONTROL FAILED')
