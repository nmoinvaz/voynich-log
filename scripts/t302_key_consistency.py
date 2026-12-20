"""T302: does each first glyph shift the rest of its line the same way across the book? Split-half consistency of indicator deviations.
Usage: t302_key_consistency.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t253_pages import features  # noqa: E402
from t295_common import voynich_pages, Scribe, to_pages  # noqa: E402
from t296_indicator import plant  # noqa: E402

MINWORDS, MINLINES, PERMS = 6, 10, 2000

def prepare(pages):
    """-> list of pages, each a list of (indicator, standardized deviation vector)"""
    lines = [[(ws[0][0], ws[2:-1]) for ws, ps in pg if len(ws) >= MINWORDS and not ps] for pg in pages]
    lines = [ls for ls in lines if len(ls) >= 2]
    F = list(features([w for ls in lines for _, r in ls for w in r]).values()); out = []
    for ls in lines:
        vals = [[sum(f(w) for w in r) / len(r) for f in F] for _, r in ls]; nw = [len(r) for _, r in ls]
        pm = [sum(n * v[j] for n, v in zip(nw, vals)) / sum(nw) for j in range(len(F))]
        out.append([(g, [v[j] - pm[j] for j in range(len(F))]) for (g, _), v in zip(ls, vals)])
    sd = [statistics.pstdev([d[j] for pg in out for _, d in pg]) or 1.0 for j in range(len(F))]
    return [[(g, [x / s for x, s in zip(d, sd)]) for g, d in pg] for pg in out]

def consistency(pages, inds=None):
    half = len(pages) // 2; acc = [defaultdict(lambda: None), defaultdict(lambda: None)]; cnt = [defaultdict(int), defaultdict(int)]
    for h, part in ((0, pages[:half]), (1, pages[half:])):
        for pg, gs in part:
            for (_, d), g in zip(pg, gs):
                a = acc[h][g]; acc[h][g] = list(d) if a is None else [x + y for x, y in zip(a, d)]; cnt[h][g] += 1
    keep = [g for g in cnt[0] if cnt[0][g] >= MINLINES and cnt[1][g] >= MINLINES] if inds is None else inds
    xs, ys = [], []
    for g in keep:
        if not cnt[0][g] or not cnt[1][g]: continue
        xs += [x / cnt[0][g] for x in acc[0][g]]; ys += [y / cnt[1][g] for y in acc[1][g]]
    return (statistics.correlation(xs, ys) if len(xs) > 2 else float("nan")), keep

def test(pages, seed=7):
    base = [(pg, [g for g, _ in pg]) for pg in pages]; r, keep = consistency(base); rnd = random.Random(seed); ge = 0
    for _ in range(PERMS):
        perm = []
        for pg, gs in base: gs = gs[:]; rnd.shuffle(gs); perm.append((pg, gs))
        ge += consistency(perm, keep)[0] >= r - 1e-12
    return r, (ge + 1) / (PERMS + 1), keep, sum(len(pg) for pg in pages)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); S = Scribe(repo)
    fil, pla = [], []
    for seed in (21, 22, 23):
        e = S.eva(seed); fil += to_pages(e); pla += to_pages(plant(e, seed))
    texts = (("Voynich A", voynich_pages(repo, "A")), ("Voynich B", voynich_pages(repo, "B")), ("FILLER (scribe, seeds 21-23)", fil), ("PLANTED (per-line key)", pla))
    print("## T302: does each first glyph shift the rest of its line the same way across the book? (split-half r of indicator deviations, words 3..n-1, paragraph first lines excluded)\n")
    print("| Text | Lines | Indicators (>= 10 lines per half) | Split-half r | p (one-sided) |\n|---|---:|---|---:|---:|")
    res = {}
    for name, pages in texts:
        r, p, keep, n = test(prepare(pages)); res[name] = (r, p)
        print(f"| {name} | {n} | {' '.join(''.join(g) for g in keep)} | {r:+.3f} | {p:.4f} |", flush=True)
    f, pl, a = res["FILLER (scribe, seeds 21-23)"], res["PLANTED (per-line key)"], res["Voynich A"]
    ok = f[1] >= .05 and pl[1] < .05
    print(f"\n- Controls (FILLER p >= .05: {f[1]:.4f}; PLANTED p < .05: {pl[1]:.4f}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich A r {a[0]:+.3f}, p {a[1]:.4f} -> " + (("key supported" if a[1] < .05 else "not supported") if ok else "no verdict"))
