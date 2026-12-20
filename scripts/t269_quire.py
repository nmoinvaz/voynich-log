"""T269: is the slow drift smooth within quires or steps at quire boundaries?
Usage: t269_quire.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t268_crosspage import Blocks, page_streams, B  # noqa: E402

KS = (1, 2, 4, 8)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, groups=None, tc=None, amp=1.44):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache = [], 0, [], {}
    off = {g: prnd.uniform(-2.5, 2.5) for g in sorted(set(groups))} if groups else {}; x = prnd.gauss(0, amp) if tc else 0.0

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None and w[0] == prev_open: v *= delta
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pi, pg_sk in enumerate(sk):
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 2.5 + (off[groups[pi]] if groups else x); y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
                if tc: x += -x / tc + prnd.gauss(0, amp * math.sqrt(2 / tc))
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T

def measure(pages, quires, boot=0):
    bk = Blocks(pages); n = len(pages); acc = defaultdict(lambda: [0.0, 0.0, 0]); per = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    for pi in range(n):
        for k in KS:
            if pi + k >= n: continue
            key = ("same" if quires[pi] == quires[pi + k] else "cross", k)
            for a in bk.blocks[pi]:
                for b in bk.blocks[pi + k]:
                    o, nl = bk.R(a, b); q = acc[key]; q[0] += o; q[1] += nl; q[2] += 1; p = per[pi][key]; p[0] += o; p[1] += nl
    D = {k: (v[0] / v[1], v[2]) for k, v in acc.items() if v[1]}

    def G(idx):
        s = {k: [0.0, 0.0] for k in (("same", 1), ("same", 8))}
        for pi in idx:
            for k in s: s[k][0] += per[pi][k][0]; s[k][1] += per[pi][k][1]
        return s[("same", 8)][0] / s[("same", 8)][1] - s[("same", 1)][0] / s[("same", 1)][1] if all(v[1] for v in s.values()) else float("nan")
    g = G(range(n)); ci = None
    if boot:
        br = random.Random(12); bs = sorted(x for x in (G([br.randrange(n) for _ in range(n)]) for _ in range(boot)) if x == x); ci = (bs[int(.025 * len(bs))], bs[int(.975 * len(bs))])
    return D, g, ci

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    ids, last = [], None
    for lang, pg, *_ in zl_lines(repo):
        if lang == L and pg != last: ids.append(pg); last = pg
    H = headers(repo); qs = [H.get(p, {}).get("Q", "?") for p in ids]
    toks = setup(N, V, "German", bib, dl, L)
    T0 = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))

    def prep(T):
        ps = page_streams(T); keep = [i for i, p in enumerate(ps) if len(p) >= B]; return [ps[i] for i in keep], [qs[i] for i in keep]
    out = [f"### Layout {L}: quires {', '.join(f'{q} ({c})' for q, c in sorted(((q, qs.count(q)) for q in set(qs)), key=lambda x: -x[1]))}\n",
           "| Text | " + " | ".join(f"same k={k}" for k in KS) + " | " + " | ".join(f"cross k={k}" for k in KS) + " | G = same D(8) - D(1) |\n|---|" + "---:|" * (2 * len(KS) + 1)]

    def row(name, D, g, ci=None):
        out.append(f"| {name} | " + " | ".join(f"{D[('same', k)][0]:.2f}" if ('same', k) in D else "" for k in KS) + " | "
                   + " | ".join(f"{D[('cross', k)][0]:.2f} ({D[('cross', k)][1]})" if ('cross', k) in D else "" for k in KS) + f" | {g:+.2f}" + (f" (CI {ci[0]:+.2f} to {ci[1]:+.2f})" if ci else "") + " |")
    Dv, gv, ci = measure(*prep(V), boot=300); row(f"**Voynich {L}**", Dv, gv, ci); res = {}
    for name, kw in (("QUIRE (offset fixed per quire)", dict(groups=qs)), ("SLOW (offset drifts, 3000 words)", dict(tc=3000))):
        rs = [measure(*prep(generate(N, toks, sk, sc, ratio, Bt, Gm, 1, s, **kw, **hab))) for s in (7, 8)]
        D = {k: (statistics.mean(r[0][k][0] for r in rs), rs[0][0][k][1]) for k in rs[0][0] if all(k in r[0] for r in rs)}; g = statistics.mean(r[1] for r in rs)
        res[name[:5]] = (D, g); row(name + ", seeds 7-8", D, g); print(out[-1], file=sys.stderr, flush=True)
    (Dq, gq), (Ds, gs) = res["QUIRE"], res["SLOW "]
    cs = lambda D, k: D[("cross", k)][0] - D[("same", k)][0] if ("cross", k) in D and ("same", k) in D else float("nan")
    okc = abs(gq) < .05 and cs(Dq, 1) >= .1 and gs >= .1
    v = "smooth" if gv >= .1 and ci[0] > 0 else "steps" if abs(gv) < .05 and max(cs(Dv, 1), cs(Dv, 2)) >= .1 else "undecided"
    out.append(f"\n- Controls: QUIRE G {gq:+.2f}, cross-same k=1 {cs(Dq, 1):+.2f}; SLOW G {gs:+.2f} -> {'PASS' if okc else 'FAIL'}")
    out.append(f"- Voynich {L}: G {gv:+.2f} (CI {ci[0]:+.2f} to {ci[1]:+.2f}), cross-same k=1 {cs(Dv, 1):+.2f}, k=2 {cs(Dv, 2):+.2f} -> {v if okc else 'no verdict (control failed)'}")
    print("\n".join(out) + "\n")
