"""T298: line key within one paragraph, dropping line pairs that share a two-word run; words 3..n, no paragraph first lines.
Usage: t298_indicator3.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t282_sheets import Dist  # noqa: E402
from t295_common import voynich_pages, Scribe, to_pages  # noqa: E402
from t295_hidden import boot  # noqa: E402

MINWORDS, P = 7, .3
BUCKETS = ((1, 1), (2, 3), (4, 10 ** 6))
RULES = (lambda w: w.replace("e", "ee"), lambda w: w.replace("ch", "sh"), lambda w: w.replace("o", "a"), lambda w: w[:-1] + "dy" if w.endswith("y") and not w.endswith("dy") else w)

def sums(pages, dist, L):
    """per page: {(same, bucket): [sum D, n]}"""
    out = []
    for pg in pages:
        par, pid = [], -1
        for ws, ps in pg: pid += bool(ps) or pid < 0; par.append(pid)
        ls = [(i, ws[0][0], ws[2:], par[i], {tuple(ws[n:n + 2]) for n in range(len(ws) - 1)}) for i, (ws, ps) in enumerate(pg) if len(ws) >= MINWORDS and not ps]; t = defaultdict(lambda: [0.0, 0])
        for a in range(len(ls)):
            for b in range(a + 1, len(ls)):
                (i, x, ra, pa, ba), (j, y, rb, pb, bb) = ls[a], ls[b]
                if pa != pb or ba & bb: continue
                k = next(n for n, (lo, hi) in enumerate(BUCKETS) if lo <= j - i <= hi)
                c = t[(x == y, k)]; c[0] += dist(L, ra, rb); c[1] += 1
        out.append(t)
    return out

def delta(tabs, idx):
    S = defaultdict(lambda: [0.0, 0])
    for i in idx:
        for k, (s, n) in tabs[i].items(): S[k][0] += s; S[k][1] += n
    num = den = 0.0
    for b in range(len(BUCKETS)):
        s1, n1 = S[(True, b)]; s0, n0 = S[(False, b)]
        if n1 and n0: num += n1 * (s1 / n1 - s0 / n0); den += n1
    return num / den if den else float("nan")

def plant(eva_pages, seed):
    rnd = random.Random(seed); ind = sorted({ln[0][0] for pg in eva_pages for ln in pg if ln and ln[0]}); rule = {g: RULES[i % 4] for i, g in enumerate(ind)}; out = []
    for pg in eva_pages:
        npg = []
        for ln in pg:
            if not ln or not ln[0]: npg.append(ln); continue
            f = rule[ln[0][0]]; npg.append([ln[0]] + [f(w) if w and rnd.random() < P else w for w in ln[1:]])
        out.append(npg)
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); S = Scribe(repo)
    V = {L: voynich_pages(repo, L) for L in "AB"}; fil, pla = [], []
    for seed in (21, 22, 23):
        e = S.eva(seed); fil += to_pages(e); pla += to_pages(plant(e, seed))
    texts = (("Voynich B", "B", V["B"]), ("Voynich A", "A", V["A"]), ("FILLER (scribe, seeds 21-23)", "B", fil), ("PLANTED (per-line key)", "B", pla))
    print("## T298: line key within one paragraph, no shared two-word runs, words 3..n, no paragraph first lines (same-indicator minus different-indicator, matched line distance)\n")
    print("| Text | Lines >= 6 words | Same-indicator pairs | Delta (95% CI) |\n|---|---:|---:|---|")
    res = {}
    for name, L, pages in texts:
        dist = Dist({L: [[w for ws, _ in pg for w in ws] for pg in pages]}); tabs = sums(pages, dist, L)
        m, lo, hi = boot(lambda u: delta(tabs, u), list(range(len(tabs)))); res[name] = (m, lo, hi)
        nl = sum(len(ws) >= MINWORDS and not ps for pg in pages for ws, ps in pg); ns = sum(n for t in tabs for (same, _), (_, n) in t.items() if same)
        print(f"| {name} | {nl} | {ns} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |", flush=True)
    f, p, v = res["FILLER (scribe, seeds 21-23)"], res["PLANTED (per-line key)"], res["Voynich A"]
    ok = f[1] <= 0 <= f[2] and p[2] < 0
    print(f"\n- Controls (FILLER includes 0: {f[1]:+.3f} to {f[2]:+.3f}; PLANTED below 0: {p[2]:+.3f}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich A {v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f}) -> " + (("key supported in A" if v[2] < 0 else "reversed" if v[1] > 0 else "explained by paragraph style or copied runs") if ok else "no verdict"))
