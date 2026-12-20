"""T373: does each herbal page open with its plant's name? A herbal opens the entry with the plant's name and repeats it
(Pliny: cucurbita quoque silvestris ...). If the Voynich herbal pages do the same, the page's first word recurs on its page as a page
word more often than the first words of the page's later paragraphs, and those first words are crib positions for plant names.
Words are cut to their first STEM letters (inflection). Page word: on the page >= 2 times, on <= 10% of the other pages.
Statistic, over pages with >= 2 paragraphs: page word rate of the page's first word minus the mean over its other paragraphs' first
words; null: a random paragraph's first word plays the page head (10,000 draws). Design chosen on the controls only (T373 issue).
Controls poured into the Voynich herbal layout (pages, paragraphs, lines; one chapter per page, cut at the page's word count):
Pliny NH 20-27, Dioscorides (Greek), Macer (archive corpus); Latin Bible cut into 200-word chunks as the name-free control.
Usage: t373_herbal_names.py REPO BIBLES WORK DL OUT.md [control]"""
import collections, html, json, random, re, statistics, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402

DF, STEM, NDRAW, MACER = .10, 5, 10000, "research/2026-11-18-noms-dans-les-notices/historique/corpus.jsonl"
GALLOWS = {"k", "t", "p", "f"}


def voynich_pages(repo):
    pages, order = collections.defaultdict(list), []
    for layout in "AB":
        for u in Q.layout_units(repo, layout):
            if u["sec"] != "H" or not any(u["lines"]): continue
            key = (layout, u["page"])
            if key not in pages: order.append(key)
            pages[key].append([["".join(w) for w in l] for l in u["lines"] if l])
    return [(k, pages[k]) for k in order]


def tei_chapters(path, books=None):
    s = open(path, encoding="utf-8").read(); out = []
    for n, body in re.findall(r'<div type="textpart" subtype="book" n="(\d+)">(.*?)(?=<div type="textpart" subtype="book"|</body>)', s, re.S):
        if books and int(n) not in books: continue
        for ch in re.split(r'<div type="textpart" subtype="chapter" n="[^"]+">', body)[1:]:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", ch, flags=re.S)
            out.append(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return out


def latin(t): return re.findall(r"[a-z]+", t.lower().replace("j", "i").replace("v", "u"))


def greek(t):
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).replace("ς", "σ")
    return re.findall(r"[α-ω]+", t)


def pour(layout, chapters):
    """One chapter per page, in order, laid into the page's paragraphs and lines; the page is cut where the chapter ends."""
    out = []
    for (key, paras), ch in zip(layout, chapters):
        it = iter(ch); page = []
        for p in paras:
            para = [[w for w in (next(it, None) for _ in l) if w] for l in p]; para = [l for l in para if l]
            if para: page.append(para)
        if page: out.append((key, page))
    return out


def rates(pages, strip=False):
    norm = lambda w: (w[1:] if strip and len(w) > 1 and w[0] in GALLOWS else w)[:STEM]; df = collections.Counter(); per = []
    for _, paras in pages:
        ps = [[[norm(w) for w in l] for l in p] for p in paras]; per.append(ps); df.update({w for p in ps for l in p for w in l})
    n = len(pages); out = []
    for ps in per:
        if len(ps) < 2: continue
        cnt = collections.Counter(w for p in ps for l in p for w in l)
        out.append([float(cnt[p[0][0]] >= 2 and df[p[0][0]] - 1 <= DF * (n - 1)) for p in ps])
    return out


def score(fr, r):
    d = lambda f, j: f[j] - statistics.mean(f[:j] + f[j + 1:])
    obs = statistics.mean(d(f, 0) for f in fr); null = [statistics.mean(d(f, r.randrange(len(f))) for f in fr) for _ in range(NDRAW)]
    return dict(n=len(fr), head=statistics.mean(f[0] for f in fr), other=statistics.mean(statistics.mean(f[1:]) for f in fr), d=obs,
                z=(obs - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))


