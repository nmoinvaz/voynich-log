"""T236: what happens where a new word form first appears (position, nearby source, junction)?
Usage: t236_intro.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, clean, respace, one_edit, generate as gen231  # noqa: E402
from t234_window_hybrid import generate as gen234, table_opts, ORDER  # noqa: E402

def gen_jump(N, toks, sk, scale, ratio, beta, gamma, sigma, seed):
    """Window that moves only at paragraph starts (step clock)."""
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; paras = sum(len(pg) for pg in sk); k = 0

    def choose(tok, cur, c):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts = cache[tok]; ws = []
        for w, ts in opts:
            x = 1.0
            for t in ts: x *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                x *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): x *= 1 + gamma
            ws.append(x)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg = []
        for n, wd in pg_sk:
            c = 5 * k / paras; k += 1; lines, cur, cl = [], [], 0
            for tok in toks[i:i + n]:
                y = choose(tok, cur, c)
                if cur and cl + len(y) > wd * scale: lines.append(cur); cur, cl = [], 0; y = choose(tok, cur, c)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T

def occurrences(T, ratio):
    occ = defaultdict(list)
    for pg in T:
        flat = [(w, pi, li, wi) for pi, para in enumerate(pg) for li, ln in enumerate(para) for wi, w in enumerate(ln)]
        for j, (w, pi, li, wi) in enumerate(flat):
            prev = [x[0] for x in flat[max(0, j - 20):j]]
            src = any(p != w and one_edit(p, w) for p in prev)
            er = math.log(ratio(flat[j - 1][0][-1], w[0])) if wi > 0 else None
            occ[w].append((li == 0, wi == 0, src, er))
    return {w: o[:3] for w, o in occ.items() if len(o) >= 3}

def measure(occ, reps=1000, seed=3):
    types = list(occ)
    def diffs(pick):
        out = []
        for m in range(3):
            first = [occ[w][pick[w]][m] for w in types]; later = [occ[w][j][m] for w in types for j in range(3) if j != pick[w]]
            out.append(sum(first) / len(first) - sum(later) / len(later))
        f = [occ[w][pick[w]][3] for w in types if occ[w][pick[w]][3] is not None]
        l = [occ[w][j][3] for w in types for j in range(3) if j != pick[w] and occ[w][j][3] is not None]
        out.append(sum(f) / len(f) - sum(l) / len(l)); return out
    real = diffs({w: 0 for w in types}); rnd = random.Random(seed); hits = [0] * 4
    for _ in range(reps):
        d = diffs({w: rnd.randrange(3) for w in types})
        for m in range(4): hits[m] += abs(d[m]) >= abs(real[m])
    return len(types), real, [(1 + h) / (reps + 1) for h in hits]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    letters = clean(" ".join(pliny(dl, set(range(20, 28))))); toks = respace(letters, random.Random(20261218))
    nB, nA = len(words(V["B"])), len(words(V["A"])); STREAM = {"B": toks[:nB + 3000], "A": toks[nB + 3000:nB + nA + 6000]}
    ratio = {L: edge_ratio(V[L]) for L in "AB"}; BG = {"A": (2, 3), "B": (2, 0)}
    T0, _ = gen231(N, STREAM["B"], skeleton(V["B"]), 1.0, ratio["B"], 0, 0, 1)
    sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    pl = [tuple(w.replace("j", "i").replace("v", "u")) for w in pliny(dl, set(range(20, 28)))]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    print("## T236: what happens where a new word form first appears?\n\nFirst use minus 2nd/3rd use of the same type (types used >= 3 times); p from 1,000 relabelings.\n")
    print("| Text | Types | M1 first line (pts) | M1b line start (pts) | M2 one-edit source before (pts) | M3 junction log ratio (exploratory) |\n|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        sk = skeleton(V[L]); b, g = BG[L]
        cases = [(f"Control {L}: Pliny (no effect)", wrap_into(pl, sk, mean_len(pl[:20000]) / mean_len(words(V[L])))),
                 (f"Control {L}: window hybrid, smooth (no effect)", gen234(N, STREAM[L], sk, sc, ratio[L], b, g, 2, 7)[0]),
                 (f"Control {L}: Timm (must show M2)", wrap_into(tm, sk, mean_len(tm[:20000]) / mean_len(words(V[L])))),
                 (f"Control {L}: window jumps at paragraph starts (must show M1)", gen_jump(N, STREAM[L], sk, sc, ratio[L], b, g, .5, 7)),
                 (f"Voynich {L}", V[L])]
        for name, T in cases:
            n, d, p = measure(occurrences(T, ratio[L]))
            print(f"| {name} | {n:,} | {100 * d[0]:+.1f} (p {p[0]:.3f}) | {100 * d[1]:+.1f} (p {p[1]:.3f}) | {100 * d[2]:+.1f} (p {p[2]:.3f}) | {d[3]:+.3f} (p {p[3]:.3f}) |", flush=True)
    print()
