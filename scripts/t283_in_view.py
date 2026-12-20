"""T283: S79 v3 scribe copying from what is in view (previous page in place of the fixed pool), layout B.
Usage: t283_in_view.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t275_scalefree import SEPS  # noqa: E402
from t280_s79_pages import row  # noqa: E402

VS = (0.0, 0.5, 0.9, 1.0)

def fabriquer(F1, mise_en_page, reserve, R, graine, v):
    """S79 fabriquer.fabriquer with one change: the fallback source is the previous page with probability v."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    for lignes in mise_en_page:
        page = []; ecrits = []; fil = None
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
                    fil = r.randrange(len(ecrits)); src = ecrits[fil]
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
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1, fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    sys.argv = argv; R = json.loads((fab / "REGLAGES3.json").read_text()); INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B")
    print("## T283: S79 v3 scribe copying from what is in view (previous page instead of the fixed pool), B\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | " + " | ".join(str(s) for s in SEPS[:9]) + " | Rise 384 -> 6144 |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B (ZL, S79 loader)", V); sh = list(V); random.Random(3).shuffle(sh); rs = row("Voynich B, page order shuffled", sh)
    mep, res, VOC = F2.section("B", R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(res)); out, miss = {}, {}
    for v in VS:
        for g in (11, 12, 13):
            p = fabriquer(F1, mep, res, R, g, v); out[(v, g)] = row(f"v {v}, seed {g}", p)
            m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
            m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
            miss[(v, g)] = F2.note(m, INT)[0]
    print("\n| v | S79 misses per seed (of 13) | Mean | Most often missed |\n|---:|---|---:|---|")
    for v in VS:
        ms = [miss[(v, g)] for g in (11, 12, 13)]; c = {}
        for m in ms:
            for k in m: c[k] = c.get(k, 0) + 1
        print(f"| {v} | {', '.join(str(len(m)) for m in ms)} | {statistics.mean(len(m) for m in ms):.1f} | {', '.join(f'{k} ({n}/3)' for k, n in sorted(c.items(), key=lambda x: -x[1])[:5]) or '-'} |")
    ok = rv["rise"] >= .15 and abs(rs["rise"]) < .07; o = [out[(1.0, g)] for g in (11, 12, 13)]
    pv = sum(abs(r["style"] - rv["style"]) <= .25 * rv["style"] and r["share"] >= .85 for r in o); sd = sum(r["rise"] >= .5 * rv["rise"] for r in o)
    mm = statistics.mean(len(miss[(1.0, g)]) for g in (11, 12, 13))
    print(f"\n- Control (Voynich rise {rv['rise']:+.2f} >= 0.15; shuffled {rs['rise']:+.2f}, |.| < 0.07): {'PASS' if ok else 'FAIL'}")
    print(f"- v = 1: page variation {pv}/3, slow drift {sd}/3, mean S79 misses {mm:.1f} -> "
          + (("supported" if pv >= 2 and sd >= 2 and mm <= 2 else "not supported") if ok else "no verdict"))
