"""Bands set on real-text variation.

A text is described by the spread of its statistics over its own windows. A point is inside that spread when every
statistic lies within z* standard deviations of the spread's mean, with z* chosen so that a stated share of the
text's own held-out windows fall inside. Seed spread alone understates how far one text moves: in
results/window_cloud_forecast.md, Latin's neighbor link runs from .07 to .32 across windows at one setting.
Usage: python3.14 -B -s scripts/bands.py selftest"""
import random, statistics, sys


def windows(seq, size, width=None):
    """Consecutive windows of size tokens, cut into lines of width when given; a short tail is dropped."""
    out = []
    for k in range(len(seq) // size):
        w = seq[k * size:(k + 1) * size]
        out.append([w[i:i + width] for i in range(0, size, width)] if width else w)
    return out


def spread(points):
    """Mean and standard deviation of each statistic over a text's windows (2 or more)."""
    cols = list(zip(*points))
    return [statistics.mean(c) for c in cols], [statistics.stdev(c) for c in cols]


def zmax(x, sp):
    m, sd = sp
    return max(abs(a - b) / s if s else (0 if a == b else float("inf")) for a, b, s in zip(x, m, sd))


def calibrate(fit_points, held_points, coverage=.95):
    """The smallest z* that puts the stated share of held-out windows inside the fit windows' spread."""
    sp = spread(fit_points)
    z = sorted(zmax(x, sp) for x in held_points)
    return z[max(0, -(-int(coverage * 1000) * len(z) // 1000) - 1)]


def inside(x, sp, z):
    return zmax(x, sp) <= z


def selftest():
    r = random.Random(1)
    pts = [(r.gauss(10, 1), r.gauss(0, 2)) for _ in range(400)]
    z = calibrate(pts[:20], pts[20:])
    share = sum(inside(x, spread(pts[:20]), z) for x in pts[20:]) / 380
    assert .949 <= share <= .96, share
    assert not inside((30, 0), spread(pts[:20]), z)
    assert [len(w) for w in windows(list(range(25)), 10, 3)] == [4, 4]
    print(f"calibrated z* {z:.2f} covers {share:.1%} of held-out points; a far point is outside")


if __name__ == "__main__":
    {"selftest": selftest}[sys.argv[1]]()
