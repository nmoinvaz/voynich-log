"""T336: T335's left-to-right scribe with family-shaped homophones. Under each first glyph, a unit's spellings are one-edit neighbors of
each other where possible and spread over the six book sextiles, so the scribe always has a local near-variant to write.
Usage: t336_family_homophones.py REPO BIBLES WORK DL LAYOUT"""
import collections, json, statistics, sys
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
from t335_left_to_right import generate, glyph_tables, sep  # noqa: E402

T = C.T
BETAS, SIGMAS, SEEDS, CTL_BETA = (0, .5, 1, 1.5, 2), (1, 2, 3), range(7, 12), 1


def family_tables(TB, toks):
    """As T335, but a rest left after the seed pass goes to a unit that already holds a one-edit neighbor under the same first glyph,
    the one with the largest deficit in the rest's sextile; with no such unit, the largest sextile deficit overall."""
    by_g = collections.defaultdict(dict)
    for r, c in TB.fam.items():
        for g, v in c.items(): by_g[g][r] = v
    fu = collections.Counter(toks); nu = sum(fu.values()); order = sorted(fu, key=lambda u: (-fu[u], u))
    spell = collections.defaultdict(lambda: collections.defaultdict(list)); dec = {}
    for g in sorted(by_g):
        rests = sorted(by_g[g], key=lambda r: (-by_g[g][r], r)); nt = collections.Counter(); got = collections.Counter()
        for r in rests: nt[TB.table[r]] += by_g[g][r]
        for u, r in zip(order, rests): spell[u][g].append(r); dec[(g, r)] = u; got[(u, TB.table[r])] += by_g[g][r]
        for r in rests[len(order):]:
            t = TB.table[r]; deficit = lambda u: (fu[u] / nu - got[(u, t)] / nt[t], u)
            near = [u for u in order if any(one_edit(r, x) for x in spell[u][g])]
            u = max(near or fu, key=deficit); spell[u][g].append(r); dec[(g, r)] = u; got[(u, t)] += by_g[g][r]
    for u in order:
        if not spell[u]:
            d = max((x for x in order if sum(map(len, spell[x].values())) > 1), key=lambda x: (sum(map(len, spell[x].values())), x))
            g = max(spell[d], key=lambda g: (len(spell[d][g]), g)); r = spell[d][g].pop(); spell[u][g].append(r); dec[(g, r)] = u
    return by_g, spell, dec


