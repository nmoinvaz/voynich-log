"""T268: do pages differ more than their internal drift allows? Cross-page vs far within-page block distance.
Usage: t268_crosspage.py REPO BIBLES WORK DL LAYOUT"""
import json, random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS, generate as gen_jump  # noqa: E402
from t260_steps import generate as gen_state  # noqa: E402

B = 24
KS = (1, 2, 4, 8, 16, 32)

def page_streams(T): return [[w for para in pg for ln in [l for l in para if l][1:] for w in ln] for pg in T]

class Blocks:
    def __init__(self, pages):
        allw = [w for p in pages for w in p]; F = list(features(allw).values()); self.nf = len(F); vec = {w: [f(w) for f in F] for w in set(allw)}
        self.sd2 = [statistics.pvariance([vec[w][j] for w in allw]) or 1 for j in range(self.nf)]; self.blocks = []
        for p in pages:
            bl = []
            for i in range(0, len(p) - B + 1, B):
                s1 = [0.0] * self.nf; s2 = [0.0] * self.nf
                for w in p[i:i + B]:
                    v = vec[w]
                    for j in range(self.nf): s1[j] += v[j]; s2[j] += v[j] * v[j]
                bl.append((i, s1, s2))
            self.blocks.append(bl)

    def R(self, a, b):
        o = nl = 0.0
        for j in range(self.nf):
            m = (a[1][j] + b[1][j]) / (2 * B); var = (a[2][j] + b[2][j]) / (2 * B) - m * m
            o += ((a[1][j] - b[1][j]) / B) ** 2 / self.sd2[j]; nl += 4 * var / (2 * B - 1) / self.sd2[j]
        return o, nl

def measure(pages, far, ids=None, H=None, boot=0, seed=3):
    bk = Blocks(pages); n = len(pages); acc = defaultdict(lambda: [0.0, 0.0, 0]); per = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))

    def add(key, pi, o, nl):
        a = acc[key]; a[0] += o; a[1] += nl; a[2] += 1; q = per[pi][key]; q[0] += o; q[1] += nl
    for pi, bl in enumerate(bk.blocks):
        for x in range(len(bl)):
            for y in range(x + 1, len(bl)):
                if bl[y][0] - bl[x][0] >= far: add("far", pi, *bk.R(bl[x], bl[y]))
        for k in KS:
            if pi + k < n:
                for a in bl:
                    for b in bk.blocks[pi + k]: add(k, pi, *bk.R(a, b))
                if k == 1 and ids and H:
                    hq = H.get(ids[pi], {}); hq2 = H.get(ids[pi + 1], {})
                    tag = ("same quire" if hq.get("Q") == hq2.get("Q") else "different quire", "same section" if hq.get("I") == hq2.get("I") else "different section")
                    for a in bl:
                        for b in bk.blocks[pi + 1]:
                            o, nl = bk.R(a, b); add(tag[0], pi, o, nl); add(tag[1], pi, o, nl)
    rnd = random.Random(seed)
    for _ in range(4000):
        p, q = rnd.sample(range(n), 2)
        if bk.blocks[p] and bk.blocks[q]: add("random", p, *bk.R(rnd.choice(bk.blocks[p]), rnd.choice(bk.blocks[q])))
    D = {k: (v[0] / v[1], v[2]) for k, v in acc.items() if v[1]}
    ci = None
    if boot:
        br = random.Random(11); diffs = []
        for _ in range(boot):
            s = [br.randrange(n) for _ in range(n)]; f = [0.0, 0.0]; c = [0.0, 0.0]
            for pi in s:
                f[0] += per[pi]["far"][0]; f[1] += per[pi]["far"][1]; c[0] += per[pi][1][0]; c[1] += per[pi][1][1]
            if f[1] and c[1]: diffs.append(c[0] / c[1] - f[0] / f[1])
        diffs.sort(); ci = (diffs[int(.025 * len(diffs))], diffs[int(.975 * len(diffs))])
    return D, ci

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    ids, last = [], None
    for lang, pg, *_ in zl_lines(repo):
        if lang == L and pg != last: ids.append(pg); last = pg
    assert len(ids) == len(V); H = headers(repo); far = 144 if L == "B" else 48
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = gen_state(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vs = page_streams(V); keep = [i for i, p in enumerate(vs) if len(p) >= B]
    Dv, ci = measure([vs[i] for i in keep], far, [ids[i] for i in keep], H, boot=300)
    out = [f"### Layout {L}: 24-word blocks; far = same-page pairs >= {far} words apart\n",
           "| Text | Far within page | " + " | ".join(f"k={k}" for k in KS) + " | Random pages | k=1 minus far |\n|---|---:|" + "---:|" * (len(KS) + 2)]
    row = lambda name, D, extra="": out.append(f"| {name} | {D['far'][0]:.2f} | " + " | ".join(f"{D[k][0]:.2f}" if k in D else "" for k in KS) + f" | {D['random'][0]:.2f} | {D[1][0] - D['far'][0]:+.2f}{extra} |")
    row(f"**Voynich {L}**", Dv, f" (95% CI {ci[0]:+.2f} to {ci[1]:+.2f})"); res = {}
    for name, fn in (("OU drift (118 words, runs across pages)", lambda s: gen_state(N, toks, sk, sc, ratio, Bt, Gm, S, s, mode="ou", **hab)[0]),
                     ("PAGE (per-page window offset, sigma 1)", lambda s: gen_jump(N, toks, sk, sc, ratio, Bt, Gm, 1, s, mode="jump", **hab)[0])):
        Ds = [measure([p for p in page_streams(fn(s)) if len(p) >= B], far)[0] for s in (7, 8)]
        D = {k: (statistics.mean(d[k][0] for d in Ds), Ds[0][k][1]) for k in Ds[0] if all(k in d for d in Ds)}; res[name[:4]] = D; row(name + ", seeds 7-8", D)
        print(out[-1], file=sys.stderr, flush=True)
    ou, pgc = res["OU d"], res["PAGE"]
    okc = abs(ou[1][0] - ou["far"][0]) <= .07 and (32 not in ou or abs(ou[32][0] - ou["far"][0]) <= .07) and pgc[1][0] - pgc["far"][0] >= .1
    d1 = Dv[1][0] - Dv["far"][0]
    verdict = "beyond-page component" if d1 >= .1 and ci[0] > 0 else "none" if all(abs(Dv[k][0] - Dv["far"][0]) < .05 for k in KS if k in Dv) else "undecided"
    out.append(f"\n- Controls: OU k=1 / k=32 minus far {ou[1][0] - ou['far'][0]:+.2f} / {(ou[32][0] - ou['far'][0]) if 32 in ou else float('nan'):+.2f}; PAGE k=1 minus far {pgc[1][0] - pgc['far'][0]:+.2f} -> {'PASS' if okc else 'FAIL'}")
    out.append(f"- Voynich {L}: k=1 minus far {d1:+.2f} -> {verdict if okc else 'no verdict (control failed)'}")
    out.append("- Exploratory, adjacent pages: " + "; ".join(f"{t} {Dv[t][0]:.2f} ({Dv[t][1]} pairs)" for t in ("same quire", "different quire", "same section", "different section") if t in Dv))
    print("\n".join(out) + "\n")
