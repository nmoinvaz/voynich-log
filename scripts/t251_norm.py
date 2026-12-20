"""T251: is the packing gap normalization? Agreed ZL/IT readings vs all; clean model vs model with reading slips.
Usage: t251_norm.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t162_169 import raw_lines  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t235_fine import DK  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402
from t248_packing import packing, ok  # noqa: E402

LAYOUT = ["linestart", "firstline", "shorten", "fill"]

def slips(T, e, glyphs, weights, seed):
    rnd = random.Random(seed); out = []
    for pg in T:
        npg = []
        for para in pg:
            npara = []
            for ln in para:
                nl = []
                for w in ln:
                    if rnd.random() < e:
                        i = rnd.randrange(len(w)); g = w[i]
                        while g == w[i]: g = rnd.choices(glyphs, weights)[0]
                        w = w[:i] + (g,) + w[i + 1:]
                    nl.append(w)
                npara.append(nl)
            npg.append(npara)
        out.append(npg)
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    lang = {pg: L for L, pg, *_ in zl_lines(repo)}
    ZL = raw_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = raw_lines(repo / "voynich_20261028/data/IT2a-n.txt"); pairs = {"A": [], "B": []}
    for k, (pg, zw) in ZL.items():
        if lang.get(pg) not in ("A", "B") or k not in IT: continue
        z = [w for _, w, _ in zw if w]; i = [w for _, w, _ in IT[k][1] if w]
        if len(z) == len(i): pairs[lang[pg]] += [(tuple(vx.glyphs(a)), a == b) for a, b in zip(z, i)]
    print("## T251: is the packing gap normalization?\n\n### Part 1: words both transcriptions read the same\n")
    print("| Layout | Tokens on paired lines | Read differently | Packing by start: agreed / all (same size) | By ending | Types used >= 2 |\n|---|---:|---:|---:|---:|---:|")
    dis = {}
    for L in "AB":
        P = pairs[L]; agreed = [w for w, a in P if a]; dis[L] = 1 - len(agreed) / len(P); rnd = random.Random(3)
        pa = packing(agreed); pr = [packing(rnd.sample([w for w, _ in P], len(agreed))) for _ in range(20)]; pm = [statistics.mean(x[j] for x in pr) for j in range(3)]
        print(f"| {L} | {len(P):,} | {dis[L]:.1%} | {pa[0]:.1%} / {pm[0]:.1%} ({100 * (pa[0] - pm[0]):+.1f} pts) | {pa[1]:.1%} / {pm[1]:.1%} | {pa[2]:.1%} / {pm[2]:.1%} |")
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); ws = plain_words("German", bib, dl); half = len(ws) // 2
    print("\n### Part 2: the best model with reading slips added\n")
    for L in "AB":
        W = words(V[L]); gc = Counter(g for w in W for g in w); gl, gw = list(gc), [gc[g] for g in gc]; tv, dv, tp = traits(V[L]), dist(V[L]), packing(W)
        cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; part = ws[:half] if L == "B" else ws[half:]
        CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V[L]); r = edge_ratio(V[L])
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W)
        base = [generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], s)[0] for s in (7, 8, 9)]
        print(f"#### Layout {L} (Voynich packing {tp[0]:.1%} / {tp[1]:.1%} / {tp[2]:.1%}; ZL-IT disagreement {dis[L]:.1%})\n")
        print("| Slip rate | Packing by start | By ending | Types used >= 2 | Mean misses, other 18 traits | Most often missed |\n|---|---:|---:|---:|---:|---|")
        for lab, e in (("0 (clean)", 0), (f"{dis[L] / 2:.3f} (realistic: half the disagreement)", dis[L] / 2), (f"{dis[L]:.3f} (full disagreement)", dis[L]), ("0.050", .05), ("0.100", .1), ("0.150", .15), ("0.200", .2)):
            pk, ms, often = [], [], Counter()
            for s, T in zip((7, 8, 9), base):
                Tn = slips(T, e, gl, gw, s); rr, q = traits(Tn), dist(Tn); flat = [w for pg in Tn for p in pg for l in p for w in l]
                pk.append(packing(flat)); m = {k for k in CORE + LAYOUT if not match(k, rr[k], tv[k])} | {k for k in DK if not dmatch(k, q[k], dv[k])}
                ms.append(len(m)); often.update(m)
            p = [statistics.mean(x[j] for x in pk) for j in range(3)]
            print(f"| {lab} | {p[0]:.1%} {'✓' if ok(p[0], tp[0]) else '✗'} | {p[1]:.1%} {'✓' if ok(p[1], tp[1]) else '✗'} | {p[2]:.1%} {'✓' if ok(p[2], tp[2]) else '✗'} | "
                  f"{statistics.mean(ms):.1f} | {', '.join(f'{k} ({v}/3)' for k, v in often.most_common(5))} |", flush=True)
        print()
