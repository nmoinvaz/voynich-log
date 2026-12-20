"""T270: dimensionality of between-page variation (one window vs many habits), and alignment with the A-B axis.
Usage: t270_axes.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t264_window_wander import generate as gen_wander  # noqa: E402
from t265_dials import generate as gen_dials  # noqa: E402

def pages_of(T): return [p for p in ([w for para in pg for ln in para for w in ln] for pg in T) if len(p) >= 50]

def page_means(pages, F, sd):
    return [[sum(f(w) for w in p) / len(p) / s for f, s in zip(F, sd)] for p in pages], [len(p) for p in pages]

def between(M, n):
    d = len(M[0]); N = sum(n); mu = [sum(k * m[j] for m, k in zip(M, n)) / N for j in range(d)]
    return [[sum(k * (m[a] - mu[a]) * (m[b] - mu[b]) for m, k in zip(M, n)) / N for b in range(d)] for a in range(d)]

def eig_top(C, k=3, iters=300):
    d = len(C); C = [row[:] for row in C]; out, rnd = [], random.Random(1)
    for _ in range(k):
        v = [rnd.random() - .5 for _ in range(d)]
        for _ in range(iters):
            w = [sum(C[a][b] * v[b] for b in range(d)) for a in range(d)]; nrm = math.sqrt(sum(x * x for x in w)) or 1; v = [x / nrm for x in w]
        lam = sum(v[a] * sum(C[a][b] * v[b] for b in range(d)) for a in range(d)); out.append((lam, v))
        C = [[C[a][b] - lam * v[a] * v[b] for b in range(d)] for a in range(d)]
    return out

def signal_cov(pages, F, sd, reps=10):
    M, n = page_means(pages, F, sd); C = between(M, n); rnd = random.Random(2); pool = [w for p in pages for w in p]; d = len(F)
    Z = [[0.0] * d for _ in range(d)]
    for _ in range(reps):
        rnd.shuffle(pool); sh, i = [], 0
        for p in pages: sh.append(pool[i:i + len(p)]); i += len(p)
        Cn = between(*page_means(sh, F, sd))
        for a in range(d):
            for b in range(d): Z[a][b] += Cn[a][b] / reps
    return [[C[a][b] - Z[a][b] for b in range(d)] for a in range(d)]

def shares(C):
    tr = sum(C[a][a] for a in range(len(C))); top = eig_top(C); return [l / tr for l, _ in top], top, tr

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"; L = "B"
    VA, V = structure("A"), structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = gen_wander(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))

    def analyse(T, name):
        W = words(T); Fd = features(W); names = list(Fd); F = [Fd[k] for k in names]; sd = [statistics.pstdev([f(w) for w in W]) or 1 for f in F]
        keep = [j for j, s in enumerate(sd) if s > 1e-9]; names = [names[j] for j in keep]; F = [F[j] for j in keep]; sd = [sd[j] for j in keep]
        sh, top, tr = shares(signal_cov(pages_of(T), F, sd)); return sh, top, names, F, sd
    out = ["## T270: how many directions does the page-to-page drift move in?\n", "| Text | PC1 | PC2 | PC3 | Class |\n|---|---:|---:|---:|---|"]
    cls = lambda s: "one-dimensional" if s[0] >= .5 and s[1] <= .2 else "multi-dimensional" if s[0] < .35 else "undecided"
    sv, topv, names, F, sd = analyse(V, "Voynich B"); out.append(f"| **Voynich B** | {sv[0]:.0%} | {sv[1]:.0%} | {sv[2]:.0%} | {cls(sv)} |")
    sa = analyse(VA, "Voynich A")[0]; out.append(f"| Voynich A (own features) | {sa[0]:.0%} | {sa[1]:.0%} | {sa[2]:.0%} | {cls(sa)} |")
    vr = over_all(pages_of(V)); dial_names = [k for k in vr[1] if not k.startswith("word")][:6]; FB = features(words(V)); dials = [FB[k] for k in dial_names]
    ctl = {}
    for name, T in (("WINDOW (one wandering window)", gen_wander(N, toks, sk, sc, ratio, Bt, Gm, 1, 7, amp=3, **hab)[0]),
                    ("DIALS (6 independent dials)", gen_dials(N, toks, sk, sc, ratio, Bt, Gm, S, 7, dials=dials, tau=3, **hab))):
        s = analyse(T, name)[0]; ctl[name[:4]] = s; out.append(f"| {name} | {s[0]:.0%} | {s[1]:.0%} | {s[2]:.0%} | {cls(s)} |"); print(out[-1], file=sys.stderr, flush=True)
    okc = ctl["WIND"][0] >= .5 and ctl["DIAL"][0] < .35
    out.append(f"\n- Controls: WINDOW PC1 {ctl['WIND'][0]:.0%} (>= 50%), DIALS PC1 {ctl['DIAL'][0]:.0%} (< 35%) -> {'PASS' if okc else 'FAIL'}")
    out.append(f"- Voynich B: {cls(sv) if okc else 'no verdict (control failed)'}")
    WA = [w for pg in VA for para in pg for ln in para for w in ln]; WB = words(V)
    diff = [(sum(f(w) for w in WA) / len(WA) - sum(f(w) for w in WB) / len(WB)) / s for f, s in zip(F, sd)]; nd = math.sqrt(sum(x * x for x in diff))
    for i, (lam, v) in enumerate(topv[:2]):
        cosv = abs(sum(a * b for a, b in zip(v, diff))) / nd
        lo = sorted(range(len(v)), key=lambda j: -abs(v[j]))[:6]
        out.append(f"- B PC{i + 1}: |cos| with the A-B difference {cosv:.2f}; top loadings " + ", ".join(f"{names[j]} {v[j]:+.2f}" for j in lo))
    lo = sorted(range(len(diff)), key=lambda j: -abs(diff[j]))[:6]; out.append("- A minus B difference, largest: " + ", ".join(f"{names[j]} {diff[j] / nd:+.2f}" for j in lo))
    print("\n".join(out) + "\n")
