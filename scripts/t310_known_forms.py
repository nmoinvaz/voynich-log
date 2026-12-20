"""T310: near-the-pen scribe whose variants land on forms he already knows; new forms coined with probability nu. B.
Usage: t310_known_forms.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t280_s79_pages import row  # noqa: E402
from t287_retune import drift_miss  # noqa: E402
from t289_fuse import BEST  # noqa: E402

TRIES = 6


def fabriquer(F1, mise_en_page, reserve, R, graine, v, L=None):
    """t289 fabriquer (J 0) with known-forms edits: a variant must be a form already written or listed, else coined with probability nu."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; prev = []
    known = set(mots_r); nu = R["nu"]

    def edit(w):
        n = w
        for _ in range(TRIES):
            n = F1.retoucher(w, r)
            if n != w and n in known: return n
        return n if n != w and r.random() < nu else w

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
                    w = edit(w)
                    if r.random() < R["deux_retouches"]: w = edit(w)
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
                            ligne.append(w[:k]); ecrits.append(w[:k]); known.add(w[:k]); w = g; break
                ligne.append(w); ecrits.append(w); known.add(w)
            page.append(ligne)
        pages.append(page); prev = ecrits
    return pages


L, VV, TRIALS = 60, 0.8, 40
SHOW = ("types_par_mot", "part_mots_uniques", "entropie_signe_suivant_bits", "mots_existants", "formes_existantes")

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv; F3.B.N_MEL = 8; INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B")
    print("## T310: known-forms scribe (variants land on forms already written or listed), B\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | 24 | 48 | 96 | 192 | 384 | 768 | 1536 | 3072 | 6144 | Rise |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B", V)
    mep, res0, VOC = F2.section("B", BEST["reserve"])

    def evaluate(R, g, name):
        mep, res, VOC = F2.section("B", R["reserve"]); p = fabriquer(F1, mep, res, R, g, VV, L); r = row(name, p)
        m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
        m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
        sm, sd = F2.note(m, INT); dm, dd = drift_miss(r, rv); return dict(R=R, s79=sm, drift=dm, score=(len(sm) + len(dm), sd + dd), r=r, m=m)

    base = dict(BEST, nu=0.3); rnd = random.Random(20261222); trials = []
    for t in range(TRIALS):
        R = dict(base) if t == 0 else F2.varier(min(trials, key=lambda e: e["score"])["R"], rnd)
        e = evaluate(R, 1, f"trial {t}"); trials.append(e)
        print(f"<!-- trial {t}: nu {R['nu']:.3f}, S79 misses {len(e['s79'])} {e['s79']}, drift misses {e['drift']} -->", flush=True)
    best = min(trials, key=lambda e: e["score"])
    print("\nBest settings: " + json.dumps(best["R"]))
    test = [evaluate(best["R"], g, f"test seed {g}") for g in (21, 22, 23)]
    print("\n| Measure | Band | T287 seed 21 | " + " | ".join(f"T310 seed {g}" for g in (21, 22, 23)) + " |\n|---|---|---:|---:|---:|---:|")
    T287 = dict(types_par_mot=.320, part_mots_uniques=.586, entropie_signe_suivant_bits=2.958, mots_existants=.380, formes_existantes=.085)
    for k in INT:
        print(f"| {k} | {INT[k][0]:.3f}-{INT[k][1]:.3f} | {T287[k] if k in T287 else '':} | " + " | ".join(f"{'**' if k in e['s79'] else ''}{e['m'][k]:.3f}{'**' if k in e['s79'] else ''}" for e in test) + " |")
    sm = statistics.mean(len(e["s79"]) for e in test); dh = {k: sum(k not in e["drift"] for e in test) for k in ("page style", "rise", "curve")}
    print(f"\n- Search: best trial nu {best['R']['nu']:.3f}, S79 misses {len(best['s79'])} ({', '.join(best['s79']) or '-'}), drift misses {best['drift'] or '-'}")
    print(f"- Test seeds 21-23: S79 misses {', '.join(str(len(e['s79'])) for e in test)} (mean {sm:.1f}; {', '.join(sorted(set(k for e in test for k in e['s79']))) or '-'}); "
          f"drift bars held: page style {dh['page style']}/3, rise {dh['rise']}/3, curve {dh['curve']}/3")
    dr = all(x >= 2 for x in dh.values())
    print(f"- Verdict: {'supported' if dr and sm <= 2 else 'partial' if dr and sm < 5.0 else 'not supported'}")
