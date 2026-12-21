"""T439c3 (exploratory, after T439c): are the restart and the q/t/k loss after a stem two separate effects?

Looked at after T439c showed the q/t/k loss belongs to the landing word only. Pages with stem gaps; first glyphs of line
starts (LS), post-stem words (PG) and mid-line words (MID), as T439c, each page weighted by its PG count. Split the
first glyphs by T430's pen entry class: curve (o ch sh d a y s cth ckh cph e) or not (tall k t p f; other straight q l r).
1. Within curves only, fit PG's shares as a mixture a*LS + (1 - a)*MID by maximum likelihood; compare the fit with LS
   alone and MID alone (log-likelihood per PG token).
2. With that a, the non-curve share the mixture predicts for PG, against the observed one, and per glyph group.
95% CIs from 1,000 page bootstraps. No decision rule.
Usage: t439c3_curve_ban.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t430_stroke_junction as J  # noqa: E402
import t439c_stem_neighbors as N  # noqa: E402

SEED, NBOOT = 4397, 1000
CURVE = {g for g, c in J.PEN[1].items() if c == "curve"}
GROUPS = (("q", {"q"}), ("t, k, p, f", {"t", "k", "p", "f"}), ("l, r", {"l", "r"}))


def page_counts(toks):
    by = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for t in toks: by[t[0]][t[2]][N.first(t[3])] += 1
    return {p: d for p, d in by.items() if d["PG"] and d["MID"] and d["LS"]}


def shares(tab, pages, kind):
    acc = collections.Counter(); tot = 0.0
    for p in pages:
        d = tab[p]; w = sum(d["PG"].values()); n = sum(d[kind].values())
        for g, c in d[kind].items(): acc[g] += w * c / n
        tot += w
    return {g: v / tot for g, v in acc.items()}


def fit(tab, pages):
    ls, pg, mid = (shares(tab, pages, k) for k in ("LS", "PG", "MID"))
    cv = lambda s: {g: v / sum(s.get(h, 0) for h in CURVE) for g, v in s.items() if g in CURVE}
    lc, pc, mc = cv(ls), cv(pg), cv(mid); gs = set(pc) | set(lc) | set(mc)
    ll = lambda a: sum(pc.get(g, 0) * math.log(max(a * lc.get(g, 0) + (1 - a) * mc.get(g, 0), 1e-6)) for g in gs)
    best = max((k / 200 for k in range(201)), key=ll)
    nc = lambda s, sel: sum(v for g, v in s.items() if g in sel)
    noncurve = set(J.PEN[1]) - CURVE
    out = dict(a=best, ll_mix=ll(best), ll_ls=ll(1.0), ll_mid=ll(0.0), obs=nc(pg, noncurve), pred=best * nc(ls, noncurve) + (1 - best) * nc(mid, noncurve))
    for name, sel in GROUPS:
        out[name] = (nc(pg, sel), best * nc(ls, sel) + (1 - best) * nc(mid, sel))
    return out


def ci(xs):
    xs = sorted(x for x in xs if x == x); return f"({xs[int(.025 * len(xs))]:.3f} to {xs[int(.975 * len(xs)) - 1]:.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["## T439c3 (exploratory): restart and curve-first entry after a stem\n",
          "a = weight of the line-start profile in a mixture with mid-line, fitted on curve-led first glyphs only. Shares are page-matched "
          "(weighted by each page's post-stem count). 95% CIs from 1,000 page bootstraps.\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); tab = page_counts(N.tokens(L)); pages = sorted(tab); rnd = random.Random(SEED); r = fit(tab, pages)
        bs = [fit(tab, [pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT)]
        md += [f"### {v}: {len(pages)} pages\n", "| Quantity | Value (95% CI) |", "|---|---|",
               f"| a, line-start weight within curves | {r['a']:.3f} {ci([b['a'] for b in bs])} |",
               f"| Log-likelihood per post-stem curve token: mixture / line start alone / mid-line alone | {r['ll_mix']:.4f} / {r['ll_ls']:.4f} / {r['ll_mid']:.4f} |",
               f"| Non-curve share, observed | {r['obs']:.3f} {ci([b['obs'] for b in bs])} |",
               f"| Non-curve share, predicted by the mixture | {r['pred']:.3f} {ci([b['pred'] for b in bs])} |",
               f"| Observed / predicted | {r['obs'] / r['pred']:.3f} {ci([b['obs'] / b['pred'] for b in bs])} |"]
        for name, _ in GROUPS:
            o, p = r[name]
            md.append(f"| {name}: observed {o:.3f}, predicted {p:.3f}, ratio | {o / p:.3f} {ci([b[name][0] / b[name][1] for b in bs if b[name][1]])} |")
        md.append("")
    (outd / "t439c3.md").write_text("\n".join(md)); print("\n".join(md))
