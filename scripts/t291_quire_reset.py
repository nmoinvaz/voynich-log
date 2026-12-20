"""T291: does a fresh quire restart from the master list? Page oddness by position in quire, Voynich vs scribe controls.
Usage: t291_quire_reset.py REPO BIBLES WORK DL"""
import json, os, random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t253_pages import features  # noqa: E402
from t282_sheets import load, MINW, boot  # noqa: E402
from t289_fuse import BEST  # noqa: E402

def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None, J=0.0, resets=frozenset()):
    """S79 fabriquer.fabriquer with two changes: in-page copies come from L words back on average (None = uniform), and the fallback is the previous page with probability v."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    for pi, lignes in enumerate(mise_en_page):
        if pi in resets: prev = []
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []; pend = None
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
                    fil = r.randrange(len(ecrits)) if L is None else max(0, len(ecrits) - 1 - int(r.expovariate(1 / L))); src = ecrits[fil]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < v else r.choices(mots_r, poids)[0]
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
                if pend is not None: w = pend + w; pend = None
                elif J and j < n - 1 and r.random() < J: pend = w; continue
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages


def oddness(pages):
    """pages: list of (group, rank_key, words). Returns {group: [(rank_key, oddness)]}."""
    allw = [w for _, _, p in pages for w in p]; F = list(features(allw).values()); out = defaultdict(list)
    stats = []
    for f in F:
        xs = [f(w) for w in allw]; m = sum(xs) / len(xs); v = statistics.pvariance(xs)
        if v > 1e-12: stats.append((f, m, v))
    for g, k, p in pages:
        out[g].append((k, statistics.mean((sum(f(w) for w in p) / len(p) - m) ** 2 / (v / len(p)) for f, m, v in stats)))
    return out

def contrast(groups):
    diffs, slopes = [], []
    for g, xs in groups.items():
        if len(xs) < 4: continue
        xs = sorted(xs); od = [o for _, o in xs]; diffs.append(statistics.mean(od[2:]) - statistics.mean(od[:2]))
        r = list(range(len(od))); mr, mo = statistics.mean(r), statistics.mean(od)
        slopes.append(sum((a - mr) * (b - mo) for a, b in zip(r, od)) / sum((a - mr) ** 2 for a in r))
    return diffs, slopes

def line(name, diffs, slopes):
    m, lo, hi = boot(diffs); print(f"| {name} | {len(diffs)} | {m:+.2f} ({lo:+.2f} to {hi:+.2f}) | {sum(d > 0 for d in diffs)}/{len(diffs)} | {statistics.mean(slopes):+.3f} |", flush=True)
    return m, lo, hi

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    words, info, order, pos = load(repo); langs = {k: info[k].get("L", "?") for k in words}
    print("## T291: does a fresh quire restart from the master list? (oddness of later pages minus the first two, per quire)\n")
    print("| Text | Quire groups | Later - first two (95% CI) | Groups with later > first | Mean slope per page |\n|---|---:|---|---:|---:|")
    res = {}
    for L in ("A", "B"):
        pg = [((info[k]["Q"], L), pos[k][1], words[k]) for k in order if langs[k] == L and len(words[k]) >= MINW]
        res[L] = contrast(oddness(pg))
    res["A+B"] = (res["A"][0] + res["B"][0], res["A"][1] + res["B"][1])
    out = {f"Voynich {k}": line(f"Voynich {k}", *res[k]) for k in ("A+B", "A", "B")}
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3, commun  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    raw = [p for p in commun.lire_ivtff(os.path.join(F3.B.RACINE, "voynich_20261028/data", "ZL3b-n.txt")) if p["langue"] == "B"]
    kept = [p["folio"] for p in raw if len([n for n in (len([w for w in l if w]) for l in p["lignes"]) if n]) >= 2]
    mep, res_, _ = F2.section("B", BEST["reserve"]); assert len(kept) == len(mep)
    H = headers(repo); q = [H.get(f, {}).get("Q", "?") for f in kept]; resets = frozenset(i for i in range(1, len(q)) if q[i] != q[i - 1])
    for name, rs in (("RESET (control)", resets), ("CONTINUOUS (control)", frozenset())):
        D, S = [], []
        for g in (21, 22, 23):
            p = fabriquer(F1, mep, res_, BEST, g, 0.8, 60, 0.0, rs); ranks = defaultdict(int); pg = []
            for i, page in enumerate(p):
                ws = [tuple(vx.glyphs(w)) for l in page for w in l if w]
                if len(ws) >= MINW: pg.append(((q[i], g), ranks[(q[i], g)], ws)); ranks[(q[i], g)] += 1
            d, s = contrast(oddness(pg)); D += d; S += s
        out[name] = line(name + ", seeds 21-23", D, S)
    rz, cz, v = out["RESET (control)"], out["CONTINUOUS (control)"], out["Voynich A+B"]
    ok = rz[1] > 0 and cz[1] <= 0 <= cz[2]
    print(f"\n- Controls (RESET CI above 0: {rz[1]:+.2f}; CONTINUOUS includes 0: {cz[1]:+.2f} to {cz[2]:+.2f}): {'PASS' if ok else 'FAIL'}; {len(resets)} quire starts in the B layout")
    print(f"- Voynich A+B: {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}) -> " + (("supported" if v[1] > 0 else "reversed" if v[2] < 0 else "not supported") if ok else "no verdict"))
