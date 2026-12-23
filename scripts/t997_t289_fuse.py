"""T289: near-the-pen scribe (T287 settings) who sometimes runs two words together; S79 v1 edits, B.
Usage: t289_fuse.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t252_joins import joins  # noqa: E402
from t275_scalefree import SEPS  # noqa: E402
from t280_s79_pages import row  # noqa: E402
from t287_retune import drift_miss  # noqa: E402

def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None, J=0.0):
    """S79 fabriquer.fabriquer with two changes: in-page copies come from L words back on average (None = uniform), and the fallback is the previous page with probability v."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    for lignes in mise_en_page:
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


L, VV = 60, 0.8
JS = (0.0, 0.02, 0.04, 0.08)
BEST = json.loads('{"haut": 0.013301853025000561, "gauche": 0.058541988311086486, "page": 0.32892691907481036, "tel_quel": 0.5366996019084022, "deux_retouches": 0.21820374076429747, "marque_debut": 0.98, "marque_fin": 0.3466925582439685, "accord": 0.626016378321292, "suite": 0.3169532607899566, "coupure": 0.23628795930373034, "reserve": 147}')

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv; F3.B.N_MEL = 8; INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B")
    tup = lambda p: [tuple(vx.glyphs(w)) for pg in p for l in pg for w in l if w]
    print("## T289: near-the-pen scribe who sometimes runs two words together (T287 settings), B\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | " + " | ".join(str(s) for s in SEPS[:9]) + " | Rise |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B (ZL, S79 loader)", V); vj = joins(tup(V))
    mep, res, VOC = F2.section("B", BEST["reserve"])
    def evaluate(J, g, name):
        p = fabriquer(F1, mep, res, BEST, g, VV, L, J); r = row(name, p)
        m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
        m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
        sm, sd = F2.note(m, INT); dm, dd = drift_miss(r, rv); return dict(J=J, s79=sm, drift=dm, score=(len(sm) + len(dm), sd + dd), r=r, join=joins(tup(p))[1])
    fit = [evaluate(J, 1, f"seed 1, J {J}") for J in JS]; best = min(fit, key=lambda e: e["score"])
    test = [evaluate(best["J"], g, f"test seed {g}, J {best['J']}") for g in (21, 22, 23)]
    print("\\n| J (seed 1) | S79 misses | Drift misses | Hapaxes splitting into two common words |\\n|---:|---|---|---:|")
    print(f"| Voynich B | - | - | {vj[1]:.1%} |")
    for e in fit: print(f"| {e['J']} | {len(e['s79'])} ({', '.join(e['s79']) or '-'}) | {', '.join(e['drift']) or '-'} | {e['join']:.1%} |")
    sm = statistics.mean(len(e["s79"]) for e in test); dh = {k: sum(k not in e["drift"] for e in test) for k in ("page style", "rise", "curve")}
    print(f"\\n- Fit J = {best['J']}")
    print(f"- Test seeds 21-23: S79 misses {', '.join(str(len(e['s79'])) for e in test)} (mean {sm:.1f}; {', '.join(sorted(set(k for e in test for k in e['s79']))) or '-'}); "
          f"drift bars held: page style {dh['page style']}/3, rise {dh['rise']}/3, curve {dh['curve']}/3; hapax splits {', '.join(f'''{e['join']:.1%}''' for e in test)} (Voynich {vj[1]:.1%})")
    dr = all(x >= 2 for x in dh.values())
    print(f"- Verdict: {'supported' if dr and sm <= 2 else 'partial' if dr and sm < 5.0 else 'not supported'}")
