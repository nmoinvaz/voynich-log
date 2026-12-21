"""T384b: are the commonest words written whole from memory, exempt from the junction? Per in-line pair: e = previous word's last
glyph, f = next word's first glyph, rest = next word minus f. Rests seen >= 10 times with >= 2 first glyphs, split into thirds of
token mass (H commonest, M, L). gain = log P(f | rest, e) - log P(f | rest), P(f | rest, e) ~ P(f | rest) r(e, f), r the global
junction ratio; both fitted on the other half of the pages. share = sum gain / sum -log P(f | rest); rho = share(H) / share(L).
Controls: surrogates redraw each first glyph among its rest's alternatives, with r on every class (uniform) or not on H (exempt).
Usage: t384_memorized.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402

MINTOK, SEEDS, NBOOT, EPS = 10, range(5), 300, .1


def pairs(L, lay):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        if lg != lay: continue
        for k in range(1, len(ws)):
            cur = tuple(ws[k])
            if gaps[k] or len(cur) < 2: continue
            out.append((pg, ws[k - 1][-1], cur[0], cur[1:]))
    return out


def classes(P):
    c = collections.Counter(p[3] for p in P); alt = collections.defaultdict(set)
    for p in P: alt[p[3]].add(p[2])
    keep = sorted((x for x in c if c[x] >= MINTOK and len(alt[x]) >= 2), key=lambda x: -c[x]); tot = sum(c[x] for x in keep); cl, cum = {}, 0
    for x in keep: cl[x] = "H" if cum < tot / 3 else "M" if cum < 2 * tot / 3 else "L"; cum += c[x]
    return cl, {x: sorted(alt[x]) for x in keep}


def junction(P):
    ce = collections.Counter(p[1] for p in P); cf = collections.Counter(p[2] for p in P); cef = collections.Counter((p[1], p[2]) for p in P); n = len(P)
    return lambda e, f: (cef[(e, f)] + 1) / (ce[e] * cf[f] / n + 1)


def score(P, cl, alt, fold):
    """Per (page, class): [sum gain, sum entropy], each half scored with the model fitted on the other half."""
    out = collections.defaultdict(lambda: [0., 0.])
    for h in (0, 1):
        tr = [p for p in P if fold[p[0]] != h]; te = [p for p in P if fold[p[0]] == h and p[3] in cl]
        r = junction(tr); crf = collections.Counter((p[3], p[2]) for p in tr); cr = collections.Counter(p[3] for p in tr)
        for pg, e, f, rest in te:
            S = alt[rest]; pr = {g: (crf[(rest, g)] + EPS) / (cr[rest] + EPS * len(S)) for g in S}
            z = sum(pr[g] * r(e, g) for g in S); gain = math.log(pr[f] * r(e, f) / z) - math.log(pr[f])
            o = out[(pg, cl[rest])]; o[0] += gain; o[1] += -math.log(pr[f])
    return out


def rho(sc, pages):
    s = {k: [0., 0.] for k in "HML"}
    for pg in pages:
        for k in "HML":
            v = sc.get((pg, k))
            if v: s[k][0] += v[0]; s[k][1] += v[1]
    sh = {k: s[k][0] / s[k][1] if s[k][1] else float("nan") for k in "HML"}
    return sh["H"] / sh["L"] if sh["L"] else float("nan"), sh


def surrogate(P, cl, alt, exempt, rnd):
    r = junction(P); crf = collections.Counter((p[3], p[2]) for p in P); out = []
    for pg, e, f, rest in P:
        if rest in cl:
            S = alt[rest]; w = [crf[(rest, g)] * (1 if exempt and cl[rest] == "H" else r(e, g)) for g in S]
            f = rnd.choices(S, w)[0]
        out.append((pg, e, f, rest))
    return out


def run(P, rnd):
    cl, alt = classes(P); pages = sorted({p[0] for p in P}); sh = pages[:]; rnd.shuffle(sh); fold = {pg: i % 2 for i, pg in enumerate(sh)}
    uni = [rho(score(surrogate(P, cl, alt, False, random.Random(s)), cl, alt, fold), pages)[0] for s in SEEDS]
    exm = [rho(score(surrogate(P, cl, alt, True, random.Random(100 + s)), cl, alt, fold), pages)[0] for s in SEEDS]
    ctl = max(exm) < min(uni) and statistics.mean(uni) - statistics.mean(exm) >= .5
    res = dict(cl=cl, uni=uni, exm=exm, ctl=ctl)
    if ctl:
        sc = score(P, cl, alt, fold); v, shares = rho(sc, pages)
        boot = sorted(rho(sc, [rnd.choice(pages) for _ in pages])[0] for _ in range(NBOOT))
        lo, hi = boot[int(.025 * NBOOT)], boot[int(.975 * NBOOT) - 1]; mid = (statistics.mean(uni) + statistics.mean(exm)) / 2
        verdict = ("exempt (common words resist the junction)" if v < mid and hi < min(uni) else
                   "uniform (common words bend like rare ones)" if v > mid and lo > max(exm) and not lo > max(uni) else
                   "common words bend more" if lo > max(uni) else "undecided")
        res.update(v=v, shares=shares, lo=lo, hi=hi, verdict=verdict)
    return res


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); rnd = random.Random(384)
    L = lines(repo / src)
    md = [f"## T384b: commonest words exempt from the junction? ({src})\n",
          f"In-line pairs; rests seen >= {MINTOK} times with >= 2 first glyphs, thirds of token mass (H, M, L). share = junction gain / first-glyph "
          f"entropy given the rest, cross-fitted on page halves. rho = share(H) / share(L). Surrogates: {len(SEEDS)} seeds each; Voynich interval: "
          f"{NBOOT} page bootstraps.\n"]
    for lay in ("A", "B"):
        P = pairs(L, lay); R = run(P, rnd); cl = R["cl"]; cnt = collections.Counter(cl[p[3]] for p in P if p[3] in cl)
        top = sorted((x for x in cl if cl[x] == "H"), key=lambda x: -sum(1 for p in P if p[3] == x))
        md += [f"### Layout {lay}: {len(P)} pairs; class tokens H {cnt['H']} ({len(top)} rests: {', '.join(''.join(x) for x in top[:8])}), "
               f"M {cnt['M']} ({sum(1 for x in cl if cl[x] == 'M')} rests), L {cnt['L']} ({sum(1 for x in cl if cl[x] == 'L')} rests)\n",
               "| Text | rho = share(H) / share(L) |", "|---|---|",
               f"| Surrogate, uniform junction (5 seeds) | {', '.join(f'{x:.2f}' for x in R['uni'])} |",
               f"| Surrogate, H exempt (5 seeds) | {', '.join(f'{x:.2f}' for x in R['exm'])} |"]
        if R["ctl"]:
            s = R["shares"]
            md += [f"| Voynich | {R['v']:.2f} (95% {R['lo']:.2f} to {R['hi']:.2f}) |", "",
                   f"Voynich shares: H {s['H']:.3f}, M {s['M']:.3f}, L {s['L']:.3f}.", "", f"- Controls pass. Verdict ({lay}): {R['verdict']}\n"]
        else:
            md += ["", f"- Controls FAIL for {lay}: the Voynich is not scored.\n"]
    md.append("- Rule (posted on #28 before the run): exempt if rho < midpoint of the two surrogate means and its upper bound < the uniform "
              "minimum; uniform if rho > midpoint and its lower bound > the exempt maximum; common words bend more if the lower bound > the "
              "uniform maximum; else undecided. Controls: every exempt seed below every uniform seed, means >= .5 apart.")
    outp.write_text("\n".join(md)); print("\n".join(md))
