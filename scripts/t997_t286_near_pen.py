"""T286: scribe copies from near the pen (recency-weighted page copying), previous page with probability v, else the master list; S79 v1 edits and settings, B.
Usage: t286_near_pen.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t275_scalefree import SEPS  # noqa: E402
from t280_s79_pages import row  # noqa: E402

def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None):
    """S79 fabriquer.fabriquer with two changes: in-page copies come from L words back on average (None = uniform), and the fallback is the previous page with probability v."""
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
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages


LS = (20, 60, 180, None)
VS = (0.7, 0.8, 0.9)
KEY = (24, 384, 6144)

def obj(r, t): return sum((r["cv"][s] - t["cv"][s]) ** 2 for s in SEPS[:9] if s in r["cv"] and s in t["cv"]) + ((r["style"] - t["style"]) / t["style"]) ** 2

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    R = json.loads((fab / "REGLAGES.json").read_text()); INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B")
    print("## T286: scribe copies from near the pen (recency L), previous page with probability v, else the master list; S79 v1 edits and settings, B\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | " + " | ".join(str(s) for s in SEPS[:9]) + " | Rise 384 -> 6144 |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B (ZL, S79 loader)", V); sh = list(V); random.Random(3).shuffle(sh); rs = row("Voynich B, page order shuffled", sh)
    mep, res, VOC = F2.section("B", R["reserve"])
    def misses(p):
        m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
        m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
        return F2.note(m, INT)[0]
    tgt = row("planted target L 60, v 0.8, seed 99", fabriquer(F1, mep, res, R, 99, 0.8, 60))
    grid = {(L, v): row(f"seed 11, L {L or 'uniform'}, v {v}", fabriquer(F1, mep, res, R, 11, v, L)) for L in LS for v in VS}
    rec = min(grid, key=lambda g: obj(grid[g], tgt)); fit = min(grid, key=lambda g: obj(grid[g], rv))
    okr = abs(LS.index(rec[0]) - 1) <= 1 and abs(VS.index(rec[1]) - 1) <= 1
    test = []
    for g in (12, 13, 14):
        p = fabriquer(F1, mep, res, R, g, fit[1], fit[0]); r = row(f"test seed {g}, L {fit[0] or 'uniform'}, v {fit[1]}", p); r["miss"] = misses(p); test.append(r)
    ok = rv["rise"] >= .15 and abs(rs["rise"]) < .07 and okr
    st = sum(abs(r["style"] - rv["style"]) <= .25 * rv["style"] for r in test); ri = sum(abs(r["rise"] - rv["rise"]) <= .10 for r in test)
    cu = sum(all(abs(r["cv"][k] - rv["cv"][k]) <= .10 for k in KEY) for r in test)
    print(f"\n- Controls: drift measure {'PASS' if rv['rise'] >= .15 and abs(rs['rise']) < .07 else 'FAIL'}; planted (L 60, v 0.8) recovered as (L {rec[0] or 'uniform'}, v {rec[1]}) -> {'PASS' if okr else 'FAIL'}")
    print(f"- Fit on seed 11: L {fit[0] or 'uniform'}, v {fit[1]}")
    print(f"- Test seeds: page style {', '.join(f'''{r['style']:.2f}''' for r in test)} ({st}/3); rise {', '.join(f'''{r['rise']:+.2f}''' for r in test)} ({ri}/3); curve within 0.10 {cu}/3; "
          f"S79 misses {', '.join(str(len(r['miss'])) for r in test)} ({', '.join(sorted(set(k for r in test for k in r['miss'])))})")
    print(f"- Verdict: {('supported' if st >= 2 and ri >= 2 and cu >= 2 else 'not supported') if ok else 'no verdict'}")
