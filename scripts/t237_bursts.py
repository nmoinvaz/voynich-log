"""T237: do new word forms arrive in bursts, as they would if new characters or spellings entered at a few discrete points?
Per page (folio order, 50+ tokens): novelty = share of tokens that are a type's first use. Residual = novelty minus the median of up to 4 pages
before and 4 after; robust z = residual / (1.4826 x MAD of residuals). Burst page: robust z >= 3. Controls in the same layout: Pliny (topic),
the T234 window hybrid with a smooth window, Timm's generator (self-copying), and a window that jumps a whole table at 5 evenly spaced
paragraph starts (positive control).
Usage: t237_bursts.py REPO BIBLES WORK DL"""
import math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, clean, respace, one_edit, generate as gen231  # noqa: E402
from t234_window_hybrid import generate as gen234, table_opts, ORDER  # noqa: E402


def gen_steps(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, jumps=5):
    """Window parked on one table, moving a whole table at `jumps` evenly spaced paragraph starts."""
    rnd = random.Random(seed); T, i, cache = [], 0, {}; paras = sum(len(pg) for pg in sk); k = 0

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
            c = float(int((jumps + 1) * k / paras)); k += 1; lines, cur, cl = [], [], 0
            for tok in toks[i:i + n]:
                y = choose(tok, cur, c)
                if cur and cl + len(y) > wd * scale: lines.append(cur); cur, cl = [], 0; y = choose(tok, cur, c)
                cur.append(y); cl += len(y)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T


def bursts(T):
    seen, nov = set(), []
    for pg in T:
        ws = [tuple(w) for p in pg for l in p for w in l]
        if not ws: continue
        new = 0
        for w in ws:
            if w not in seen: new += 1; seen.add(w)
        if len(ws) >= 50: nov.append(new / len(ws))
    res = [x - statistics.median(nov[max(0, i - 4):i] + nov[i + 1:i + 5]) for i, x in enumerate(nov)]
    mad = 1.4826 * statistics.median(abs(r) for r in res) or 1e-9; z = [r / mad for r in res]
    nb = sum(v >= 3 for v in z); return len(nov), nb, 100 * nb / len(nov), max(z)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    letters = clean(" ".join(pliny(dl, set(range(20, 28))))); toks = respace(letters, random.Random(20261218))
    nB, nA = len(words(V["B"])), len(words(V["A"])); STREAM = {"B": toks[:nB + 3000], "A": toks[nB + 3000:nB + nA + 6000]}
    ratio = {L: edge_ratio(V[L]) for L in "AB"}; BG = {"A": (2, 3), "B": (2, 0)}
    T0, _ = gen231(N, STREAM["B"], skeleton(V["B"]), 1.0, ratio["B"], 0, 0, 1)
    sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    pl = [tuple(w.replace("j", "i").replace("v", "u")) for w in pliny(dl, set(range(20, 28)))]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    md = ["## T237: do new word forms arrive in bursts?\n", "Pages with 50+ tokens, folio order. Novelty = share of a page's tokens that are a type's first use. "
          "Burst page: novelty above the median of up to 4 pages on each side by >= 3 robust SDs.\n",
          "| Layout | Text | Pages | Burst pages | Per 100 pages | Max robust z |", "|---|---|---:|---:|---:|---:|"]
    verdicts = {}
    for L in "AB":
        sk = skeleton(V[L]); b, g = BG[L]
        cases = [("Pliny (topic)", wrap_into(pl, sk, mean_len(pl[:20000]) / mean_len(words(V[L]))), "smooth"),
                 ("window hybrid, smooth", gen234(N, STREAM[L], sk, sc, ratio[L], b, g, 2, 7)[0], "smooth"),
                 ("Timm (self-copying)", wrap_into(tm, sk, mean_len(tm[:20000]) / mean_len(words(V[L]))), "smooth"),
                 ("window jumps a table at 5 paragraph starts (positive)", gen_steps(N, STREAM[L], sk, sc, ratio[L], b, g, .5, 7), "jump"),
                 (f"Voynich {L}", V[L], "v")]
        r = {}
        for name, T, kind in cases:
            n, nb, rate, mz = bursts(T); r.setdefault(kind, []).append(rate)
            md.append(f"| {L} | {name} | {n} | {nb} | {rate:.1f} | {mz:.1f} |"); print(L, name, rate, file=sys.stderr, flush=True)
        sm, jp, v = r["smooth"], r["jump"][0], r["v"][0]; ok = jp > max(sm)
        verdicts[L] = ("control-failed" if not ok else "bursts" if v > max(sm) and v >= jp / 2 else "smooth" if v <= statistics.median(sm) else "undecided")
    allv = set(verdicts.values())
    final = ("control-failed" if "control-failed" in allv else "supported" if "bursts" in allv else "refuted" if allv == {"smooth"} else "undecided")
    md += ["", "- Rule, fixed before the run: control passes in a layout if the jump text's burst rate exceeds all three smooth controls'. Bursts in a "
           "layout if the Voynich's rate exceeds all three smooth controls' and is at least half the jump text's; smooth if at or below the smooth "
           "controls' median. Supported if a layout shows bursts; refuted if both are smooth; else undecided.",
           f"- Per layout: A {verdicts['A']}, B {verdicts['B']}. Verdict: {final}\n"]
    print("\n".join(md))
