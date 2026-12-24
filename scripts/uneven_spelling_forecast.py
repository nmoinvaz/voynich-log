"""Power forecast for uneven spellings (one main spelling per word with share p, the rest spread over n - 1
variants), on Latin only: no Voynich or other-language value is computed.
Usage: python3.14 -B -s scripts/uneven_spelling_forecast.py"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1787_lib as U  # noqa: E402

GRID = [(p, n) for p in (.5, .7, .9) for n in (2, 3, 4, 6)]
TRUE = (.7, 4)


def uneven(lines, p, n, seed):
    rng = random.Random(seed)
    pick = lambda: 0 if rng.random() < p else 1 + rng.randrange(n - 1)
    return U.measure([[w + (pick(),) for w in l] for l in lines], rng)


def setting(lines, p, n):
    return U.median([uneven(lines, p, n, s) for s in U.SEEDS])


def main():
    lat = U.lines_of("Latin")
    targets = [uneven(lat, *TRUE, s) for s in U.TARGET_SEEDS]
    raw = U.section(lat)
    print("targets:", [{k: round(v, 4) for k, v in t.items()} for t in targets])
    for p, n in GRID:
        x = setting(lat, p, n)
        hit = sum(U.match(x, t) for t in targets)
        print(f"p {p} n {n}: types {x['types']} one {x['one']:.4f} link {x['link']:.4f}; matches {hit} of 5 targets", flush=True)
    print(f"Latin as written: matches {sum(U.match(raw, t) for t in targets)} of 5 targets")
    runs = [uneven(lat, *TRUE, s) for s in U.SEEDS]
    t = U.tolerance(targets[0])
    print("seed spread at the true setting:", {k: round(max(r[k] for r in runs) - min(r[k] for r in runs), 4) for k in U.STATS},
          "tolerance:", {k: round(v, 4) for k, v in t.items()})


if __name__ == "__main__":
    main()
