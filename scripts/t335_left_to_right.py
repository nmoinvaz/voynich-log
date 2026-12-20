"""T335: left-to-right scribe. The previous word's end (or the opening above) picks the first glyph; then the scribe writes a spelling of
the plaintext unit that begins with that glyph. Tables indexed by first glyph, built from Voynich word families; a word decodes from
(first glyph, rest).
Usage: t335_left_to_right.py REPO BIBLES WORK DL LAYOUT"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t250_layout as L250  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import skeleton, structure, traits  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import Naibbe, one_edit  # noqa: E402
from t333_separable_edge import per_rest  # noqa: E402
from t334_family_tables import Tables, junction_z  # noqa: E402

T = C.T
BETAS, SEEDS, CTL_BETA, MU = (0, .5, 1, 1.5, 2), range(7, 12), 1, 1


def glyph_tables(TB, toks):
    """spell[unit][g] = rests; dec[(g, rest)] = unit."""
    by_g = collections.defaultdict(dict)
    for r, c in TB.fam.items():
        for g, v in c.items(): by_g[g][r] = v
    fu = collections.Counter(toks); nu = sum(fu.values()); order = sorted(fu, key=lambda u: (-fu[u], u))
    spell = collections.defaultdict(lambda: collections.defaultdict(list)); dec = {}
    for g in sorted(by_g):
        rests = sorted(by_g[g], key=lambda r: (-by_g[g][r], r)); ng = sum(by_g[g].values()); got = collections.Counter()
        for u, r in zip(order, rests): spell[u][g].append(r); dec[(g, r)] = u; got[u] += by_g[g][r]
        for r in rests[len(order):]:
            u = max(fu, key=lambda u: (fu[u] / nu - got[u] / ng, u)); spell[u][g].append(r); dec[(g, r)] = u; got[u] += by_g[g][r]
    for u in order:
        if not spell[u]:
            d = max((x for x in order if sum(map(len, spell[x].values())) > 1), key=lambda x: (sum(map(len, spell[x].values())), x))
            g = max(spell[d], key=lambda g: (len(spell[d][g]), g)); r = spell[d][g].pop(); spell[u][g].append(r); dec[(g, r)] = u
    return by_g, spell, dec


def generate(TB, by_g, spell, Pg, toks, sk, ratio, M, beta, gamma, sigma, seed, lam=1, phi=1):
    rnd = random.Random(seed); out, i, used = [], 0, []; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room):
        av = [g for g in spell[tok] if spell[tok][g]]
        if cur: gw = [Pg[g] * ratio(cur[-1][-1], g) ** beta for g in av]
        else:
            Sx = TB.Sp if first_line else TB.S
            gw = [Pg[g] * Sx.get(g, 1) * (M(prev_open, g) ** MU if prev_open is not None else 1) for g in av]
        g = rnd.choices(av, gw)[0]; rs = spell[tok][g]; ws = []
        for r in rs:
            w = (g,) + tuple(r); v = by_g[g][r] * math.exp(-(TB.table[r] - c) ** 2 / (2 * sigma ** 2))
            if cur:
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return (g,) + tuple(rnd.choices(rs, ws)[0])

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        out.append(pg)
    return out, used


def sep(paras, seed, nperm=100):
    """Previous end -> first glyph given the rest, and previous end -> rest given the first glyph (z), in-line adjacent pairs."""
    feats, pr = C.S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    F, L, Wd = feats["F"], feats["L"], feats["word"]; rest = lambda b: Wd[b][1:] or ("-",); r = random.Random(seed)
    keep = [i for i in range(len(p)) if len(Wd[B[i]]) >= 2]
    tests = {"end -> F given rest": (lambda bb: C.cmi([L[A[i]] for i in keep], [F[bb[i]] for i in keep], [rest(bb[i]) for i in keep]), lambda i: rest(B[i])),
             "end -> rest given F": (lambda bb: C.cmi([L[A[i]] for i in keep], [rest(bb[i]) for i in keep], [F[bb[i]] for i in keep]), lambda i: F[B[i]])}
    out = {}
    for k, (f, key) in tests.items():
        g = collections.defaultdict(list)
        for i in keep: g[(p[i][2][0], p[i][2][2], key(i))].append(i)
        o = f(B); nul = []
        for _ in range(nperm):
            nb = B[:]
            for idx in g.values():
                v = [B[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            nul.append(f(nb))
        out[k] = (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); TB = Tables(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    allf = collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln); Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Gm, Sg = cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    tv, dv = traits(V), dist(V); toks = L250.setup(N, V, "German", bib, dl, Lg); ctl = L250.setup(N, V, "English", bib, dl, Lg)
    by_g, spell, dec = glyph_tables(TB, toks); _, cspell, _ = glyph_tables(TB, ctl)
    gen = lambda tk, sp, seed, beta: generate(TB, by_g, sp, Pg, tk, sk, ratio, M, beta, Gm, Sg, seed, **hab)
    P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vj = junction_z(P, 3)
    target = junction_z(C.as_paras(gen(ctl, cspell, 99, CTL_BETA)[0]), 3)
    fz = {b: junction_z(C.as_paras(gen(toks, spell, 5, b)[0]), 3) for b in BETAS}
    rec = min(BETAS, key=lambda b: abs(junction_z(C.as_paras(gen(toks, spell, 6, b)[0]), 3) - target)); best = min(BETAS, key=lambda b: abs(fz[b] - vj))
    tokf = collections.Counter(toks); cov = sum(len(spell[u]) * v for u, v in tokf.items()) / sum(tokf.values())
    out = [f"### Layout {Lg} ({len(by_g)} first glyphs, {len(dec)} spellings over {len(tokf)} units; first glyphs available per unit, token-weighted {cov:.1f}; "
           f"gamma {Gm}, sigma {Sg}, lam {hab['lam']}, phi {hab['phi']}, mu {MU})\n",
           f"- beta recovery: English at beta {CTL_BETA} gives junction z {target:.1f}; recovered beta {rec} ({'PASS' if abs(BETAS.index(rec) - BETAS.index(CTL_BETA)) <= 1 else 'FAIL'})",
           "- Fit on seed 5, junction z by beta: " + ", ".join(f"{b}: {z:.1f}" for b, z in fz.items()) + f"; Voynich {vj:.1f} -> beta {best}\n"]
    print("\n".join(out), file=sys.stderr, flush=True)
    vp = C.profile(P, 3); vs = sep(P, 3); EX = ["end -> F given rest", "end -> rest given F"]
    out += ["| Model | Scorecard misses (of 18, seeds 7-11) | " + " | ".join(k.replace(" | ", " given ") for k, _ in C.ITEMS) + " | Oddity misses (of 9) | Decode rate | "
            + " | ".join(EX) + " | First glyphs per rest |", "|---|---:|" + "---:|" * (len(C.ITEMS) + 5),
            f"| Voynich {Lg} | - | " + " | ".join(f"{vp[k]:.2f}" for k, _ in C.ITEMS) + " | - | - | " + " | ".join(f"{vs[k]:.2f}" for k in EX) + f" | {per_rest(P):.2f} |"]
    sm, pv, om, dr, fr, sx = [], collections.defaultdict(list), [], [], [], collections.defaultdict(list)
    for seed in SEEDS:
        TT, used = gen(toks, spell, seed, best); _, m = L250.score(TT, tv, dv); sm.append(len(m)); pa = C.as_paras(TT); pp = C.profile(pa, 3); ss = sep(pa, 3)
        for k, _ in C.ITEMS: pv[k].append(pp[k])
        for k in EX: sx[k].append(ss[k])
        om.append(sum(C.miss(k, kind, pp[k], vp[k]) for k, kind in C.ITEMS))
        ws = [w for pg in TT for para in pg for ln in para for w in ln]; dr.append(sum(dec.get((w[0], w[1:])) == u for w, u in zip(ws, used)) / len(ws)); fr.append(per_rest(pa))
        print(f"seed {seed}: scorecard {len(m)} {sorted(m)}, oddity misses {om[-1]} " + str({k: round(pp[k], 2) for k, _ in C.ITEMS}) + f", sep {ss}, decode {dr[-1]:.3f}", file=sys.stderr, flush=True)
    out.append(f"| T335 (beta {best}) | {statistics.mean(sm):.1f} ({', '.join(map(str, sm))}) | " + " | ".join(f"{statistics.mean(pv[k]):.2f}" for k, _ in C.ITEMS)
               + f" | {statistics.mean(om):.1f} ({', '.join(map(str, om))}) | {statistics.mean(dr):.3f} | " + " | ".join(f"{statistics.mean(sx[k]):.2f}" for k in EX)
               + f" | {statistics.mean(fr):.2f} |")
    ok = abs(BETAS.index(rec) - BETAS.index(CTL_BETA)) <= 1; lim = 3.9 if Lg == "A" else .5
    sup = statistics.mean(om) <= 1 and statistics.mean(sm) <= lim and statistics.mean(dr) >= .9
    out.append(f"\n- Control {'pass' if ok else 'FAIL'}. Scorecard misses {statistics.mean(sm):.1f} (limit {lim}), oddity misses {statistics.mean(om):.1f} (limit 1), decode {statistics.mean(dr):.3f} (limit .90).")
    out.append(f"- Verdict {Lg}: {'control-failed' if not ok else 'supported' if sup else 'refuted'}\n")
    print("\n".join(out))
