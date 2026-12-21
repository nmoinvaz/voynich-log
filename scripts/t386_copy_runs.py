"""T386 test 9: does the line-above echo come in copied runs (a scribe copying his own draft line for line), or as single words
(glancing up while composing)? A copyist who repeats part of the line above (dittography) copies runs: where a lower word matches a
word of the line above, the next lower word also matches the next upper word. Single-word echoes do not continue.
Statistic K = continuation rate with the line above minus the same rate with the line two above (lines of one paragraph).
Continuation rate: among lower words k (not line-last) found at a non-final place j of the upper line, the share whose next word
equals upper word j+1 (any such j). Bootstrap over pages (1000).
Controls, planted at the rate that gives the Voynich's own lag-1 word excess (u1 - u2): the Voynich with each page's lines shuffled
(vocabulary kept, no contact), Latin and German Bible poured into the Voynich's lines. G: single words copied from straight above.
C: runs of 2-3 words copied from the line above (half the upper line's start to the lower line's start, half straight above).
Usage: t386_copy_runs.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [control]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t386_common import bible_words, load, pour, shuffle_lines  # noqa: E402

NBOOT, NSEED, SEED = 1000, 10, 386


def triples(L):
    """(page, lower words, line above, line two above) for three consecutive lines of one paragraph on one page."""
    out = []
    for i in range(2, len(L)):
        a, b, c = L[i - 2], L[i - 1], L[i]
        if a[1] == b[1] == c[1] and not c[4] and not b[4] and not a[5] and not b[5]: out.append((c[1], c[2], b[2], a[2]))
    return out


def stats(low, up):
    pos = collections.defaultdict(list)
    for j, w in enumerate(up): pos[w].append(j)
    u = sum(w in pos for w in low); n = c = 0
    for k in range(len(low) - 1):
        js = [j for j in pos.get(low[k], ()) if j + 1 < len(up)]
        if js: n += 1; c += any(up[j + 1] == low[k + 1] for j in js)
    return u, len(low), n, c


def per_page(T):
    P = collections.defaultdict(lambda: [0] * 8)
    for pg, low, u1, u2 in T:
        acc = P[pg]
        for i, v in enumerate(stats(low, u1) + stats(low, u2)): acc[i] += v
    return P


def summary(P, pages=None):
    s = [0] * 8
    for pg in (pages if pages is not None else P):
        for i, v in enumerate(P[pg]): s[i] += v
    u1, n1, m1, c1, u2, n2, m2, c2 = s
    return dict(u1=u1 / max(n1, 1), u2=u2 / max(n2, 1), c1=c1 / max(m1, 1), c2=c2 / max(m2, 1), m1=m1, m2=m2,
                K=c1 / max(m1, 1) - c2 / max(m2, 1), du=u1 / max(n1, 1) - u2 / max(n2, 1))


def boot(P, r):
    pg = sorted(P); ks = []
    for _ in range(NBOOT): ks.append(summary(P, [r.choice(pg) for _ in pg])["K"])
    ks.sort(); return ks[int(.025 * NBOOT)], ks[int(.975 * NBOOT) - 1], statistics.pstdev(ks)


def starts(T):
    """Lower lines opening with the upper line's first two words, or with its last two (counts for lag 1 and lag 2)."""
    s = [0, 0, 0, 0]
    for _, low, u1, u2 in T:
        if len(low) < 2: continue
        for i, up in ((0, u1), (1, u2)):
            if len(up) >= 2 and low[:2] == up[:2]: s[i] += 1
            if len(up) >= 2 and low[:2] == up[-2:]: s[2 + i] += 1
    return s


def plant(L, kind, rate, seed):
    """Copy from the line above (as already written): G single words straight above; C runs of 2-3 words."""
    r = random.Random(seed); out = []
    for i, l in enumerate(L):
        ws = list(l[2])
        if i and out[-1][1] == l[1] and not l[4] and not out[-1][5] and len(ws) >= 2:
            up = out[-1][2]; oa, _ = offsets(up); ob, _ = offsets(ws)
            if kind == "G":
                for k in range(1, len(ws)):
                    if r.random() < rate: ws[k] = up[cover(up, oa, ob[k])]
            elif r.random() < rate:
                m = min(r.choice((2, 3)), len(ws), len(up))
                if m >= 2:
                    if r.random() < .5: ws[:m] = up[:m]
                    else:
                        k0 = r.randrange(len(ws) - m + 1); j0 = min(cover(up, oa, ob[k0]), len(up) - m); ws[k0:k0 + m] = up[j0:j0 + m]
        out.append((l[0], l[1], ws, l[3], l[4], l[5]))
    return out


