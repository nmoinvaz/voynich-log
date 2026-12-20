"""T313 (exploratory): which habit of the T287 near-the-pen scribe makes forms that are not Voynich B words? Seed 21.
Usage: t313_leak.py REPO BIBLES WORK DL"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
from t289_fuse import BEST
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3
F1.retoucher = LOCAL; sys.argv = argv
mep, res, VOC = F2.section("B", BEST["reserve"]); R = BEST
def fab_tag(graine, v=0.8, L=60):
    r = random.Random(graine); mots_r = [w for w, _ in res]; poids = [n for _, n in res]; out = []; prev = []
    for lignes in mep:
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne); u = r.random(); src = None; variante = False; tag = []
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R["suite"]: fil += 1; src = ecrits[fil]; tag.append("run copy")
                elif page and u < R["haut"]:
                    h = page[-1]; k = min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1)))); src = h[k]; tag.append("line above")
                elif ligne and u < R["haut"] + R["gauche"]: src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True; tag.append("left variant")
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]: fil = max(0, len(ecrits) - 1 - int(r.expovariate(1 / L))); src = ecrits[fil]; tag.append("page copy")
                if src is None:
                    if prev and r.random() < v: src = r.choice(prev); tag.append("prev page")
                    else: src = r.choices(mots_r, poids)[0]; tag.append("master list")
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r); tag.append("edit")
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r); tag.append("edit2")
                if ligne and r.random() < R["accord"]:
                    p = ligne[-1]; w0 = w
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                    if w != w0: tag.append("junction")
                if j == 0 and r.random() < R["marque_debut"]: w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w); tag.append("line-start mark")
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; tag.append("line-end mark"); break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w): ligne.append(w[:k]); ecrits.append(w[:k]); out.append((w[:k], tag + ["split head"])); w = g; tag = tag + ["split tail"]; break
                ligne.append(w); ecrits.append(w); out.append((w, tag))
            page.append(ligne)
        prev = ecrits
    return out
out = fab_tag(21); n = len(out); novel = [t for w, t in out if w not in VOC]
print(f"tokens {n}, not a Voynich B form {len(novel)/n:.1%}\n")
print("| Last habit applied | Share of tokens | Share not a B form | Share of all non-B tokens |\n|---|---:|---:|---:|")
last = collections.Counter(t[-1] for _, t in out); bad = collections.Counter(t[-1] for t in novel)
for k, c in last.most_common(): print(f"| {k} | {c/n:.1%} | {bad[k]/c:.1%} | {bad[k]/len(novel):.1%} |")
src = collections.Counter(t[0] for _, t in out); bads = collections.Counter(t[0] for t in novel)
print("\n| Source of the word | Share of tokens | Share not a B form |\n|---|---:|---:|")
for k, c in src.most_common(): print(f"| {k} | {c/n:.1%} | {bads[k]/c:.1%} |")
