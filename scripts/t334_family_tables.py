"""T334: decodable separable-edge cipher with tables built from Voynich word families. Each rest of a word (word minus its first
glyph) codes one plaintext unit; the first glyph is a free variant chosen by the junction (in-line) or the margin order (line start).
Usage: t334_family_tables.py REPO BIBLES WORK DL LAYOUT"""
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

T = C.T
BETAS, SEEDS, CTL_BETA, MU = (0, .5, 1, 1.5, 2), range(7, 12), 1, 1


class Tables:
    def __init__(self, V):
        ws, init, pfirst = [], [], []
        for pg in V:
            for para in pg:
                for li, ln in enumerate(para):
                    for k, w in enumerate(ln):
                        ws.append(w)
                        if k == 0: (pfirst if li == 0 else init).append(w[0])
        n = len(ws); self.fam = collections.defaultdict(collections.Counter); pos = collections.defaultdict(list)
        for i, w in enumerate(ws): self.fam[w[1:]][w[0]] += 1; pos[w[1:]].append(i / n)
        self.freq = {r: sum(c.values()) for r, c in self.fam.items()}
        self.table = {r: min(5, int(6 * statistics.mean(p))) for r, p in pos.items()}
        allf = collections.Counter(w[0] for w in ws); ci, cp = collections.Counter(init), collections.Counter(pfirst)
        share = lambda c, g: (c[g] + .5) / (sum(c.values()) + 1)
        self.S = {g: share(ci, g) / share(allf, g) for g in allf}; self.Sp = {g: share(cp, g) / share(allf, g) for g in allf}

    def assign(self, toks):
        """Rests to units, descending rest frequency, each to the unit with the largest remaining share deficit."""
        fu = collections.Counter(toks); nu = sum(fu.values()); nr = sum(self.freq.values()); got = collections.Counter(); rest_of = {}; units = collections.defaultdict(list)
        for r in sorted(self.freq, key=lambda r: (-self.freq[r], r)):
            u = max(fu, key=lambda u: (fu[u] / nu - got[u] / nr, u)); rest_of[r] = u; units[u].append(r); got[u] += self.freq[r]
        for u in sorted(fu, key=lambda u: (-fu[u], u)):
            if not units[u]:
                d = max(units, key=lambda x: (len(units[x]), x)); r = min(units[d], key=lambda r: (self.freq[r], r))
                units[d].remove(r); units[u].append(r); rest_of[r] = u
        return rest_of, units


def generate(TB, units, toks, sk, ratio, M, beta, gamma, sigma, seed, lam=1, phi=1):
    rnd = random.Random(seed); out, i, used = [], 0, []; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room):
        rs = units[tok]; ws = []
        for r in rs:
            v = TB.freq[r] * math.exp(-(TB.table[r] - c) ** 2 / (2 * sigma ** 2))
            if cur:
                if gamma and any(one_edit(r, p[1:]) for p in cur[-3:]): v *= 1 + gamma
                if len(r) + 1 > room: v *= phi
            if first_line: v *= lam ** (len(r) + 1)
            ws.append(v)
        r = rnd.choices(rs, ws)[0]; gs = list(TB.fam[r])
        if cur: gw = [TB.fam[r][g] * ratio(cur[-1][-1], g) ** beta for g in gs]
        else:
            Sx = TB.Sp if first_line else TB.S
            gw = [TB.fam[r][g] * Sx.get(g, 1) * (M(prev_open, g) ** MU if prev_open is not None else 1) for g in gs]
        return (rnd.choices(gs, gw)[0],) + tuple(r)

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


