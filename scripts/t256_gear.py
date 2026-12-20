"""T256: do style changes follow page breaks or content-defined (gear hash) chunk boundaries?
Usage: t256_gear.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features, disp, permute, cut  # noqa: E402
from t254_page_offset import HABITS, flat_pages  # noqa: E402
from t255_e_habit import style  # noqa: E402

TAUS = (.5, .75, 1, 1.5, 2, 3)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, tau=0, bits=None):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); grnd = random.Random(777); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); gear, h = {}, 0; chunks = 0

    def g32(x):
        if x not in gear: gear[x] = grnd.getrandbits(32)
        return gear[x]

    def choose(tok, cur, c, first_line, prev_open, room, eps):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = eps ** w.count("e")
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None and w[0] == prev_open: v *= delta
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    eps = math.exp(prnd.gauss(0, tau)) if tau else 1.0
    for pg_sk in sk:
        npg = sum(n for n, _ in pg_sk)
        if i + npg > len(toks): break
        pg, prev_open = [], None
        if bits is None and tau: eps = math.exp(prnd.gauss(0, tau))
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl, eps)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width, eps)
                cur.append(y); cl += len(y); used.append(tok)
                if bits is not None:
                    for x in (*y, " "):
                        h = ((h << 1) + g32(x)) & 0xFFFFFFFF
                        if h >> (32 - bits) == 0: eps = math.exp(prnd.gauss(0, tau)); chunks += 1
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, chunks

def within(pages, reps=20):
    halves, grp = [], []
    for j, p in enumerate(pages):
        if len(p) >= 40: m = len(p) // 2; halves += [p[:m], p[m:]]; grp += [j, j]
    F = features([w for p in halves for w in p]); rnd = random.Random(2); nl = [permute(halves, grp, rnd) for _ in range(reps)]
    return statistics.median(disp(halves, grp, f) / (sum(disp(q, grp, f) for q in nl) / reps) for f in F.values())

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; B, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vp = flat_pages(V); vS, vW = style(V), within(vp); gl = statistics.mean(sum(map(len, p)) + len(p) for p in vp); bits = round(math.log2(gl))
    pl = [tuple(w) for w in pliny(dl, set(range(20, 28)))]; pp = [p for p in cut(pl, [len(p) for p in vp]) if len(p) >= 30]
    out = [f"### Layout {L}: Voynich page style {vS:.2f}, within-page W {vW:.2f}; Pliny W {within(pp):.2f}; mean page {gl:.0f} glyphs+spaces -> gear mask {bits} bits\n"]
    fit = {}
    for name, kw in (("PAGE", {}), ("CDC", {"bits": bits})):
        cr = {t: style(generate(N, toks, sk, sc, ratio, B, G, S, 5, tau=t, **hab, **kw)[0]) for t in TAUS}; fit[name] = min(TAUS, key=lambda t: abs(cr[t] - vS))
        out.append(f"- {name} fit on page style: {'; '.join(f'tau {t}: {cr[t]:.2f}' for t in TAUS)} -> tau {fit[name]}"); print(out[-1], file=sys.stderr, flush=True)
    out.append("\n| Model | Page style S (seeds 7-9) | Within-page W (seeds 7-9) | Mean W | State changes |\n|---|---|---|---:|---:|")
    res = {}
    for name, kw in (("Smooth (no state)", dict(tau=0)), (f"PAGE, tau {fit['PAGE']}", dict(tau=fit["PAGE"])), (f"CDC, tau {fit['CDC']}", dict(tau=fit["CDC"], bits=bits))):
        Ss, Ws, ch = [], [], []
        for seed in (7, 8, 9):
            T, c = generate(N, toks, sk, sc, ratio, B, G, S, seed, **hab, **kw); Ss.append(style(T)); Ws.append(within(flat_pages(T))); ch.append(c)
        res[name.split(",")[0]] = statistics.mean(Ws)
        out.append(f"| {name} | {', '.join(f'{x:.2f}' for x in Ss)} | {', '.join(f'{x:.2f}' for x in Ws)} | {statistics.mean(Ws):.2f} | "
                   f"{'per page' if name.startswith('PAGE') else statistics.mean(ch) if 'bits' in kw else '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    out.append(f"| Voynich {L} | {vS:.2f} | {vW:.2f} | {vW:.2f} | - |")
    gap = res["CDC"] - res["PAGE"]; near_cdc = abs(vW - res["CDC"]) < abs(vW - res["PAGE"])
    out.append(f"\n- Control gap W(CDC) - W(PAGE) = {gap:+.2f} -> {'PASS' if gap >= .3 else 'FAIL'}; Voynich W {vW:.2f} is closer to {'CDC' if near_cdc else 'PAGE'}")
    print("\n".join(out) + "\n")
