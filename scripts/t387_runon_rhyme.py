"""T387: medical verse written run-on. A physician copying a rhymed regimen (like the Regimen sanitatis Salernitanum) often wrote the
verses as running text, so the rhyme would recur every verse's worth of words, not at the manuscript's line ends.
Measure: within each paragraph, R(k) = share of word pairs k words apart whose last L units match (L = 2 and 3; glyph units for the
Voynich, letters for Latin). r(k) = R(k) / R(k) of the same text with words shuffled within each paragraph (NSH copies). Bump B = the
largest r(k) - (r(k-2) + r(k+2)) / 2 for k in 4..12; z against B of the shuffled copies.
Voynich line-final and paragraph-final words ending in m are read with r (T375, T377). Latin texts are poured into the ZL paragraph
and line shapes, one word per Voynich word, verse line breaks dropped.
Rule, fixed before running: an L is usable when the Regimen (positive control) reaches z >= 5 and Bible Latin and Pliny (prose
negatives) stay under z 3. Supported: at a usable L, z >= 5 in ZL and IT2a with the bump lag in 4..12. Refuted: z < 3 in both at
every usable L. Otherwise undecided. Macer (unrhymed hexameters) is reported, not judged.
Exploratory, reported only: line-end rhyme of consecutive lines (T109's measure) with line-final m read as r, Regimen in its own lines.
Usage: t387_runon_rhyme.py REPO BIBLES WORK DL OUT.md"""
import html, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

LS, KS, KMAX, NSH, SEED = (2, 3), range(4, 13), 14, 200, 387
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}


def voynich_paras(path):
    """Paragraphs as word lists (glyph-unit tuples) and lines as word lists; line-final m read as r."""
    paras, cur, lns = [], [], []
    for _, _, ws, _, st, en in lines(path):
        ws = [tuple(w) for w in ws]
        if len(ws[-1]) >= 2 and ws[-1][-1] == "m": ws[-1] = ws[-1][:-1] + ("r",)
        if st and cur: paras.append(cur); cur = []
        cur += ws; lns.append(ws)
        if en: paras.append(cur); cur = []
    if cur: paras.append(cur)
    return paras, lns


def regimen_lines(dl):
    d = dl / "regimen"; out = []
    for p in (d / "pages.txt").read_text().split():
        t = (d / p).read_text(encoding="latin-1")
        for blk in re.findall(r"<p>(.*?)</p>", t, flags=re.S | re.I):
            ws = [clean(w) for w in html.unescape(re.sub(r"<[^>]+>", " ", blk)).split()]; ws = [w for w in ws if w]
            if ws: out.append(ws)
    return out


