"""T1759, seen after the score: what H1's uncentered mean product is made of. Method: results/t1759/README.md.

Each z is its block's mean m plus a rest e, and a pair's two pages share m, so the product is
m*m + m*(e_a + e_b) + e_a*e_b.

Usage: t1759_h1.py DL OUT
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1759_lag as s  # noqa: E402


def main(dl, out):
    keys, designs = s.read_corpus(dl)
    at = keys.index("H1")
    ms, twins = designs[at]
    z = s.z_over([(ms["pages"], s.t1736.build(ms, twins))])
    pool_in = [s.committed(out)[at][1:]]
    result = {}
    for lag in s.LAGS:
        pool = s.LagPool(pool_in, lag, perms=0)
        e = pool.centered(z)
        m = [a - b for a, b in zip(z, e)]
        a, b = pool.pairs
        n = len(a)
        result[str(lag)] = {
            "pairs": n,
            "block_means_squared": math.fsum(m[i] * m[j] for i, j in zip(a, b)) / n,
            "cross_term": math.fsum(m[i] * (e[i] + e[j]) for i, j in zip(a, b)) / n,
            "rest_product": math.fsum(e[i] * e[j] for i, j in zip(a, b)) / n,
        }
    result["block_means"] = [math.fsum(z[i] for i in block) / len(block) for block in pool.blocks]
    s.t.dump(out, "h1.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])