def calibrated(base, kind, target, seed):
    """Rate giving an added lag-1 word excess equal to target, by one linear rescale from a trial rate."""
    d0 = summary(per_page(triples(base)))["du"]; trial = .05 if kind == "G" else .15
    d1 = summary(per_page(triples(plant(base, kind, trial, seed))))["du"]
    return max(1e-4, min(.9, trial * target / max(d1 - d0, 1e-4)))


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src)
    VT = triples(L); VP = per_page(VT); V = summary(VP); target = max(V["du"], .01)
    bases = [("Voynich, lines shuffled within page", shuffle_lines(L, SEED))]
    for lang in ("Latin", "German"): bases.append((f"{lang} Bible in the Voynich's lines", pour(L, bible_words(bib, lang))))
    rows = []; res = {}
    for name, base in bases:
        b0 = summary(per_page(triples(base))); rows.append((name, "plain", "", b0, None))
        for kind in ("G", "C"):
            rate = calibrated(base, kind, target, SEED); ks, dus = [], []
            for s in range(NSEED):
                m = summary(per_page(triples(plant(base, kind, rate, SEED + 1 + s)))); ks.append(m["K"]); dus.append(m["du"])
            res[(name, kind)] = ks
            rows.append((name, kind, f"{rate:.3f}", dict(K=statistics.mean(ks), du=statistics.mean(dus), c1=None), (min(ks), max(ks))))
        print(name, {k: (round(statistics.mean(v), 4), round(min(v), 4), round(max(v), 4)) for k, v in res.items() if k[0] == name}, file=sys.stderr, flush=True)
    lo, hi, se = boot(VP, r)
    ctl = [min(res[(n, "C")]) > max(res[(n, "G")]) and statistics.mean(res[(n, "C")]) - statistics.mean(res[(n, "G")]) >= 3 * se for n, _ in bases]
    vg, vc = statistics.mean(res[(bases[0][0], "G")]), statistics.mean(res[(bases[0][0], "C")]); mid = (vg + vc) / 2
    if not all(ctl): verdict = "control-failed"
    elif sys.argv[7:] == ["control"]: verdict = "controls only"
    elif lo > 0 and V["K"] >= mid: verdict = "supported: the line-above echo comes in copied runs"
    elif hi < mid: verdict = "refuted: the line-above echo is not mainly copied runs"
    else: verdict = "undecided"
    st = starts(VT)
    md = [f"## T386 test 9: copied runs from the line above ({src})\n",
          f"Triples of consecutive lines in one paragraph: {len(VT)}. u = share of lower words found in the upper line; continuation c = "
          "share of matched lower words whose next word is the upper match's next word. K = c(line above) - c(two lines above).\n",
          "| Text | Model | Rate | u1 - u2 | K | K range over seeds |", "|---|---|---:|---:|---:|---|"]
    for name, kind, rate, m, rg in rows:
        md.append(f"| {name} | {kind} | {rate} | {m['du']:+.4f} | {m['K']:+.4f} | {'' if rg is None else f'{rg[0]:+.4f} to {rg[1]:+.4f}'} |")
    if sys.argv[7:] != ["control"]:
        md.append(f"| Voynich ({src}) | real | | {V['du']:+.4f} | {V['K']:+.4f} | 95% CI {lo:+.4f} to {hi:+.4f} |")
        md += ["", f"Voynich: u1 {V['u1']:.4f}, u2 {V['u2']:.4f}; continuation c1 {V['c1']:.4f} ({V['m1']} matched words), c2 {V['c2']:.4f} ({V['m2']}).",
               f"Run share estimate (K - G mean) / (C mean - G mean) on the shuffled-Voynich base: {(V['K'] - vg) / max(vc - vg, 1e-9):.2f}.",
               f"Lower lines opening with the upper line's first two words: lag 1 {st[0]}, lag 2 {st[1]}; with its last two words: lag 1 {st[2]}, lag 2 {st[3]}."]
    md += ["", f"- Controls (each base: every C seed above every G seed, mean gap >= 3 x Voynich bootstrap SE {se:.4f}): "
           + ", ".join(f"{n}: {'pass' if ok else 'FAIL'}" for (n, _), ok in zip(bases, ctl)),
           f"- Threshold: midpoint of G and C means on the shuffled-Voynich base = {mid:+.4f}.",
           "- Rule, fixed before the run: supported if the Voynich's K CI excludes 0 and K >= the midpoint; refuted if the CI's upper bound "
           "is below the midpoint; else undecided. Both transcriptions.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
