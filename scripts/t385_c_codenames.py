"""T385c: are the B one-offs with the insertion signature (T337 E1 score) spread at an even rate per word, like nulls written on the fly,
or concentrated on some pages, like code names for some matter? Rules: nmoinvaz/voynich-log#29.
X/df: chi-square of a group's per-page counts against each page's share of mid-line tokens, over pages - 1.
Delta = X/df(high) - mean X/df(low subsampled to high's size). Null: high/low labels permuted among high + low tokens.
Usage: t385_c_codenames.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
from nulls_hapax_confirm import lines_from  # noqa: E402
from t338_339 import scored  # noqa: E402

T = NS.T
NSUB, NPERM, NSUBP, RATE = 200, 2000, 20, .01


def xdf(tokshare, keys):
    """Chi-square over df for the group's page counts (keys = list of page ids, one per token)."""
    n = len(keys); c = collections.Counter(keys)
    return sum((c[p] - n * s) ** 2 / (n * s) for p, s in tokshare.items()) / (len(tokshare) - 1)


def tokshare_of(P):
    t = collections.Counter()
    for p in P:
        for l in p["lines"]: t[p["page"]] += max(len(l) - 2, 0)
    tot = sum(t.values()); return {p: v / tot for p, v in t.items() if v}


def delta(hi, lo, ts, r, nsub):
    return xdf(ts, hi) - statistics.mean(xdf(ts, r.sample(lo, len(hi))) for _ in range(nsub))


def test(P, r):
    S = scored(P); ts = tokshare_of(P)
    hi = [x[4] for x, l in S if l == "high"]; lo = [x[4] for x, l in S if l == "low"]
    d = delta(hi, lo, ts, r, NSUB); both = hi + lo; null = []
    for _ in range(NPERM):
        sh = r.sample(both, len(both)); null.append(delta(sh[:len(hi)], sh[len(hi):], ts, r, NSUBP))
    p_hi = (1 + sum(x >= d for x in null)) / (NPERM + 1); p_lo = (1 + sum(x <= d for x in null)) / (NPERM + 1)
    out = dict(nh=len(hi), nl=len(lo), xh=xdf(ts, hi), xl=statistics.mean(xdf(ts, r.sample(lo, len(hi))) for _ in range(NSUB)),
               d=d, p_hi=p_hi, p_lo=p_lo, npages=len(ts), S=S)
    out["outcome"] = "name-like" if d > 0 and p_hi < .01 else "null-like" if d < 0 and p_lo < .01 else "undecided"
    return out


