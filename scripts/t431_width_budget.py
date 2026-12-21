"""T431: does the closer pad the word to a width?
Scribe's process tested: the scribe fills a set space per word, so after a wide body he picks a narrow closer. T419d found the
compensation in glyph counts (longer bodies take shorter closers). If it is about space on the page, it should be stronger in the
glyphs' real widths than in widths dealt to the glyphs at random.
Widths: advance widths of Landini's EVA Hand 1 font (voynich.nu EVA2.ttf, sha256 80862a77...), in font units. They add exactly
within a word (qokeedy = 3983 = the sum of its letters), and ch, sh and the benched gallows are drawn as c, s + h and c + gallows
+ h, so a word's width is the sum of its EVA letters' widths.
Word = body + closer (T419b split: closer = trailing [ao]?i*[nrlmsg] or y), tokens with a body and a closer.
C = Pearson r(body width, closer width). Null: 1,000 tables with the 25 letter widths permuted among the letters; p = share of
tables with r <= the real r. Also shown: D = the within-stratum part of r (T419d's baseline, strata page x body's last glyph,
computed exactly as within-stratum covariance / (sd_body sd_closer)) and its p over the same tables; glyph-count r for reference.
Rule: padding if p < .01 in ZL and IT2a, Naibbe and Timm have p >= .05, and the planted control is flagged (p < .01) in >= 9 of
10 seeds; refuted if the real r is at or above the null median in ZL and IT2a; else undecided.
Planted control (ZL tokens): closers shuffled within page x body's last glyph, then for each token two candidates from its stratum
and the one bringing the word nearer the page's mean width kept (T419d's plant, in widths).
Usage: t431_width_budget.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
from t419b_paradigms import split_voy  # noqa: E402

FONT = dict(a=532, b=592, c=575, d=573, e=552, f=524, g=758, h=638, i=294, j=550, k=585, l=446, m=700, n=565, o=520,
            p=532, q=612, r=602, s=532, t=782, u=608, v=524, x=583, y=589, z=586)
NTAB, NPLANT, SEED = 1000, 10, 431
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}


def tokens_voy(repo, f):
    out = []
    for lg, pg, ws, gaps, st, en in T.lines(repo / "voynich_20261028/data" / f):
        for w in ws:
            b, c = split_voy(w)
            if b and c != "-": out.append((pg, b, c))
    return out


def tokens_gen(repo, kind):
    out = []
    for k, pg in enumerate(C.text_pages(repo, kind)):
        for w in pg:
            b, c = split_voy(w)
            if b and c != "-": out.append((k, b, c))
    return out


def stats(toks, w):
    """Pearson r of body and closer widths, and its within-stratum part (strata page x body's last letter)."""
    wd = lambda s: sum(w[ch] for ch in s)
    cnt = collections.Counter(toks); n = sum(cnt.values()); sb = sc = sbb = scc = sbc = 0.0; st = collections.defaultdict(lambda: [0, 0.0, 0.0])
    cache = {}
    for (pg, b, c), k in cnt.items():
        if b not in cache: cache[b] = wd(b)
        if c not in cache: cache[c] = wd(c)
        x, y = cache[b], cache[c]; sb += k * x; sc += k * y; sbb += k * x * x; scc += k * y * y; sbc += k * x * y
        s = st[(pg, b[-1])]; s[0] += k; s[1] += k * x; s[2] += k * y
    vb, vc = sbb / n - (sb / n) ** 2, scc / n - (sc / n) ** 2; cov = sbc / n - sb * sc / n / n
    between = sum(m * (bx / m - sb / n) * (cy / m - sc / n) for m, bx, cy in st.values()) / n
    sd = math.sqrt(vb * vc) or 1e-12
    return cov / sd, (cov - between) / sd


def test(toks, rnd):
    r0, d0 = stats(toks, FONT); letters = sorted(FONT); vals = [FONT[x] for x in letters]; rs, ds = [], []
    for _ in range(NTAB):
        v = vals[:]; rnd.shuffle(v); r, d = stats(toks, dict(zip(letters, v))); rs.append(r); ds.append(d)
    rc, dc = stats(toks, dict.fromkeys(FONT, 1))
    return dict(n=len(toks), r=r0, med=statistics.median(rs), p=(1 + sum(x <= r0 for x in rs)) / (1 + NTAB),
                d=d0, dmed=statistics.median(ds), dp=(1 + sum(x <= d0 for x in ds)) / (1 + NTAB), rc=rc, dc=dc)


def plant(toks, rnd):
    wd = lambda s: sum(FONT[ch] for ch in s); st = collections.defaultdict(list)
    for i, (pg, b, c) in enumerate(toks): st[(pg, b[-1])].append(i)
    pm = collections.defaultdict(list)
    for pg, b, c in toks: pm[pg].append(wd(b) + wd(c))
    pm = {k: statistics.mean(v) for k, v in pm.items()}; out = list(toks)
    for idx in st.values():
        cs = [toks[i][2] for i in idx]
        for i in idx:
            pg, b, _ = toks[i]; a, z = rnd.choice(cs), rnd.choice(cs)
            out[i] = (pg, b, min((a, z), key=lambda c: abs(wd(b) + wd(c) - pm[pg])))
    return out


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    texts = {v: tokens_voy(repo, f) for v, f in FILES.items()}; texts["Naibbe"] = tokens_gen(repo, "naibbe"); texts["Timm"] = tokens_gen(repo, "timm")
    md = ["## T431: does the closer pad the word to a width?\n", "### Planted control (ZL tokens, closers re-picked toward the page's mean width)\n",
          "| Seed | r (font) | null median | p | D | D p |", "|---:|---:|---:|---:|---:|---:|"]
    hits = 0
    for k in range(NPLANT):
        r = test(plant(texts["ZL"], rnd), rnd); hits += r["p"] < .01
        md.append(f"| {k} | {r['r']:+.4f} | {r['med']:+.4f} | {r['p']:.3f} | {r['d']:+.4f} | {r['dp']:.3f} |"); print("plant", k, r["p"], file=sys.stderr, flush=True)
    ok = hits >= 9; md.append(f"\nPlanted control flagged in {hits}/{NPLANT} seeds: {'passed' if ok else 'FAILED'}.\n")
    md += ["### Texts\n", "| Text | Tokens | r (font widths) | Null median | p | r (glyph counts) | D (font) | D null median | D p | D (glyph counts) |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    res = {}
    for name, tk in texts.items():
        r = test(tk, rnd); res[name] = r; print(name, r, file=sys.stderr, flush=True)
        md.append(f"| {name} | {r['n']:,} | {r['r']:+.4f} | {r['med']:+.4f} | {r['p']:.3f} | {r['rc']:+.4f} | {r['d']:+.4f} | {r['dmed']:+.4f} | {r['dp']:.3f} | {r['dc']:+.4f} |")
    voy = [res["ZL"], res["IT2a"]]; gen_ok = all(res[g]["p"] >= .05 for g in ("Naibbe", "Timm"))
    verdict = ("control-failed: the planted padding is not detected" if not ok else
               "padding" if all(r["p"] < .01 for r in voy) and gen_ok else
               "refuted" if all(r["r"] >= r["med"] for r in voy) else "undecided")
    md.append(f"\nGenerators clear (p >= .05): {'yes' if gen_ok else 'no'}. Verdict: {verdict}\n")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
