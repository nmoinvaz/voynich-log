"""T1029 controls on hand-built toy files and on the real files. Usage: t1029_controls.py DATA_DIR OUT_DIR"""
import os, sys, csv, itertools, importlib.util, tempfile
from fractions import Fraction
from math import comb

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rc', os.path.join(here, 't1029_recount.py'))
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)

ZL = """#=IVTFF toy
<f1r>      <! $Q=A $L=A>
<f1r.1,@P0>       <%>chokey.shedy.qokeey
<f1r.2,+P0>       ckhey.cthy.kaiin,tol
<f1r.3,+P0>       ktchsh
<f1r.4,+P0>       da?n.chol
<f1r.5,+P0>       chol.dar
<f1r.9,@L0>       chol
<f2r>      <! $Q=A $L=B>
<f2r.1,@P0>       dar.kol
<f2r.2,+P0>       ol<->tchey
<f2r.3,+P0>       sh[o:a]l
<f2r.4,+P0>       cthol.ckhol<$>
<f3r>      <! $Q=A>
<f3r.1,@P0>       chol
"""
IT = """#=IVTFF toy
<f1r>      <! $Q=A $L=A>
<f1r.1,@P0>       <%>shokey.chedy.qotedy
<f1r.2,+P0>       ckhey.cthy.taiin.tol
<f1r.3,+P0>       tkshch
<f1r.4,+P0>       dain.shol
<f1r.5,+P0>       chol
<f1r.9,@L0>       shol
<f2r>      <! $Q=A $L=B>
<f2r.1,@P0>       dar.tol
<f2r.2,+P0>       ol<->kchey
<f2r.3,+P0>       chol
<f2r.4,+P0>       ckhol.cthol<$>
<f3r>      <! $Q=A>
<f3r.1,@P0>       shol
"""
# hand-computed (page: plume sites, plume dis, loop sites, loop dis)
HAND = {'f1r': (5, 5, 5, 3), 'f2r': (2, 1, 2, 2)}
HAND_NC = {'f1r': (5, 5, 3, 2), 'f2r': (2, 1, 2, 2)}


def enum_tail(rows, x):
    """brute force over every placement of d flags among a+b sites on each page"""
    tot = hit = 0
    per = []
    for a, b, d in rows:
        c = {}
        for comb_ in itertools.combinations(range(a + b), d):
            k = sum(1 for i in comb_ if i < a)
            c[k] = c.get(k, 0) + 1
        per.append(c)
    for ks in itertools.product(*[sorted(c) for c in per]):
        w = 1
        for c, k in zip(per, ks):
            w *= c[k]
        tot += w
        if sum(ks) >= x:
            hit += w
    return Fraction(hit, tot)


def main():
    data, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    res = []
    def rec(name, ok, detail=''):
        res.append((name, 'pass' if ok else 'FAIL', detail))
    with tempfile.TemporaryDirectory() as td:
        zp, ip = os.path.join(td, 'z.txt'), os.path.join(td, 'i.txt')
        open(zp, 'w').write(ZL); open(ip, 'w').write(IT)
        cv = rc.PASS2
        cov, pages, cases, langs, r = rc.run(zp, ip, cv)
        got = {p: tuple(v[:4][i] for i in (0, 2, 1, 3)) for p, v in pages.items()}
        rec('toy site counts', got == HAND, str(got))
        nc = {p: (v[4], v[6], v[5], v[7]) for p, v in pages.items()}
        rec('toy no-comma site counts', nc == HAND_NC, str(nc))
        rec('toy pages and expectation', r['ALL']['pages'] == 2 and r['ALL']['expected_exact'] == '11/2',
            r['ALL']['expected_exact'])
        want = enum_tail([(5, 5, 8), (2, 2, 3)], 6)
        rec('toy convolution equals exhaustive enumeration', Fraction(r['ALL']['p_upper']).limit_denominator(10**6)
            == want.limit_denominator(10**6) or abs(r['ALL']['p_upper'] - float(want)) < 1e-12,
            '%s vs %s' % (r['ALL']['p_upper'], float(want)))
        # a strict tail would differ, so the check can tell the tail convention apart
        rec('toy tail is inclusive (deliberate error detected)', enum_tail([(5, 5, 8), (2, 2, 3)], 7) != want)
        # self copy
        cov0, pages0, _, _, r0 = rc.run(zp, zp, cv)
        rec('toy self-copy has zero disagreements', all(v[2] + v[3] == 0 for v in pages0.values()) and r0['ALL']['pages'] > 0)
        # swap: the page map stays ZL's, rows are exchanged
        cov1, pages1, _, _ = rc.analyze((rc.load(zp)[0], rc.load(ip)[1]), (rc.load(zp)[0], rc.load(zp)[1]), cv)
        rec('toy reader swap keeps site and disagreement counts',
            {p: v[:4] for p, v in pages1.items()} == {p: v[:4] for p, v in pages.items()})
    # real files
    zlp, itp = os.path.join(data, 'ivtff/ZL3b-n.txt'), os.path.join(data, 'ivtff/IT2a-n.txt')
    zl, it = rc.load(zlp), rc.load(itp)
    for name, f in (('ZL3b', zl), ('IT2a', it)):
        cov_, pg, cs, lg = rc.analyze((zl[0], f[1]), (zl[0], f[1]), rc.PASS2)
        rec('real %s self-copy has zero disagreements' % name, sum(v[2] + v[3] for v in pg.values()) == 0 and len(pg) > 0)
    cov_a, pg_a, cs_a, lg_a = rc.analyze(zl, it, rc.PASS2)
    cov_b, pg_b, cs_b, lg_b = rc.analyze((zl[0], it[1]), (zl[0], zl[1]), rc.PASS2)
    same = all(pg_a[p][:4] == pg_b[p][:4] for p in pg_a) and set(pg_a) == set(pg_b)
    rec('real reader swap (ZL page map kept) gives equal site and disagreement counts', same)
    rows = [(v[0], v[1], v[2] + v[3]) for _, v in sorted(pg_a.items()) if v[0] + v[1] > 0]
    dist, den = rc.convolve(rows)
    mean = Fraction(sum(x * w for x, w in dist.items()), den)
    var = Fraction(sum(x * x * w for x, w in dist.items()), den) - mean ** 2
    m0 = sum(Fraction(d * a, a + b) for a, b, d in rows)
    v0 = sum(Fraction(d * a * b * (a + b - d), (a + b) ** 2 * (a + b - 1)) for a, b, d in rows if a + b > 1)
    rec('real convolution mean equals sum of page means', mean == m0, '%.4f' % float(mean))
    rec('real convolution variance equals sum of page variances', var == v0, '%.4f' % float(var))
    rec('real convolution mass equals product of binomials', den == __import__('math').prod(comb(a + b, d) for a, b, d in rows))
    with open(os.path.join(out, 'controls.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['control', 'status', 'detail'])
        w.writerows(res)
    for r_ in res:
        print(*r_)
    if any(r_[1] == 'FAIL' for r_ in res):
        sys.exit(1)


main()
