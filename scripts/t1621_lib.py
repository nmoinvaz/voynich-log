"""T1621: shared loaders and the within-page label test. No committed script is edited."""
import contextlib, inspect, random, sys, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
NDRAW, SEED, GALLOWS = 10000, 1621, "ktpf"


@contextlib.contextmanager
def argv(*args):
    """Several repo modules read sys.argv (REPO BIBLES WORK DL) when imported."""
    old, sys.argv = sys.argv, ["t1621", *map(str, args)]
    try:
        yield
    finally:
        sys.argv = old


def shares(pages):
    """pages: list of flag lists, the title word's first. Returns (title share, opener share)."""
    n, m = len(pages), sum(len(p) - 1 for p in pages)
    t = sum(p[0] for p in pages)
    return t / n, (sum(map(sum, pages)) - t) / m


def test(pages, keep_title=True):
    """One-sided p for the title share minus the opener share. keep_title=False is the literal
    reading of the issue, where the label always moves to a later opener."""
    r = random.Random(SEED); low = 0 if keep_title else 1
    observed = sum(p[0] for p in pages); hits = 0
    for _ in range(NDRAW):
        # the flag total is fixed, so the statistic rises with the title count alone
        hits += sum(p[r.randrange(low, len(p))] for p in pages) >= observed
    a, b = shares(pages)
    return dict(pages=len(pages), openers=sum(len(p) - 1 for p in pages), title_odd=observed,
                opener_odd=sum(map(sum, pages)) - observed, title=a, opener=b, stat=a - b, p=(1 + hits) / (NDRAW + 1))


def line(name, r):
    return (f"| {name} | {r['pages']} | {r['openers']} | {r['title_odd']} ({r['title']:.1%}) | "
            f"{r['opener_odd']} ({r['opener']:.1%}) | {100 * r['stat']:+.1f} | {r['p']:.2g} |")


HEAD = ("| Set | Pages | Openers | Odd title words | Odd openers | Difference, points | p |\n"
        "|---|---:|---:|---:|---:|---:|---:|")
