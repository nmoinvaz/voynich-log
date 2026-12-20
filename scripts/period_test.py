"""Period test for rotating-table schemes, rule fixed before running (2026-12-17).

Rotating tables (Trithemius' Polygraphia, chancery ciphers that alternate tables) spell a unit
differently depending on its position modulo n. Same-word repeats are then favored at lags that
are multiples of n. Measure: same-word ratio (page-shuffle baseline, 300-word pages) at lags 1-20.
Statistic for n = 2..5: mean log ratio at lags divisible by n minus mean log ratio at the other
lags. Uncertainty: 1,000 page bootstraps. Eight tests (n x A/B): a period counts only if the
0.3rd percentile of its bootstrap is above 0 (about 99.4% two-sided with Bonferroni).
Controls: Latin words through a 2-table and a 3-table rotating codebook (each word keeps its
spelling across tables with probability 0.5, else the table's own spelling) must show their period;
the same Latin page-shuffled must show none.
"""
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs  # noqa: E402

LAGS, PAGE, REPS = range(1, 21), 300, 1000


def page_counts(words):
    out = []
    for i in range(0, len(words) - PAGE + 1, PAGE):
        s = words[i:i + PAGE]; c = Counter(s); n = len(s)
        p = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        out.append([(sum(s[j] == s[j + k] for j in range(n - k)), p * (n - k)) for k in LAGS])
    return out


def period_stats(pages):
    r = [sum(p[i][0] for p in pages) / sum(p[i][1] for p in pages) for i in range(len(LAGS))]
    lr = [math.log(max(x, 1e-3)) for x in r]
    stats = {}
    for n in (2, 3, 4, 5):
        on = [lr[i] for i, k in enumerate(LAGS) if k % n == 0]
        off = [lr[i] for i, k in enumerate(LAGS) if k % n]
        stats[n] = sum(on) / len(on) - sum(off) / len(off)
    return stats, r


def test(name, words, seed=1):
    pages = page_counts(words)
    est, r = period_stats(pages)
    rng = random.Random(seed)
    boots = [period_stats([rng.choice(pages) for _ in pages])[0] for _ in range(REPS)]
    row = [name, len(pages)]
    found = []
    for n in (2, 3, 4, 5):
        b = sorted(x[n] for x in boots)
        lo, hi = b[int(0.003 * REPS)], b[int(0.997 * REPS) - 1]
        row.append(f"{est[n]:+.2f} [{lo:+.2f}, {hi:+.2f}]")
        if lo > 0:
            found.append(n)
    print(f"| {' | '.join(map(str, row))} | {', '.join(map(str, found)) or 'none'} |")
    print("|  | lags 1-20 | " + " ".join(f"{x:.2f}" for x in r) + " | | | | |")
    return found


def rotating(words, n, seed=4):
    rng = random.Random(seed)
    own = {}
    out = []
    for i, w in enumerate(words):
        t = i % n
        if (w, t) not in own:
            own[w, t] = w if rng.random() < 0.5 else f"{w}#{t}"
        out.append(own[w, t])
    return out


def shuffled(words, seed=9):
    rng, out = random.Random(seed), []
    for i in range(0, len(words), PAGE):
        p = words[i:i + PAGE]; rng.shuffle(p); out += p
    return out


if __name__ == "__main__":
    latin = rs.bible_words(rs.BIBLES / "Latin.xml")[:60_000]
    print("| Text | Pages | n=2 [99.4% CI] | n=3 | n=4 | n=5 | Period found |\n|---|---:|---|---|---|---|---|")
    c2 = test("Control: Latin, 2 rotating tables", rotating(latin, 2))
    c3 = test("Control: Latin, 3 rotating tables", rotating(latin, 3))
    c0 = test("Control: Latin, page-shuffled", shuffled(latin))
    ok = 2 in c2 and 3 in c3 and not c0
    print(f"\nControls {'pass' if ok else 'FAIL'}")
    if not ok:
        sys.exit("Control failed; Voynich not scored.")
    vy = rs.voynich_by_language()
    for L in "AB":
        test(f"Voynich {L}", vy[L])