def macer_lines(repo):
    rows = [l.rstrip("\n").split("\t") for l in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")][1:]
    return [ws for r in rows for ws in [[clean(w) for w in r[-1].split() if clean(w)]] if ws]


def pliny_words(dl):
    t = (dl / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8")
    t = re.sub(r"<note.*?</note>", " ", t, flags=re.S); t = re.sub(r"<[^>]+>", " ", t)
    return [w for w in (clean(x) for x in html.unescape(t).split()) if w]


def pour(shape, words):
    """Words laid into the ZL paragraph shapes in order, until they run out."""
    it, out = iter(words), []
    for p in shape:
        q = [w for w, _ in zip(it, p)]
        if len(q) < len(p): break
        out.append([tuple(w) for w in q])
    return out


def rates(paras, L):
    hit, n = [0] * (KMAX + 1), [0] * (KMAX + 1)
    for p in paras:
        e = [w[-L:] for w in p]
        for k in range(1, KMAX + 1):
            for i in range(len(e) - k): n[k] += 1; hit[k] += e[i] == e[i + k]
    return [h / m if m else 0. for h, m in zip(hit, n)]


def bump(R, R0):
    r = [a / b if b else 0. for a, b in zip(R, R0)]
    return max((r[k] - (r[k - 2] + r[k + 2]) / 2, k) for k in KS), r


def test(paras, L, rnd):
    R = rates(paras, L); sh = []
    for _ in range(NSH):
        q = [rnd.sample(p, len(p)) for p in paras]; sh.append(rates(q, L))
    R0 = [statistics.mean(s[k] for s in sh) for k in range(KMAX + 1)]
    (b, k), r = bump(R, R0); nb = [bump(s, R0)[0][0] for s in sh]; mu, sd = statistics.mean(nb), statistics.pstdev(nb)
    return dict(B=b, k=k, z=(b - mu) / sd if sd else 0., r=r, words=sum(map(len, paras)))


def line_rhyme(lns, L, rnd):
    """T109-style: consecutive line-final words share their last L units, against line order shuffled within the text."""
    e = [l[-1][-L:] for l in lns]; obs = sum(a == b for a, b in zip(e, e[1:])) / max(len(e) - 1, 1); sh = []
    for _ in range(NSH):
        q = rnd.sample(e, len(e)); sh.append(sum(a == b for a, b in zip(q, q[1:])) / max(len(q) - 1, 1))
    mu, sd = statistics.mean(sh), statistics.pstdev(sh)
    return obs / mu if mu else 0., (obs - mu) / sd if sd else 0.


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    V = {k: voynich_paras(repo / f) for k, f in FILES.items()}; shape = V["ZL"][0]
    reg = regimen_lines(dl); mac = macer_lines(repo)
    T = {"Regimen (rhymed, positive)": pour(shape, [w for l in reg for w in l]),
         "Bible Latin (prose, negative)": pour(shape, [clean(w) for w in bible_u(bib, "Latin") if clean(w)]),
         "Pliny (prose, negative)": pour(shape, pliny_words(dl)),
         "Macer (unrhymed verse, reported)": pour(shape, [w for l in mac for w in l]),
         "Voynich ZL": V["ZL"][0], "Voynich IT2a": V["IT"][0]}
    res = {(n, L): test(p, L, random.Random(f"{SEED}{n}{L}")) for n, p in T.items() for L in LS}
    md = ["## T387: medical verse written run-on (rhyme every verse's worth of words)\n",
          f"r(k) = same-ending rate at word lag k over the within-paragraph shuffle ({NSH} copies). Bump = r(k) - mean(r(k-2), r(k+2)), k 4-12.\n",
          "| Text | Words | L | r(1) | r(2) | r(3) | Bump lag | Bump | z |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (n, L), x in res.items():
        md.append(f"| {n} | {x['words']:,} | {L} | {x['r'][1]:.2f} | {x['r'][2]:.2f} | {x['r'][3]:.2f} | {x['k']} | {x['B']:+.3f} | {x['z']:.1f} |")
    md += ["\n### r(k) by lag\n", "| Text | L | " + " | ".join(str(k) for k in range(1, KMAX + 1)) + " |", "|---|---:|" + "---:|" * KMAX]
    for (n, L), x in res.items(): md.append(f"| {n} | {L} | " + " | ".join(f"{v:.2f}" for v in x["r"][1:]) + " |")
    usable = [L for L in LS if res[("Regimen (rhymed, positive)", L)]["z"] >= 5 and res[("Bible Latin (prose, negative)", L)]["z"] < 3
              and res[("Pliny (prose, negative)", L)]["z"] < 3]
    if not usable: verdict = "control-failed"
    else:
        sup = any(all(res[(v, L)]["z"] >= 5 and 4 <= res[(v, L)]["k"] <= 12 for v in ("Voynich ZL", "Voynich IT2a")) for L in usable)
        ref = all(res[(v, L)]["z"] < 3 for v in ("Voynich ZL", "Voynich IT2a") for L in usable)
        verdict = "supported" if sup else "refuted" if ref else "undecided"
    rnd = random.Random(SEED)
    md += ["\n### Exploratory: line-end rhyme of consecutive lines (T109's measure), line-final m read as r\n",
           "| Text | Lines | L | Observed / shuffled | z |", "|---|---:|---:|---:|---:|"]
    for n, lns in (("Regimen, its own verse lines", reg), ("Macer, its own verse lines", mac), ("Voynich ZL", V["ZL"][1]), ("Voynich IT2a", V["IT"][1])):
        for L in LS:
            ratio, z = line_rhyme([tuple(tuple(w) for w in l) for l in lns], L, rnd); md.append(f"| {n} | {len(lns):,} | {L} | {ratio:.2f} | {z:.1f} |")
    md += [f"\nUsable L (controls passed): {usable or 'none'}.", f"\nVerdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
