"""Power forecast for replicating a language match on fresh 11,000-token windows, on Latin only.
Targets: Latin window 1 at p .7, n 4 (seeds 2787 to 2791); fresh windows 2 to 6 scored at the same setting.
Usage: python3.14 -B -s scripts/window_replication_forecast.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1787_lib as U  # noqa: E402
from uneven_spelling_forecast import uneven, setting  # noqa: E402


def window(name, k):
    words = [tuple(w) for s in U.L.sentences(name) for w in s][k * U.NTOK:(k + 1) * U.NTOK]
    assert len(words) == U.NTOK, (name, k, len(words))
    return [words[i:i + U.WIDTH] for i in range(0, len(words), U.WIDTH)]


def main():
    assert window("Latin", 0) == U.lines_of("Latin")
    targets = [uneven(window("Latin", 0), .7, 4, s) for s in U.TARGET_SEEDS]
    for k in range(1, 6):
        lat = window("Latin", k)
        x, raw = setting(lat, .7, 4), U.section(lat)
        hit = [U.match(x, t) for t in targets]
        print(f"window {k + 1}: p .7 n 4 types {x['types']} one {x['one']:.4f} link {x['link']:.4f}; "
              f"matches {sum(hit)} of 5 targets; as written matches {sum(U.match(raw, t) for t in targets)}", flush=True)


if __name__ == "__main__":
    main()
