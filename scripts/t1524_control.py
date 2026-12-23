"""T1524 control: does the interval cover a known kept share on synthetic verses?
Usage: t1524_control.py REPO BIBLES OUT DL"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1524_kept import BLOCK, block_draws, estimate, quantile, write_csv  # noqa: E402

K, VERSES, IN_VERSE, P_WITHIN, SETS, BOOTS, SHUFFLES = 24, 4000, 9, 0.15, 10, 100, 20
W = [1 / (i + 1) for i in range(K)]
W = [w / sum(W) for w in W]


def true_mi(p):
    """MI when the second letter is 7x mod K with chance p, and else drawn independently."""
    joint = [[W[x] * (p * (y == x * 7 % K) + (1 - p) * W[y]) for y in range(K)] for x in range(K)]
    col = [sum(r[y] for r in joint) for y in range(K)]
    return sum(v * math.log2(v / (W[x] * col[y])) for x, r in enumerate(joint) for y, v in enumerate(r) if v)


def p_for(kept):
    lo, hi = 0.0, P_WITHIN
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if true_mi(mid) < kept * true_mi(P_WITHIN) else (lo, mid)
    return mid


def draw(rng, n, p):
    xs = rng.choices(range(K), W, k=n); ys = rng.choices(range(K), W, k=n)
    return [(x, x * 7 % K if rng.random() < p else y) for x, y in zip(xs, ys)]


if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for truth in (0.5, 0.8):
        p = p_for(truth)
        for s in range(SETS):
            tag = f"t1524|control|{truth}|{s}"; rng = random.Random(tag)
            within = [(q, i // IN_VERSE // BLOCK) for i, q in enumerate(draw(rng, VERSES * IN_VERSE, P_WITHIN))]
            across = [(q, i // BLOCK if i // BLOCK == (i + 1) // BLOCK else None)
                      for i, q in enumerate(draw(rng, VERSES - 1, p))]
            n = VERSES // BLOCK
            ew, ea, reps = estimate(within, across, n, block_draws(n, BOOTS, tag), K, tag, 100, SHUFFLES,
                                    naive=False)
            kept = [r["ac"] / r["wi"] for r in reps]
            lo, hi = quantile(kept, 0.025), quantile(kept, 0.975)
            rows.append([truth, s, round(ea / ew, 6), round(lo, 6), round(hi, 6), int(lo <= truth <= hi)])
            print(*rows[-1], flush=True)
    write_csv(out / "control.csv", ["true_kept", "set", "kept", "lo", "hi", "covers"], rows)
