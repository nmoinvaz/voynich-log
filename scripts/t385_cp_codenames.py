"""T385c' (post hoc, exploratory): D = Delta(hapax) - Delta(rare). Within each class (hapax tokens; tokens of types used 2-4 times), high = top 20%
of the T337 E1 scores, low = bottom 50%; Delta = X/df(high) - X/df(low subsampled to high's size), X/df against an even rate per mid-line word.
Page style moves both classes alike; code names on some pages move only the hapax class. Null: hapax/rare labels permuted within page.
Controls replaced after T385c failed (nmoinvaz/voynich-log#29). Usage: t385_cp_codenames.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_hapax_explore as E  # noqa: E402
from nulls_hapax_confirm import lines_from  # noqa: E402
from t385_c_codenames import T, plant_on, tokshare_of, xdf  # noqa: E402

NSUB, NPERM, NSUBP = 200, 1000, 10


def class_delta(items, ts, r, nsub):
    """items: (page, score). Ties broken at random."""
    s = sorted(items, key=lambda x: (x[1], r.random())); n = len(s)
    hi = [p for p, _ in s[n - round(.2 * n):]]; lo = [p for p, _ in s[:n // 2]]
    return xdf(ts, hi) - statistics.mean(xdf(ts, r.sample(lo, len(hi))) for _ in range(nsub))


def test(P, r):
    tc = collections.Counter(w for p in P for l in p["lines"] for w in l); ts = tokshare_of(P)
    toks = [(pg, sum(v), tc[w]) for w, pg, v in E.token_sides(P) if tc[w] <= 4]
    H = [(pg, s) for pg, s, c in toks if c == 1]; R = [(pg, s) for pg, s, c in toks if c >= 2]
    dh, dr = class_delta(H, ts, r, NSUB), class_delta(R, ts, r, NSUB); d = dh - dr
    bypg = collections.defaultdict(lambda: [[], 0])
    for pg, s, c in toks: bypg[pg][0].append(s); bypg[pg][1] += c == 1
    null = []
    for _ in range(NPERM):
        h, rr = [], []
        for pg, (ss, nh) in bypg.items():
            sh = r.sample(ss, len(ss)); h += [(pg, x) for x in sh[:nh]]; rr += [(pg, x) for x in sh[nh:]]
        null.append(class_delta(h, ts, r, NSUBP) - class_delta(rr, ts, r, NSUBP))
    p = (1 + sum(x >= d for x in null)) / (NPERM + 1)
    oc = "name-like" if d > 0 and p < .01 else "not name-like" if p >= .05 else "undecided"
    return dict(nh=len(H), nr=len(R), dh=dh, dr=dr, d=d, p=p, outcome=oc)


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); outp = Path(sys.argv[5])
    md = ["# T385c': B one-offs as code names, against rare words (post hoc, exploratory)\n",
          "Controls replaced after T385c failed; rule posted in nmoinvaz/voynich-log#29 before this run. Mid-line B tokens of types used once (hapax) or 2-4 times (rare), "
          f"scored as T337 E1. Delta per class as in T385c; D = Delta(hapax) - Delta(rare). Null: class labels permuted within page, {NPERM} times.\n",
          "| Transcription | Text | Hapax / rare tokens | Delta hapax | Delta rare | D | p (D > 0) | Outcome |", "|---|---|---|---:|---:|---:|---:|---|"]
    V = []
    for name, rows in (("ZL", T.zl_lines(repo)), ("IT2a", lines_from(repo / "voynich_20261028/data/IT2a-n.txt"))):
        P = T.build(rows, "B", hdr); r = random.Random(3853)
        Pn, mn, _ = plant_on(P, .01, 91); Pc, mc, kc = plant_on(P, .01, 91, .2); res = {}
        for role, nm, X in (("null", f"Control: {mn} nulls at random gaps, all pages", Pn), ("name", f"Control: {mc} names on {kc} pages (20%)", Pc), ("v", "Voynich B", P)):
            x = test(X, r); res[role] = x
            md.append(f"| {name} | {nm} | {x['nh']} / {x['nr']} | {x['dh']:+.2f} | {x['dr']:+.2f} | {x['d']:+.2f} | {x['p']:.4f} | {x['outcome']} |")
            print(md[-1], file=sys.stderr, flush=True)
        V.append((name, res["name"]["outcome"] == "name-like" and res["null"]["outcome"] == "not name-like", res["v"]["outcome"]))
    ctl = all(v[1] for v in V); outs = [v[2] for v in V]
    verdict = ("control-failed" if not ctl else "supported (name-like)" if all(o == "name-like" for o in outs) else
               "refuted (not name-like)" if all(o == "not name-like" for o in outs) else "undecided")
    md += ["", "- Rule: name-like if D > 0 with p < .01; not name-like if p >= .05; else undecided. Controls: names planted on 20% of pages must be name-like; "
           "nulls at random gaps must not.", "- Controls: " + "; ".join(f"{n}: {'pass' if ok else 'FAIL'}" for n, ok, _ in V),
           f"- Verdict (exploratory): {verdict} (" + "; ".join(f"{n}: {o}" for n, _, o in V) + ")\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
