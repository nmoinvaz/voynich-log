"""T925 controls on my own recount code (t925_pass2). Writes results/t925/controls.csv; exits nonzero on failure."""
import sys, os, csv, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t925_pass2 as P
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/sprite/w528/results/t925'
rows = []
def chk(name, ok, detail=''):
    rows.append((name, 'pass' if ok else 'FAIL', detail))

C = dict(P.CONV)
w, pst, pen = P.tokenize("<%>o[a:y]l.{ch}e,x<->q'r.s?t.@123;a<$>", C)
chk('tokenize: alt, brace, comma, gap, apostrophe, ?, @code', w == ('oal', 'che', 'x', None, None, None), str(w))
chk('tokenize: pilcrow and end flags', pst and pen)
chk('glyph units', [len(P.TOK.findall(x)) for x in ('chsh', 'cthckh', 'qokeedy', 'cphfh', 'cfhy')] == [2, 2, 7, 3, 2])
chk('D toy', abs(P.dvals([dict(sizes=(5, 3, 3, 3))], 2.0)[0] - 1.0) < 1e-12)
chk('leaf grouping', P.leaf('f1r') == P.leaf('f1v') and P.leaf('f85r1') == P.leaf('f85r2') == P.leaf('f85v3')
    and P.leaf('f9r') != P.leaf('f90r') and P.leaf('f9r') != P.leaf('f19r') and P.leaf('fRos')[0] == 'UNRES')

toy = """<f1r>      <! $Q=A $P=A $L=A $H=1>
<f1r.1,@P0>       <%>ko.chol.daiin.chol.ok
<f1r.2,+P0>       chol.daiin.ol.shy.kor
<f1r.3,+P0>       daiin.chol.daiin.q?x.ok
<f1r.4,=P0>       xyzzy.chol.daiin.ol<$>
<f1r.5,*P0>       <%>ol.chol.daiin.ok.chol
<f1r.6,=P0>       chol.ok<$>
<f1v>      <! $Q=A $P=A $L=B $H=1>
<f1v.1,@P0>       <%>ko.chol.daiin.chol.ok
<f1v.2,=P0>       chol.ok<$>
<f2r>      <! $Q=A $P=A $L=A $H=1>
<f2r.1,@P0>       <%>ok.chol.daiin.ol.q?
<f2r.2,=P0>       chol.ok<$>
"""
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'toy.txt'); open(p, 'w').write(toy)
    blocks, vocab = P.read(C, 'A', p)
    recs = P.records(blocks, vocab, C)
got = [(r['page'], r['num'], r['start'], r['sizes']) for r in recs]
exp = [('f1r', 1, True, (2, 3, 5, 3, 2)), ('f1r', 2, False, (3, 5, 2, 2, 3)), ('f1r', 5, True, (2, 3, 5, 2, 3))]
chk('toy file: records, starts, unreadable-last, B page, guessed fragment, final line', got == exp, str(got))
# the variant ii filter
chk('toy file: variant ii drops paragraph first lines', [r['num'] for r in recs if not r['start']] == [2])

# bootstrap draw definition
sm = np.array([1.0, -3.0, 2.0, 5.0]); ct = np.array([2.0, 3.0, 1.0, 4.0])
rng = np.random.default_rng(663); ci, m = P.boot(sm, ct, 5, rng)
idx = np.random.default_rng(663).integers(0, 4, size=(5, 4))
chk('boot: draw equals weighted mean of drawn blocks', all(abs(m[i] - sm[idx[i]].sum() / ct[idx[i]].sum()) < 1e-12 for i in range(5)))
# degenerate interval
ci, _ = P.boot(np.array([2., 4., 6.]), np.array([1., 2., 3.]), 500, np.random.default_rng(1))
chk('boot: equal block means give a point interval', abs(ci[0] - 2) < 1e-12 and abs(ci[1] - 2) < 1e-12)
# four leaves of two pages each; exact binomial quantiles; leaves wider than pages
vals = [-1, -1, -1, -1, 1, 1, 1, 1]
recs8 = [dict(page=f'f{i}r', sizes=None) for i in range(1, 5) for _ in (0,)]
pages = [f'p{i}' for i in range(8)]
sums_p = np.array(vals, float); cnt_p = np.ones(8)
sums_l = np.array([-2., -2., 2., 2.]); cnt_l = np.full(4, 2.)
cip, _ = P.boot(sums_p, cnt_p, 40000, np.random.default_rng(7))
cil, _ = P.boot(sums_l, cnt_l, 40000, np.random.default_rng(7))
from math import comb
def exact(n):
    pm = {}
    for k in range(n + 1): pm[(2 * k - n) / n] = comb(n, k) / 2 ** n
    xs = sorted(pm); c = 0; out = {}
    for x in xs:
        c += pm[x]; out[x] = c
    return out
chk('toy: exact binomial 8 page draws gives +-.75, 4 leaf draws +-1, leaf wider',
    abs(cip[0] + .75) < 1e-9 and abs(cip[1] - .75) < 1e-9 and abs(cil[0] + 1) < 1e-9 and abs(cil[1] - 1) < 1e-9
    and exact(8)[-1.0] < .025 < exact(8)[-.75] and exact(4)[-1.0] > .025, f'{cip} {cil}')
# deliberate loss of one face
lost = np.array([-2., -2., 2., 2.]); lostc = np.array([2., 2., 2., 1.])
cl, _ = P.boot(lost, lostc, 40000, np.random.default_rng(7))
chk('mutation: losing a face changes the leaf draws (check trips)', not (abs(cl[0] + 1) < 1e-9 and abs(cl[1] - 1) < 1e-9))
# mean identity under identity draw
D = np.array([1., 2., 3., 4., 5.]); r5 = [dict(page=p) for p in 'aabbb']
k, s, c = P.sums(r5, D, lambda r: r['page'])
chk('unequal page weights: weighted mean equals line mean', abs(s.sum() / c.sum() - D.mean()) < 1e-12)

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'controls.csv'), 'w', newline='') as f:
    cw = csv.writer(f); cw.writerow(['control', 'result', 'detail']); cw.writerows(rows)
for r in rows: print(*r)
sys.exit(1 if any(r[1] == 'FAIL' for r in rows) else 0)
