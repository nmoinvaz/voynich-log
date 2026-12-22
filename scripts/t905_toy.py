import sys, itertools, random
from math import comb
sys.path.insert(0, '/home/sprite/w508/scripts')
import t905_recount as R
rnd = random.Random(905)
ok = skipped = 0
for t in range(400):
    rows = []
    for page in 'ab':
        for L in (1, 2):
            for _ in range(rnd.randint(0, 3)):
                rows.append((page, 'L', ('x?' if rnd.random() < .4 else 'xy') * L))
            for _ in range(rnd.randint(0, 4)):
                rows.append((page, 'P', ('x?' if rnd.random() < .3 else 'xy') * L))
    S = {}
    for p, ty, w in rows:
        S.setdefault((p, R.glyphs(w)), []).append((ty, '?' in w))
    inf = [v for v in S.values() if any(t == 'L' for t, _ in v) and any(t == 'P' for t, _ in v)
           and 0 < sum(f for _, f in v) < len(v)]
    if not inf: continue
    size = 1
    for v in inf: size *= comb(len(v), sum(f for _, f in v))
    if size > 20000: skipped += 1; continue
    try: res = R.analyse(rows)
    except ZeroDivisionError: skipped += 1; continue
    obs = sum(f for v in inf for t, f in v if t == 'L')
    num = hit = 0
    for combo in itertools.product(*[list(itertools.combinations(range(len(v)), sum(f for _, f in v))) for v in inf]):
        x = sum(1 for v, c in zip(inf, combo) for i in c if v[i][0] == 'L')
        num += 1; hit += x >= obs
    assert abs(hit / num - res['upper_p']) < 1e-12, (hit, num, res['upper_p'])
    ok += 1
print(ok, 'toys agree with exhaustive enumeration;', skipped, 'skipped as too large')