def near_share(spell):
    """Token-free table check: share of a unit's same-glyph spelling pairs that are one edit apart."""
    n = k = 0
    for gs in spell.values():
        for rs in gs.values():
            for i in range(len(rs)):
                for j in range(i + 1, min(len(rs), i + 30)): n += 1; k += one_edit(rs[i], rs[j])
    return k / max(n, 1)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); TB = Tables(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    allf = collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln); Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Gm, S0 = cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    tv, dv = traits(V), dist(V); toks = L250.setup(N, V, "German", bib, dl, Lg); ctl = L250.setup(N, V, "English", bib, dl, Lg)
    by_g, spell, dec = family_tables(TB, toks); _, cspell, _ = family_tables(TB, ctl); _, s335, _ = glyph_tables(TB, toks)
    gen = lambda tk, sp, seed, beta, sg: generate(TB, by_g, sp, Pg, tk, sk, ratio, M, beta, Gm, sg, seed, **hab)
    P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vj = junction_z(P, 3)
    target = junction_z(C.as_paras(gen(ctl, cspell, 99, CTL_BETA, S0)[0]), 3)
    rec = min(BETAS, key=lambda b: abs(junction_z(C.as_paras(gen(toks, spell, 6, b, S0)[0]), 3) - target))
    fz = {b: junction_z(C.as_paras(gen(toks, spell, 5, b, S0)[0]), 3) for b in BETAS}; best = min(BETAS, key=lambda b: abs(fz[b] - vj))
    fs = {s: len(L250.score(gen(toks, spell, 5, best, s)[0], tv, dv)[1]) for s in SIGMAS}; sg = min(SIGMAS, key=lambda s: (fs[s], -s))
    ok = abs(BETAS.index(rec) - BETAS.index(CTL_BETA)) <= 1
    out = [f"### Layout {Lg} ({len(dec)} spellings over {len(set(toks))} units; same-glyph spelling pairs one edit apart: T336 {near_share(spell):.3f}, T335 {near_share(s335):.3f}; "
           f"gamma {Gm}, lam {hab['lam']}, phi {hab['phi']})\n",
           f"- beta recovery (sigma {S0}): English at beta {CTL_BETA} gives junction z {target:.1f}; recovered beta {rec} ({'PASS' if ok else 'FAIL'})",
           "- Fit on seed 5, junction z by beta: " + ", ".join(f"{b}: {z:.1f}" for b, z in fz.items()) + f"; Voynich {vj:.1f} -> beta {best}",
           "- Fit on seed 5, scorecard misses by sigma: " + ", ".join(f"{s}: {m}" for s, m in fs.items()) + f" -> sigma {sg}\n"]
    print("\n".join(out), file=sys.stderr, flush=True)
    vp = C.profile(P, 3); vs = sep(P, 3); EX = ["end -> F given rest", "end -> rest given F"]
    out += ["| Model | Scorecard misses (of 18, seeds 7-11) | " + " | ".join(k.replace(" | ", " given ") for k, _ in C.ITEMS) + " | Oddity misses (of 9) | Decode rate | "
            + " | ".join(EX) + " | First glyphs per rest |", "|---|---:|" + "---:|" * (len(C.ITEMS) + 5),
            f"| Voynich {Lg} | - | " + " | ".join(f"{vp[k]:.2f}" for k, _ in C.ITEMS) + " | - | - | " + " | ".join(f"{vs[k]:.2f}" for k in EX) + f" | {per_rest(P):.2f} |"]
    sm, pv, om, dr, fr, sx, missed = [], collections.defaultdict(list), [], [], [], collections.defaultdict(list), collections.Counter()
    for seed in SEEDS:
        TT, used = gen(toks, spell, seed, best, sg); _, m = L250.score(TT, tv, dv); sm.append(len(m)); missed.update(m); pa = C.as_paras(TT); pp = C.profile(pa, 3); ss = sep(pa, 3)
        for k, _ in C.ITEMS: pv[k].append(pp[k])
        for k in EX: sx[k].append(ss[k])
        om.append(sum(C.miss(k, kind, pp[k], vp[k]) for k, kind in C.ITEMS))
        ws = [w for pg in TT for para in pg for ln in para for w in ln]; dr.append(sum(dec.get((w[0], w[1:])) == u for w, u in zip(ws, used)) / len(ws)); fr.append(per_rest(pa))
        print(f"seed {seed}: scorecard {len(m)} {sorted(m)}, oddity misses {om[-1]} " + str({k: round(pp[k], 2) for k, _ in C.ITEMS}) + f", decode {dr[-1]:.3f}", file=sys.stderr, flush=True)
    out.append(f"| T336 (beta {best}, sigma {sg}) | {statistics.mean(sm):.1f} ({', '.join(map(str, sm))}) | " + " | ".join(f"{statistics.mean(pv[k]):.2f}" for k, _ in C.ITEMS)
               + f" | {statistics.mean(om):.1f} ({', '.join(map(str, om))}) | {statistics.mean(dr):.3f} | " + " | ".join(f"{statistics.mean(sx[k]):.2f}" for k in EX)
               + f" | {statistics.mean(fr):.2f} |")
    lim = 3.9 if Lg == "A" else .5; sup = statistics.mean(om) <= 1 and statistics.mean(sm) <= lim and statistics.mean(dr) >= .9
    out.append(f"\n- Traits missed (seeds of 5): " + ", ".join(f"{k} {v}" for k, v in sorted(missed.items())))
    out.append(f"- Control {'pass' if ok else 'FAIL'}. Scorecard misses {statistics.mean(sm):.1f} (limit {lim}), oddity misses {statistics.mean(om):.1f} (limit 1), decode {statistics.mean(dr):.3f} (limit .90).")
    out.append(f"- Verdict {Lg}: {'control-failed' if not ok else 'supported' if sup else 'refuted'}\n")
    print("\n".join(out))
