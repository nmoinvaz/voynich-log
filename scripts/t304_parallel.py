"""T304: did the scribe read his source page in step with his own? Relative line height of exact word matches between pages written together vs far apart.
Usage: t304_parallel.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t282_sheets import load, FIRST, SECOND  # noqa: E402
from t295_common import Scribe, to_pages  # noqa: E402

TOPN, FARCAP, REPS, BLOCK, FARGAP, SCAN = 30, 3000, 2000, 4, 20, 0.1

def fabriquer_scan(F1, mise_en_page, reserve, R, graine, v, L, scan):
    """t289_fuse.fabriquer (J = 0) with one change: a previous-page fallback reads at the writer's own relative position, sd scan."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    for lignes in mise_en_page:
        page = []; ecrits = []; fil = None; tot = sum(lignes)
        for n in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne)
                u = r.random(); src = None; variante = False
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R.get("suite", 0.0):
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; k = min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1)))); src = h[k]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = max(0, len(ecrits) - 1 - int(r.expovariate(1 / L))); src = ecrits[fil]
                if src is None:
                    if prev and r.random() < v:
                        k = int(((len(ecrits) + 0.5) / tot + r.gauss(0, scan)) * len(prev)); src = prev[min(len(prev) - 1, max(0, k))]
                    else: src = r.choices(mots_r, poids)[0]
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r)
                if ligne and r.random() < R.get("accord", 0.0):
                    p = ligne[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R.get("coupure", 0.0):
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            ligne.append(w[:k]); ecrits.append(w[:k]); w = g; break
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages

def tokens(lines, top):
    N = len(lines); return [(w, (i + .5) / N) for i, (ws, ps) in enumerate(lines) if not ps for w in ws if w not in top]

def pair_sum(ta, ib):
    s = n = 0
    for w, r in ta:
        if w in ib: s += sum(abs(r - x) for x in ib[w]) / len(ib[w]); n += 1
    return s, n

def index(t):
    d = defaultdict(list)
    for w, r in t: d[w].append(r)
    return d

def score(near_units, far_units, seed=11):
    """units: list of (sum, n). Returns near - far mean |delta| with 95% CI."""
    def m(us): s = sum(a for a, _ in us); n = sum(b for _, b in us); return s / n
    obs = m(near_units) - m(far_units); rnd = random.Random(seed); bs = []
    for _ in range(REPS): bs.append(m(rnd.choices(near_units, k=len(near_units))) - m(rnd.choices(far_units, k=len(far_units))))
    bs.sort(); return obs, bs[int(.025 * REPS)], bs[int(.975 * REPS) - 1], m(near_units), m(far_units), sum(n for _, n in near_units)

def scribe_units(page_sets, seed=13):
    near, far = [], []; rnd = random.Random(seed)
    for pages in page_sets:
        top = {w for w, _ in Counter(w for pg in pages for ws, _ in pg for w in ws).most_common(TOPN)}
        T = [tokens(pg, top) for pg in pages]; I = [index(t) for t in T]
        for b0 in range(0, len(pages) - BLOCK + 1, BLOCK):
            s = n = 0
            for a in range(b0, b0 + BLOCK):
                for b in range(a + 1, b0 + BLOCK): x, y = pair_sum(T[a], I[b]); s += x; n += y
            if n: near.append((s, n))
        fp = [(a, b) for a in range(len(pages)) for b in range(a + FARGAP, len(pages))]; fp = rnd.sample(fp, min(FARCAP // len(page_sets), len(fp)))
        far += [u for u in (pair_sum(T[a], I[b]) for a, b in fp) if u[1]]
    return near, far

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); _, info, _, _ = load(repo)
    lines = {"A": defaultdict(list), "B": defaultdict(list)}
    for lang, pg, w, start, _ in zl_lines(repo):
        if lang in lines: m = re.match(r"f(\d+)([rv])", pg); lines[lang][(int(m[1]), m[2])].append(([tuple(x) for x in w], start))
    V = {}
    for L, pages in lines.items():
        top = {w for w, _ in Counter(w for pg in pages.values() for ws, _ in pg for w in ws).most_common(TOPN)}
        T = {k: tokens(v, top) for k, v in pages.items()}; I = {k: index(t) for k, t in T.items()}
        sheet = defaultdict(list)
        for k in pages:
            h = info.get(k, {})
            if "B" in h and h.get("F", "") in FIRST + SECOND: sheet[(h["Q"], h["B"])].append(k)
        near = []
        for ks in sheet.values():
            s = n = 0
            for i, a in enumerate(ks):
                for b in ks[i + 1:]: x, y = pair_sum(T[a], I[b]); s += x; n += y
            if n: near.append((s, n))
        fp = [(a, b) for a in pages for b in pages if a < b and info.get(a, {}).get("Q") != info.get(b, {}).get("Q")]; fp = random.Random(17).sample(fp, min(FARCAP, len(fp)))
        V[L] = (near, [u for u in (pair_sum(T[a], I[b]) for a, b in fp) if u[1]])
    sc = Scribe(repo); fil, pla = [], []
    for seed in (21, 22, 23):
        fil.append(to_pages(sc.eva(seed))); pla.append(to_pages(fabriquer_scan(sc.F1, sc.mep, sc.res, sc.best, seed, 0.8, 60, SCAN)))
        print(f"scribe seed {seed} ready", file=sys.stderr, flush=True)
    texts = [("Voynich A+B", (V["A"][0] + V["B"][0], V["A"][1] + V["B"][1])), ("Voynich A", V["A"]), ("Voynich B", V["B"]),
             ("FILLER (scribe, random previous-page position, seeds 21-23)", scribe_units(fil)), (f"PLANTED (scribe reads previous page in step, sd {SCAN})", scribe_units(pla))]
    print(f"## T304: did the scribe read his source page in step with his own? (mean |relative line height difference| of exact matches, words outside the top {TOPN}, paragraph first lines skipped)\n")
    print("| Text | Near units | Matched tokens (near) | Near mean | Far mean | Near minus far (95% CI) |\n|---|---:|---:|---:|---:|---|")
    res = {}
    for name, (near, far) in texts:
        o, lo, hi, nm, fm, nt = score(near, far); res[name] = (o, lo, hi)
        print(f"| {name} | {len(near)} | {nt} | {nm:.4f} | {fm:.4f} | {o:+.4f} ({lo:+.4f} to {hi:+.4f}) |", flush=True)
    f = res["FILLER (scribe, random previous-page position, seeds 21-23)"]; p = res[f"PLANTED (scribe reads previous page in step, sd {SCAN})"]; v = res["Voynich A+B"]
    ok = f[1] <= 0 <= f[2] and p[2] < 0
    print(f"\n- Controls (FILLER includes 0: {f[1]:+.4f} to {f[2]:+.4f}; PLANTED below 0: {p[2]:+.4f}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich A+B {v[0]:+.4f} ({v[1]:+.4f} to {v[2]:+.4f}) -> " + (("supported" if v[2] < 0 else "reversed" if v[1] > 0 else "not supported") if ok else "no verdict"))
