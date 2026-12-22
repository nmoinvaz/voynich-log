"""T906 controls for the recount code. Usage: t906_controls.py IVTFF_DIR OUTDIR"""
import sys, os, itertools, random, math
IV, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], IV, OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t906_recount as R

rng = random.Random('906:controls')
res = []

# (a) brute force on random small lines
worst = worst_pi = worst_pp = 0.0
for t in range(200):
    n = rng.randint(3, 9)
    m = rng.randint(1, n)
    x = [rng.uniform(.3, 2.5) for _ in range(n)]
    Z = 0.0
    dist = [0.0] * (max(m - 1, 0) + 1)
    pi = [0.0] * n
    pp = [0.0] * (n - 1)
    for S in itertools.combinations(range(n), m):
        wgt = 1.0
        for i in S:
            wgt *= x[i]
        Z += wgt
        k = sum(1 for a, b in zip(S, S[1:]) if b == a + 1)
        dist[k] += wgt
        for i in S:
            pi[i] += wgt
        for i in range(n - 1):
            if i in S and i + 1 in S:
                pp[i] += wgt
    d2 = R.pair_dist(x, m); p2 = R.incl_probs(x, m); q2 = R.pair_incl(x, m)
    worst = max(worst, max(abs(a / Z - b) for a, b in zip(dist, d2)))
    worst_pi = max(worst_pi, max(abs(a / Z - b) for a, b in zip(pi, p2)))
    worst_pp = max(worst_pp, max(abs(a / Z - b) for a, b in zip(pp, q2)))
res.append(('a_pair_dist_vs_bruteforce_max_abs_err', worst))
res.append(('a_inclusion_vs_bruteforce_max_abs_err', worst_pi))
res.append(('a_pair_inclusion_vs_bruteforce_max_abs_err', worst_pp))

fl = R.read_first_lines(os.path.join(IV, 'ZL3b-n.txt'))
recs = R.prep(fl, 'pf')
r = R.run(recs)
res.append(('b_fit_max_rel_miss_per_fifth', r['fitrel']))
tot = r['tot']
mu = sum(k * v for k, v in enumerate(tot))
var = sum(k * k * v for k, v in enumerate(tot)) - mu * mu
res.append(('c_convolution_mean_minus_sum_of_line_means', mu - r['mu_sum']))
res.append(('c_convolution_var_minus_sum_of_line_vars', var - r['var_sum']))
res.append(('c_convolution_total_mass_minus_1', sum(tot) - 1))

# (d) Monte Carlo from the fitted null: sequential exact conditional sampling
w = r['w']
mg = random.Random(906)
models = []
for rc in recs:
    n = rc['n']; m = sum(rc['marks'])
    x = [w[R.binof(i, n)] for i in range(n)]
    pre, suf = R._pre_suf(x, m)
    models.append((n, m, x, suf))
N = 20000
cnt = []
for t in range(N):
    A = 0
    for n, m, x, suf in models:
        left = m
        prev = False
        for i in range(n):
            if left == 0:
                break
            pin = x[i] * suf[i + 1][left - 1] / suf[i][left]
            if mg.random() < pin:
                if prev:
                    A += 1
                prev = True
                left -= 1
            else:
                prev = False
    cnt.append(A)
mean = sum(cnt) / N
sd = math.sqrt(sum((c - mean) ** 2 for c in cnt) / N)
p_mc = sum(1 for c in cnt if c >= r['pairs']) / N
se = math.sqrt(max(p_mc * (1 - p_mc), 1e-9) / N)
res.append(('d_mc_mean_vs_exact_expected', '%.3f vs %.3f' % (mean, r['expected'])))
res.append(('d_mc_sd_vs_exact_sd', '%.3f vs %.3f' % (sd, r['sd'])))
res.append(('d_mc_p_vs_exact_p', '%.5f (se %.5f) vs %.6f' % (p_mc, se, r['p'])))
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'controls.csv'), 'w') as f:
    f.write('control,value\n')
    for a, b in res:
        f.write('%s,%s\n' % (a, b))
        print(a, b)