def junction_z(paras, seed, nperm=100):
    feats, pr = C.S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]; F, L = feats["F"], feats["L"]
    g = collections.defaultdict(list)
    for i, (_, _, s) in enumerate(p): g[s].append(i)
    g = [x for x in g.values() if len(x) > 1]; xs = [L[a] for a in A]; f = lambda bb: T.mi(collections.Counter(zip(xs, [F[b] for b in bb])))
    o = f(B); r = random.Random(seed); nul = []
    for _ in range(nperm):
        nb = B[:]
        for idx in g:
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nul.append(f(nb))
    return (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); TB = Tables(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Gm, Sg = cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    tv, dv = traits(V), dist(V); toks = L250.setup(N, V, "German", bib, dl, Lg); ctl = L250.setup(N, V, "English", bib, dl, Lg)
    rest_of, units = TB.assign(toks); _, cunits = TB.assign(ctl)
    gen = lambda tk, un, seed, beta: generate(TB, un, tk, sk, ratio, M, beta, Gm, Sg, seed, **hab)
    P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vj = junction_z(P, 3)
    target = junction_z(C.as_paras(gen(ctl, cunits, 99, CTL_BETA)[0]), 3)
    fz = {b: junction_z(C.as_paras(gen(toks, units, 5, b)[0]), 3) for b in BETAS}
    rec = min(BETAS, key=lambda b: abs(junction_z(C.as_paras(gen(toks, units, 6, b)[0]), 3) - target)); best = min(BETAS, key=lambda b: abs(fz[b] - vj))
    hom = sorted(len(v) for v in units.values())
    out = [f"### Layout {Lg} ({len(TB.freq)} rests over {len(units)} units; homophones per unit median {hom[len(hom) // 2]}, max {hom[-1]}; gamma {Gm}, sigma {Sg}, lam {hab['lam']}, phi {hab['phi']}, mu {MU})\n",
           f"- beta recovery: English at beta {CTL_BETA} gives junction z {target:.1f}; recovered beta {rec} ({'PASS' if abs(BETAS.index(rec) - BETAS.index(CTL_BETA)) <= 1 else 'FAIL'})",
           "- Fit on seed 5, junction z by beta: " + ", ".join(f"{b}: {z:.1f}" for b, z in fz.items()) + f"; Voynich {vj:.1f} -> beta {best}\n"]
    print("\n".join(out), file=sys.stderr, flush=True)
    vp = C.profile(P, 3)
    out += ["| Model | Scorecard misses (of 18, seeds 7-11) | " + " | ".join(k.replace(" | ", " given ") for k, _ in C.ITEMS) + " | Oddity misses (of 9) | Decode rate | First glyphs per rest |",
            "|---|---:|" + "---:|" * (len(C.ITEMS) + 3), f"| Voynich {Lg} | - | " + " | ".join(f"{vp[k]:.2f}" for k, _ in C.ITEMS) + f" | - | - | {per_rest(P):.2f} |"]
    sm, pv, om, dr, fr = [], collections.defaultdict(list), [], [], []
    for seed in SEEDS:
        TT, used = gen(toks, units, seed, best); _, m = L250.score(TT, tv, dv); sm.append(len(m)); pa = C.as_paras(TT); pp = C.profile(pa, 3)
        for k, _ in C.ITEMS: pv[k].append(pp[k])
        om.append(sum(C.miss(k, kind, pp[k], vp[k]) for k, kind in C.ITEMS))
        ws = [w for pg in TT for para in pg for ln in para for w in ln]; dr.append(sum(rest_of.get(w[1:]) == u for w, u in zip(ws, used)) / len(ws)); fr.append(per_rest(pa))
        print(f"seed {seed}: scorecard {len(m)} {sorted(m)}, oddity misses {om[-1]} " + str({k: round(pp[k], 2) for k, _ in C.ITEMS}) + f", decode {dr[-1]:.3f}", file=sys.stderr, flush=True)
    out.append(f"| T334 (beta {best}) | {statistics.mean(sm):.1f} ({', '.join(map(str, sm))}) | " + " | ".join(f"{statistics.mean(pv[k]):.2f}" for k, _ in C.ITEMS)
               + f" | {statistics.mean(om):.1f} ({', '.join(map(str, om))}) | {statistics.mean(dr):.3f} | {statistics.mean(fr):.2f} |")
    ok = abs(BETAS.index(rec) - BETAS.index(CTL_BETA)) <= 1; lim = 3.9 if Lg == "A" else .5
    sup = statistics.mean(om) <= 1 and statistics.mean(sm) <= lim and statistics.mean(dr) >= .9
    out.append(f"\n- Control {'pass' if ok else 'FAIL'}. Scorecard misses {statistics.mean(sm):.1f} (limit {lim}), oddity misses {statistics.mean(om):.1f} (limit 1), decode {statistics.mean(dr):.3f} (limit .90).")
    out.append(f"- Verdict {Lg}: {'control-failed' if not ok else 'supported' if sup else 'refuted'}\n")
    print("\n".join(out))