def plant_on(P, rate, seed, page_share=None):
    """Unique gibberish (T338 style: half of one type + half of another) inserted at in-line gaps; optionally only on a share of pages."""
    r = random.Random(seed); types = sorted({w for p in P for l in p["lines"] for w in l if len(w) >= 2})
    pages = sorted({p["page"] for p in P}); keep = set(r.sample(pages, max(1, round(page_share * len(pages))))) if page_share else set(pages)
    N = sum(len(l) for p in P for l in p["lines"])
    gaps = [(pi, li, k) for pi, p in enumerate(P) if p["page"] in keep for li, l in enumerate(p["lines"]) for k in range(1, len(l))]
    m = min(round(rate * N / (1 - rate)), len(gaps)); pick = sorted(r.sample(gaps, m), reverse=True)
    out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in P]
    for pi, li, k in pick:
        a, b = r.choice(types), r.choice(types); out[pi]["lines"][li].insert(k, a[:len(a) // 2] + b[len(b) // 2:])
    return out, m, len(keep)


def explore(P, S, hdr):
    """Section rates of high vs low hapaxes per mid-line token, and mean relative position in the line."""
    sec = {p["page"]: hdr.get(p["page"], {}).get("I") for p in P}; mid = collections.Counter()
    for p in P:
        for l in p["lines"]: mid[sec[p["page"]]] += max(len(l) - 2, 0)
    hs = collections.Counter(sec[x[4]] for x, l in S if l == "high"); ls = collections.Counter(sec[x[4]] for x, l in S if l == "low")
    rows = [(s, mid[s], hs[s], ls[s], 1000 * hs[s] / mid[s], 1000 * ls[s] / mid[s]) for s in sorted(mid) if mid[s] >= 300]
    pos = collections.defaultdict(list)
    for (sc, pi, li, k, pg), l in S:
        if l: pos[l].append((k - 1) / max(len(P[pi]["lines"][li]) - 3, 1))
    return rows, statistics.mean(pos["high"]), statistics.mean(pos["low"])


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); outp = Path(sys.argv[5])
    md = ["# T385c: B one-offs as code names or nulls\n", "Rules fixed in nmoinvaz/voynich-log#29 before the run. Mid-line B hapax tokens scored as T337 E1 / T338; "
          f"high = top 20%, low = bottom 50%. X/df against an even rate per mid-line word; Delta = X/df(high) - X/df(low, subsampled to high's size, {NSUB} draws). "
          f"Null: labels permuted among high + low tokens, {NPERM} times ({NSUBP} low subsamples each). Controls plant {RATE:.0%} of B tokens as unique gibberish.\n",
          "| Transcription | Text | High / low tokens | Pages | X/df high | X/df low | Delta | p (Delta > 0) | p (Delta < 0) | Outcome |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
    V = []; ex = []
    for name, rows in (("ZL", T.zl_lines(repo)), ("IT2a", lines_from(repo / "voynich_20261028/data/IT2a-n.txt"))):
        P = T.build(rows, "B", hdr); r = random.Random(385)
        Pn, mn, _ = plant_on(P, RATE, 91); Pc, mc, kc = plant_on(P, RATE, 91, .2)
        res = {}
        for role, nm, X in (("null", f"Control: {mn} nulls at random gaps, all pages", Pn), ("name", f"Control: {mc} names on {kc} pages (20%)", Pc), ("v", "Voynich B", P)):
            x = test(X, r); res[role] = x
            md.append(f"| {name} | {nm} | {x['nh']} / {x['nl']} | {x['npages']} | {x['xh']:.2f} | {x['xl']:.2f} | {x['d']:+.2f} | {x['p_hi']:.4f} | {x['p_lo']:.4f} | {x['outcome']} |")
            print(md[-1], file=sys.stderr, flush=True)
        ok = res["null"]["outcome"] == "null-like" and res["name"]["outcome"] == "name-like"; V.append((name, ok, res["v"]["outcome"]))
        rows_s, ph, pl = explore(P, res["v"]["S"], hdr); ex.append((name, rows_s, ph, pl))
    md += ["", "- Rule: name-like if Delta > 0 with p < .01; null-like if Delta < 0 with p < .01; else undecided. Controls must come out null-like and name-like.",
           "- Controls: " + "; ".join(f"{n}: {'pass' if ok else 'FAIL'}" for n, ok, _ in V)]
    ctl = all(ok for _, ok, _ in V); outs = [o for _, _, o in V]
    verdict = ("control-failed" if not ctl else "supported (name-like)" if all(o == "name-like" for o in outs) else
               "refuted (null-like)" if all(o == "null-like" for o in outs) else "undecided")
    md += [f"- Verdict: {verdict} (" + "; ".join(f"{n}: {o}" for n, _, o in V) + ")\n", "## Exploratory: by section and position in the line\n",
           "| Transcription | Section | Mid-line tokens | High | Low | High per 1,000 | Low per 1,000 |", "|---|---|---:|---:|---:|---:|---:|"]
    for name, rows_s, ph, pl in ex:
        md += [f"| {name} | {s} | {m:,} | {h} | {l} | {a:.1f} | {b:.1f} |" for s, m, h, l, a, b in rows_s]
    md += ["", "Mean relative position inside the line's middle words (0 = second word, 1 = second-to-last): "
           + "; ".join(f"{n}: high {ph:.3f}, low {pl:.3f}" for n, _, ph, pl in ex) + "\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
