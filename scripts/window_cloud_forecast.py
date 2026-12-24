"""Can types, one-off share and neighbor link tell a language from a no-message generator, once each
language is described by the spread of its 11,000-token windows? Exploratory forecast: no Voynich value is
computed, and only counts are printed, never a language's values.
Usage: python3.14 -B -s scripts/window_cloud_forecast.py"""
import gzip, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1787_lib as U  # noqa: E402
from uneven_spelling_forecast import uneven  # noqa: E402

K = 10
SETTINGS = [None] + [(p, n) for p in (.5, .7, .9) for n in (2, 3, 4, 6)]
GEN = Path(__file__).resolve().parent.parent / "results/t795/texts"
_words = {}


def words(name):
    if name not in _words:
        _words[name] = [tuple(w) for s in U.L.sentences(name) for w in s]
    return _words[name]


def window(seq, k):
    w = seq[k * U.NTOK:(k + 1) * U.NTOK]
    return [w[i:i + U.WIDTH] for i in range(0, len(w), U.WIDTH)] if len(w) == U.NTOK else None


def stat(lines, s, seed):
    x = U.measure(lines, random.Random(seed)) if s is None else uneven(lines, *s, seed)
    return (x["types"], x["one"], x["link"])


def cloud(name, s, ks):
    seq = words(name)
    return [stat(window(seq, k), s, 5000 + k) for k in ks]


def job(args):
    name, s = args
    n = len(words(name)) // U.NTOK
    return name, s, (cloud(name, s, range(K)) if n >= K else None)


def zmax(x, pts):
    m = [statistics.mean(p[i] for p in pts) for i in range(3)]
    sd = [statistics.stdev(p[i] for p in pts) for i in range(3)]
    return max(abs(x[i] - m[i]) / sd[i] for i in range(3))


def main():
    os.nice(0)
    lat = words("Latin")
    held = range(K, len(lat) // U.NTOK)
    cal = {}
    for s in (None, (.7, 4)):
        pts = cloud("Latin", s, range(K))
        cal[s] = sorted(zmax(stat(window(lat, k), s, 5000 + k), pts) for k in held)
    zstar = cal[(.7, 4)][int(.95 * len(cal[(.7, 4)])) - 1]
    cover_raw = sum(z <= zstar for z in cal[None]) / len(cal[None])
    print(f"Latin held-out windows {len(held)}; z* (95% of p .7 n 4 windows inside) {zstar:.2f}; "
          f"as-written windows inside their own spread {cover_raw:.0%}", flush=True)

    jobs = [(name, s) for name in U.languages() for s in SETTINGS]
    with ProcessPoolExecutor(2) as ex:
        clouds = {(n, s): c for n, s, c in ex.map(job, jobs, chunksize=4) if c}
    langs = sorted({n for n, _ in clouds})
    print(f"languages with {K} windows: {len(langs)} of {len(U.languages())}; clouds {len(clouds)}", flush=True)

    def inside(x):
        return [key for key, pts in clouds.items() if zmax(x, pts) <= zstar]

    gen = []
    for path in sorted(GEN.glob("seed*.txt.gz")):
        seq = [tuple(w) for line in gzip.open(path, "rt").read().splitlines() for w in line.split()]
        for k in range(len(seq) // U.NTOK):
            gen.append(stat(window(seq, k), None, 7000 + k))
    hits = [inside(x) for x in gen]
    print(f"generator windows {len(gen)}: inside at least one language cloud {sum(bool(h) for h in hits)}; "
          f"clouds containing each, median {statistics.median(map(len, hits))}, max {max(map(len, hits))}; "
          f"languages hit by any {len({n for h in hits for n, _ in h})}", flush=True)

    tgt = [stat(window(lat, k), (.7, 4), 9000 + k) for k in range(K, K + 10)]
    th = [inside(x) for x in tgt]
    print(f"Latin p .7 n 4 targets (held-out windows) {len(tgt)}: inside other clouds, median "
          f"{statistics.median(map(len, th))} of {len(clouds)}; languages, median "
          f"{statistics.median(len({n for n, _ in h}) for h in th)} of {len(langs)}")
    own = [stat(window(words(n), K), None, 9100) for n in langs if window(words(n), K)]
    print(f"each language's own window {K + 1}, as written, inside its own as-written cloud: "
          f"{sum(zmax(x, clouds[(n, None)]) <= zstar for x, n in zip(own, [n for n in langs if window(words(n), K)]))} of {len(own)}")


if __name__ == "__main__":
    main()
