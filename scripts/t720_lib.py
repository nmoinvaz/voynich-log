"""T720 shared pieces: scaled bar, item 10 bases and plants, cells. Plan: results/t720/plan.md.
Imports T692's loader, base, plant and calibration unchanged; items' core functions stay T389's (via t692_gate / t692_common)."""
import random, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t692_gate as GT  # noqa: E402  (reads sys.argv at import, as run by T692)
C, P, EL = GT.C, GT.P, GT.C.EL

NRUN, HITS = 20, 16
SEED6 = dict(neg=720000, half=721000, full=722000)
SEED10 = dict(base=720100, restore=721100, cal_base=720900, cal_restore=721900)
GROUPS = ["1", "2", "3", "5", "A-1"]
VERDICT_HANDS = ["1", "2", "3"]
CELLS10 = {"1A": ("1", "A"), "2B": ("2", "B"), "3A": ("3", "A"), "3B": ("3", "B"), "5B": ("5", "B"), "A-1A": ("A-1", "A")}
VERDICT_CELLS10 = {"1": "1A", "2": "2B", "3": "3B"}
LOGGED = dict(peak=.0529, z0=7.1, A=.7768, B=.8099)


def pct95(xs):
    s = sorted(xs); pos = .95 * (len(s) - 1); lo = int(pos)
    return s[lo] if lo + 1 >= len(s) else s[lo] + (pos - lo) * (s[lo + 1] - s[lo])


def cell_words(L, layout):
    return [tuple(w) for l in L if l[0] == layout for w in l[2] if len(w) >= 2]


def value10(ws): return EL.windows(ws, random.Random(EL.SEED))


def shuffle_words(ws, seed):
    r = random.Random(seed); out = []
    for w in ws:
        l = list(w); r.shuffle(l); out.append(tuple(l))
    return out


def restore(orig, shuf, q, seed):
    r = random.Random(seed); return [o if r.random() < q else s for o, s in zip(orig, shuf)]


def calibrate10(ws, nbase=5, steps=14):
    """q whose mean planted value over nbase bases is halfway between the mean base value and the real value."""
    real = value10(ws); bases = [shuffle_words(ws, SEED10["cal_base"] + i) for i in range(nbase)]
    b = statistics.mean(value10(x) for x in bases); target = (b + real) / 2
    def planted(q): return statistics.mean(value10(restore(ws, x, q, SEED10["cal_restore"] + i)) for i, x in enumerate(bases))
    lo, hi, best = 0., 1., None
    for _ in range(steps):
        mid = (lo + hi) / 2; v = planted(mid)
        if best is None or abs(v - target) < best[0]: best = (abs(v - target), mid, v)
        if v < target: lo = mid
        else: hi = mid
    return dict(q=best[1], planted=best[2], base=b, real=real, target=target, base_sd=statistics.pstdev(value10(x) for x in bases),
                ok=abs(best[2] - target) <= .10 * target)
