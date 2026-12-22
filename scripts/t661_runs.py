"""Check adjacent opening runs against independent, pair-preserving trails."""
from collections import Counter
from fractions import Fraction
from math import sqrt
from pathlib import Path
from random import Random
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t661_sampler as trail
import t661_mass as mass
from t661_load import load
from t636_roles import row, table


def distributions(samplers):
    laws = []
    for sampler in samplers:
        local = mass.exact(sampler.p)
        if sampler.orders and local != Counter(t[0] for t in sampler.values):
            raise ValueError("exact count differs from enumeration")
        laws.append(local)
    suffix = [{0: 1}]
    for law in reversed(laws):
        c = Counter()
        for i, n in law.items():
            for j, m in suffix[-1].items():
                c[i+j] += n*m
        suffix.append(dict(c))
    return laws, suffix[::-1]


def plant(samplers, laws, suffix, target, rng):
    total = 0
    need = target
    for i, (s, law) in enumerate(zip(samplers, laws)):
        options = [(k, v*suffix[i+1].get(need-k, 0)) for k, v in law.items()]
        k = mass.weighted(options, rng)
        p = mass.conditioned(s, k, rng)
        total += s.check(p)[0]
        need -= k
    if total != target or need:
        raise ValueError("pooled run target missed")
    return total


def series(samplers, n, rng):
    result = np.zeros((n, 2), dtype=int)
    for s in samplers:
        if len(s.orders) == 1:
            result += s.values[0]
        elif s.orders:
            # Every selectable entry here has already passed the full invariant.
            ii = [rng.randrange(len(s.orders)) for _ in range(n)]
            result += np.asarray(s.values)[ii]
        else:
            result += np.array([s.generate(rng)[1] for _ in range(n)])
    return result


def tail(draws, x):
    return (1+np.count_nonzero(draws >= x))/(len(draws)+1)


def prepare(name, paras):
    samplers = [trail.Sampler(p) for p in paras]
    laws, suffix = distributions(samplers)
    pmf = suffix[0]
    total = sum(pmf.values())
    mu = Fraction(sum(k*n for k, n in pmf.items()), total)
    sd = sqrt(sum(n*(k-mu)**2 for k, n in pmf.items())/total)
    streams = [series(samplers, 5000, Random(seed)) for seed in (661, 1661)]
    draws = np.concatenate(streams)
    m1, m2 = [s[:, 0].mean() for s in streams]
    cors = [float(np.corrcoef(s[:-1, 0], s[1:, 0])[0, 1]) if s[:, 0].std() else 0 for s in streams]
    if sd and (max(map(abs, cors)) >= .08 or abs(m1-m2) >= 5*sd*sqrt(2/5000)
               or abs(draws[:, 0].mean()-float(mu)) >= 5*sd/100):
        raise ValueError("independent stream check failed")
    if not sd and not np.all(draws[:, 0] == float(mu)):
        raise ValueError("constant run statistic changed")
    row(name, len(paras), sum(len(s.orders) != 1 for s in samplers), sum(len(x)>1 for x in laws),
        sum(not s.orders for s in samplers), f"{float(mu):.4f}", f"{sd:.4f}", f"{m1:.4f}", f"{m2:.4f}",
        *(f"{r:+.4f}" for r in cors))
    sys.stdout.flush()
    return samplers, laws, suffix, mu, sd, draws


def calibrate(name, samplers, laws, suffix, mu, sd, draws):
    rng = Random(2661)
    pmf = suffix[0]
    goal = int(mu+26+Fraction(1, 2))
    target = max(k for k in pmf if k <= goal)
    null = series(samplers, 20, rng)[:, 0]
    planted = [plant(samplers, laws, suffix, target, rng) for _ in range(20)]
    hits = sum(tail(draws[:, 0], k) < .01 for k in planted)
    false = sum(tail(draws[:, 0], k) < .01 for k in null)
    effect = float(target-mu)
    z = effect/sd if sd else 0
    ok = hits >= 18 and false <= 1 and z >= 3
    row(name, min(pmf), max(pmf), goal, target, f"{effect:.3f}", f"{z:.3f}", hits, false,
        f"{tail(draws[:, 0], target):.6g}", "pass" if ok else "untestable")
    return ok


def measure(name, paragraphs, prepared):
    _, _, suffix, _, _, draws = prepared
    real = np.sum([trail.runs(p) for p in paragraphs], axis=0)
    pmf = suffix[0]
    exact = sum(n for k, n in pmf.items() if k >= real[0])/sum(pmf.values())
    ps = [tail(draws[:, i], value) for i, value in enumerate(real)]
    row(name, real[0], f"{draws[:,0].mean():.4f}", f"{ps[0]:.6g}", f"{exact:.6g}",
        real[1], f"{draws[:,1].mean():.4f}", f"{ps[1]:.6g}")
    return ps[0]


def main(repo, dl, mutation):
    print("# T661 · Opening runs with pair counts fixed\n")
    print("## Synthetic outgoing-list check\n")
    print("Length, orders, maximum absolute z, repeat fraction, attainable (triples, quadruples)\n")
    print("```")
    trail.synthetic(mutation)
    mass.verify(mutation)
    print("```")
    data = load(repo, dl)
    table("Two independent streams of 5,000 draws",
          "Reading Paragraphs Variable-order Variable-triples Rejection-sampled Exact-mean Exact-SD Mean1 Mean2 Corr1 Corr2")
    prepared = {name: prepare(name, paras) for name, paras in data.items()}
    table("Controls out of 20", "Reading Minimum Maximum Goal Planted Excess SDs Hits False Plant-p Status")
    ok = [calibrate(name, *values) for name, values in prepared.items()]
    if not all(ok):
        print("\nUntestable. No manuscript run counts scored.")
        raise SystemExit("run calibration failed")
    table("Run counts", "Reading Triples Expected p Exact-p Quadruples Expected p")
    tails = {name: measure(name, paras, prepared[name]) for name, paras in data.items()}
    primary = [tails[k] for k in ("ZL3b", "GC2a")]
    print("\n" + ("Runs." if max(primary) < .01 else "Pairs only." if min(primary) > .05 else "Mixed."))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