def candidates(pages):
    norm = lambda w: w[:STEM]; df = collections.Counter(w for _, ps in pages for w in {norm(w) for p in ps for l in p for w in l}); n = len(pages); out = []
    for key, ps in pages:
        cnt = collections.Counter(norm(w) for p in ps for l in p for w in l); w = ps[0][0][0]
        out.append((key, w, cnt[norm(w)], df[norm(w)]))
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    r = random.Random(373); V = voynich_pages(repo)
    bw = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; bw = ["".join(w) if not isinstance(w, str) else w for w in bw]
    ctl = [("Pliny NH 20-27", "pos", [latin(c) for c in tei_chapters(dl / "pliny/phi0978.phi001.perseus-lat2.xml", range(20, 28))]),
           ("Dioscorides (Greek)", "pos", [greek(c) for c in tei_chapters(dl / "dioscorides/dioscorides.xml")]),
           ("Macer (archive corpus)", "pos", [json.loads(x)["tokens"] for x in open(repo / MACER, encoding="utf-8")]),
           ("Latin Bible, 200-word chunks", "neg", [bw[i:i + 200] for i in range(0, len(bw) - 200, 200)])]
    rows = []
    for name, kind, chs in ctl:
        chs = [c for c in chs if len(c) >= 40]; rows.append((name, kind, score(rates(pour(V, chs)), r)))
        print(name, f"{rows[-1][2]['d']:+.4f} z {rows[-1][2]['z']:.1f}", file=sys.stderr, flush=True)
    if sys.argv[6:] == ["control"]: sys.exit(0)
    rows.append(("Voynich herbal A+B", "v", score(rates(V), r)))
    rows += [("Voynich herbal A", "x", score(rates([p for p in V if p[0][0] == "A"]), r)), ("Voynich herbal B", "x", score(rates([p for p in V if p[0][0] == "B"]), r)),
             ("Voynich herbal A+B, leading gallows dropped", "x", score(rates(V, True), r))]
    pos = [m for _, k, m in rows if k == "pos"]; ok_pos = [m for m in pos if m["z"] >= 3]; neg = [m for _, k, m in rows if k == "neg"]
    v = next(m for _, k, m in rows if k == "v")
    if len(ok_pos) < 2 or any(m["z"] >= 2 for m in neg): verdict = "control-failed: fewer than 2 herbals show their names at the head, or the Bible does"
    elif v["z"] >= 3 and v["d"] >= .5 * statistics.mean(m["d"] for m in ok_pos): verdict = "supported: herbal pages open with a page word; their first words are name candidates"
    elif v["z"] < 2: verdict = "refuted: a page's first word is no more often a page word than its later paragraphs' first words"
    else: verdict = "undecided"
    md = ["## T373: does each herbal page open with its plant's name?\n",
          f"Words cut to {STEM} letters. Page word: >= 2 times on the page, on <= {DF:.0%} of other pages. Share of first words that are page "
          f"words: the page's first word against its other paragraphs' first words; pages with >= 2 paragraphs; null: a random paragraph's "
          f"first word plays the head ({NDRAW} draws).\n",
          "| Text | Pages | Page head | Other paragraph heads | Difference | z |", "|---|---:|---:|---:|---:|---:|"]
    md += [f"| {name} | {m['n']} | {m['head']:.3f} | {m['other']:.3f} | {m['d']:+.3f} | {m['z']:.1f} |" for name, _, m in rows]
    md += ["", "- Rule, fixed before the run: control-failed unless >= 2 of the 3 herbals reach z >= 3 and the Bible stays under z 2. Then Voynich "
           "herbal A+B: supported if z >= 3 and its difference is >= half the passing herbals' mean; refuted if z < 2; else undecided. "
           "A, B and dropped-gallows rows are descriptive.", f"- Verdict: {verdict}\n",
           "First word of each Voynich herbal page, times its stem occurs on the page, and on how many pages (descriptive; crib "
           "positions only if supported):\n", "| Page | First word | On page | Pages |", "|---|---|---:|---:|"]
    md += [f"| {k[0]} {k[1]} | `{w}` | {c} | {d} |" for k, w, c, d in candidates(V)]
    outp.write_text("\n".join(md)); print("\n".join(md[:14]))
