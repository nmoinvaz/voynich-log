"""T257: do style changes inside pages line up with paragraph breaks, or fall at random positions (gear hash)?
Usage: t257_where.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402

K = int(sys.argv[6]) if len(sys.argv) > 6 else 12

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, mode="smooth", bits=None, tau=1.0, ssig=.75):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); grnd = random.Random(777); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); gear, h, changes = {}, 0, 0
    new = lambda: (prnd.uniform(0, 5), math.exp(prnd.gauss(0, tau)))
    u, eps = new(); sg = sigma if mode == "smooth" else ssig

    def g32(x):
        if x not in gear: gear[x] = grnd.getrandbits(32)
        return gear[x]

    def choose(tok, cur, c, first_line, prev_open, room, e):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = e ** w.count("e")
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sg ** 2))
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None and w[0] == prev_open: v *= delta
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            if mode == "para": u, eps = new(); changes += 1
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total if mode == "smooth" else u; e = 1.0 if mode == "smooth" else eps
                y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl, e)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width, e)
                cur.append(y); cl += len(y); used.append(tok)
                if mode == "cdc":
                    for x in (*y, " "):
                        h = ((h << 1) + g32(x)) & 0xFFFFFFFF
                        if h >> (32 - bits) == 0: u, eps = new(); changes += 1
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, changes

def split_pairs(T, k=K):
    acr, wit = [], []
    for pi, pg in enumerate(T):
        paras = [p for p in ([ln for ln in para if ln] for para in pg) if p]
        for a, b in zip(paras, paras[1:]):
            bef = [w for ln in a[1:] for w in ln]; aft = [w for ln in b[1:] for w in ln]
            if len(bef) >= k and len(aft) >= k: acr.append((pi, bef[-k:], aft[:k]))
        for p in paras:
            for L in range(1, len(p) - 2):
                bef = [w for ln in p[1:L + 1] for w in ln]; aft = [w for ln in p[L + 2:] for w in ln]
                if len(bef) >= k and len(aft) >= k: wit.append((pi, bef[-k:], aft[:k]))
    return acr, wit

def measure(T, reps=20, boot=0, seed=3):
    allw = [w for pg in T for para in pg for ln in para for w in ln]; F = list(features(allw).values()); vec = {}
    for w in set(allw): vec[w] = [f(w) for f in F]
    sd = [statistics.pstdev([vec[w][j] for w in allw]) or 1 for j in range(len(F))]; rnd = random.Random(seed)

    def d(a, b):
        ma = [sum(vec[w][j] for w in a) / len(a) for j in range(len(F))]; mb = [sum(vec[w][j] for w in b) / len(b) for j in range(len(F))]
        return sum(((x - y) / s) ** 2 for x, y, s in zip(ma, mb, sd))

    acr, wit = split_pairs(T, K); per = {}
    for kind, P in (("a", acr), ("w", wit)):
        for pi, a, b in P:
            o = d(a, b); both = a + b; nl = 0.0
            for _ in range(reps): rnd.shuffle(both); nl += d(both[:len(a)], both[len(a):]) / reps
            s = per.setdefault(pi, {"a": [0, 0], "w": [0, 0]}); s[kind][0] += o; s[kind][1] += nl

    def q(pages):
        A = [sum(per[p]["a"][j] for p in pages) for j in (0, 1)]; W = [sum(per[p]["w"][j] for p in pages) for j in (0, 1)]
        da = A[0] / A[1] if A[1] else float("nan"); dw = W[0] / W[1] if W[1] else float("nan"); return da, dw, da / dw
    pages = list(per); da, dw, qq = q(pages); ci = None
    if boot:
        br = random.Random(11); bs = sorted(q([br.choice(pages) for _ in pages])[2] for _ in range(boot)); ci = (bs[int(.025 * boot)], bs[int(.975 * boot)])
    return len(acr), len(wit), da, dw, qq, ci

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; B, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    pl = [sum(len(w) + 1 for ln in para for w in ln) for pg in V for para in pg]; bits = round(math.log2(statistics.mean(pl)))
    nA, nW, da, dw, qv, ci = measure(V, boot=1000)
    out = [f"### Layout {L}: mean paragraph {statistics.mean(pl):.0f} glyphs+spaces -> gear mask {bits} bits\n",
           "| Text | Paragraph-break splits | Line-break splits | D across paragraphs | D within paragraph | Q = across / within | State changes |\n|---|---:|---:|---:|---:|---:|---:|",
           f"| **Voynich {L}** | {nA} | {nW} | {da:.2f} | {dw:.2f} | **{qv:.2f}** (95% CI {ci[0]:.2f}-{ci[1]:.2f}) | - |"]
    print(out[-1], file=sys.stderr, flush=True); qm = {}
    for mode in ("smooth", "para", "cdc"):
        rs = [];
        for seed in (7, 8, 9):
            T, ch = generate(N, toks, sk, sc, ratio, B, G, S, seed, mode=mode, bits=bits, **hab); rs.append((*measure(T), ch))
        qm[mode] = statistics.mean(r[4] for r in rs)
        out.append(f"| {mode.upper()} (seeds 7-9) | {rs[0][0]} | {rs[0][1]} | {statistics.mean(r[2] for r in rs):.2f} | {statistics.mean(r[3] for r in rs):.2f} | "
                   f"{qm[mode]:.2f} ({', '.join(f'{r[4]:.2f}' for r in rs)}) | {statistics.mean(r[6] for r in rs):.0f} |")
        print(out[-1], file=sys.stderr, flush=True)
    gap = qm["para"] - qm["cdc"]; out.append(f"\n- Control gap Q(PARA) - Q(CDC) = {gap:+.2f} -> {'PASS' if gap >= .3 else 'FAIL'}")
    verdict = "paragraph-aligned" if ci[0] > qm["cdc"] else "random-position (CDC-like)" if ci[1] < qm["para"] and ci[0] <= qm["cdc"] else "undecided"
    out.append(f"- Voynich Q {qv:.2f} (CI {ci[0]:.2f}-{ci[1]:.2f}) vs CDC {qm['cdc']:.2f}, PARA {qm['para']:.2f} -> {verdict}")
    print("\n".join(out) + "\n")
