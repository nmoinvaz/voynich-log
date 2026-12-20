"""T308: T307 (a) with a detrended score: residuals of a quadratic fit of the identical-word rate by lag, multiples of n vs other lags.
Usage: t308_cylinder2.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

MAXLAG, NS, T, SEEDS, NEG, PERIODS, VOCAB = 32, range(3, 16), 4.0, range(1, 6), 20, (5, 7, 12), 300

def voynich(repo, L):
    pages, last = [], None
    for lang, pg, w, *_ in zl_lines(repo):
        if lang != L: continue
        if pg != last: pages.append([]); last = pg
        pages[-1].append([tuple(x) for x in w])
    return pages

def profile(pages):
    hit, tot = [0] * (MAXLAG + 1), [0] * (MAXLAG + 1)
    for pg in pages:
        s = [w for ln in pg for w in ln]
        for d in range(1, MAXLAG + 1):
            for i in range(len(s) - d): hit[d] += s[i] == s[i + d]; tot[d] += 1
    return [hit[d] / tot[d] if tot[d] else 0.0 for d in range(MAXLAG + 1)]

def period_z(S):
    ds = list(range(2, MAXLAG + 1)); fit = quad_fit(ds, [S[d] for d in ds]); e = {d: S[d] - fit(d) for d in ds}; z = {}
    for n in NS:
        a = [e[d] for d in ds if d % n == 0]; b = [e[d] for d in ds if d % n]
        z[n] = (statistics.mean(a) - statistics.mean(b)) / ((statistics.stdev(b) or 1e-12) * (1 / len(a) + 1 / len(b)) ** .5)
    return z

def quad_fit(xs, ys):
    m = [[sum(x ** (i + j) for x in xs) for j in range(3)] + [sum(y * x ** i for x, y in zip(xs, ys))] for i in range(3)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(m[r][c])); m[c], m[piv] = m[piv], m[c]
        for r in range(3):
            if r != c: f = m[r][c] / m[c][c]; m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    k = [m[i][3] / m[i][i] for i in range(3)]
    return lambda x: k[0] + k[1] * x + k[2] * x * x

def cylinder(letters, layout, vocab, n, k, seed, mode):
    rnd = random.Random(seed); alpha = sorted(set(letters)); start = rnd.randrange(len(letters) // 2)
    disks = []
    for _ in range(n):
        e = rnd.sample(vocab, k * len(alpha)); disks.append({a: e[i * k:(i + 1) * k] for i, a in enumerate(alpha)})
    out, i, j = [], start, 0
    for page in layout:
        pg = []
        for m in page:
            ln = []
            for p in range(m):
                d = j % n if mode == "in turn" else p % n if mode == "reset each line" else rnd.randrange(n)
                ln.append(rnd.choice(disks[d][letters[i]])); i += 1; j += 1
            pg.append(ln)
        out.append(pg)
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); dl = Path(sys.argv[4])
    letters = "".join(pliny(dl, range(20, 28)))
    print(f"## T308: cylinder cipher with word-sized entries, detrended score (exploratory)\n\nPlaintext for controls: Pliny NH 20-27, {len(letters)} letters. Detection: z(n) > {T}.\n")
    print("### (a) Identical words at multiples of the disk count\n\n| Text | Language layout | Disks | Entries per letter | Runs | z(true n) > 4 | Max z over n 3-15 (mean) | Best n (most common) |\n|---|---|---:|---:|---:|---:|---:|---|")
    V, ok_pos, ok_neg = {}, [], []
    for L in "AB":
        pages = voynich(repo, L); layout = [[len(ln) for ln in pg] for pg in pages]
        vocab = [w for w, _ in Counter(w for pg in pages for ln in pg for w in ln).most_common(VOCAB)]
        def run(n, k, mode, seeds):
            zs = [period_z(profile(cylinder(letters, layout, vocab, n, k, s, mode))) for s in seeds]
            hits = [z[n] > T for z in zs] if mode != "random disk" else [max(z.values()) > T for z in zs]
            best = Counter(max(z, key=z.get) for z in zs).most_common(1)[0][0]
            return hits, statistics.mean(max(z.values()) for z in zs), best
        for mode, k, ns, seeds in (("in turn", 1, PERIODS, SEEDS), ("in turn", 3, PERIODS, SEEDS), ("reset each line", 1, PERIODS, SEEDS), ("random disk", 1, (7,), range(100, 100 + NEG))):
            for n in ns:
                hits, mz, best = run(n, k, mode, seeds)
                if mode == "in turn" and k == 1: ok_pos += hits
                if mode == "random disk": ok_neg += hits
                col = f"{sum(hits)}/{len(hits)}" if mode != "random disk" else f"{sum(hits)}/{len(hits)} (false alarms)"
                print(f"| Cylinder, disks {mode} | {L} | {n} | {k} | {len(hits)} | {col} | {mz:.2f} | {best} |", flush=True)
        S = profile(pages); z = period_z(S); V[L] = (S, z)
        print(f"| Voynich | {L} | ? | ? | 1 | - | {max(z.values()):.2f} | {max(z, key=z.get)} |", flush=True)
    pos, neg = sum(ok_pos) / len(ok_pos), 1 - sum(ok_neg) / len(ok_neg); ok = pos >= .9 and neg >= .9
    print(f"\n- Controls (positive detection {pos:.0%} >= 90%; negative quiet {neg:.0%} >= 90%): {'PASS' if ok else 'FAIL'}")
    hit = any(max(V[L][1].values()) > T for L in "AB")
    print("- Voynich -> " + (("supported" if hit else "refuted") if ok else "no verdict") + " (exploratory: the T307 run printed the Voynich lag curve)")
    for L in "AB":
        S, z = V[L]
        print(f"- Voynich {L} identical-word rate by lag (x1000): " + " ".join(f"{d}:{1000 * S[d]:.1f}" for d in range(1, MAXLAG + 1)))
        print(f"- Voynich {L} z by disk count: " + " ".join(f"{n}:{z[n]:+.2f}" for n in NS))

