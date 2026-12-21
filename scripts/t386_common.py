"""T386 shared loaders: paragraph lines with section codes, Bible and Pliny words, pouring into the Voynich's own lines.
Lines are t328_gap_junction.lines tuples (lang, page, words, gaps, para_start, para_end); sections(path) maps page -> $I code."""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

DATA = "voynich_20261028/data"


def sections(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$I=(\w)", raw)
        if h: out[h[1]] = h[2]
    return out


def load(repo, src):
    """Paragraph lines plus each line's section code, as (lines, sec list)."""
    path = Path(repo) / DATA / src; sec = sections(path)
    L = [(l[0], l[1], [tuple(w) for w in l[2]], l[3], l[4], l[5]) for l in lines(path)]
    return L, [sec.get(l[1], "?") for l in L]


def bible_words(bibles, lang):
    return [w for w in (clean(x) for x in bible_u(Path(bibles), lang)) if w]


def pliny_words(dl, books=range(20, 28)):
    import html
    s = open(Path(dl) / "pliny/phi0978.phi001.perseus-lat2.xml", encoding="utf-8").read(); out = []
    for n, body in re.findall(r'<div type="textpart" subtype="book" n="(\d+)">(.*?)(?=<div type="textpart" subtype="book"|</body>)', s, re.S):
        if int(n) not in books: continue
        t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
        out += re.findall(r"[a-z]+", html.unescape(re.sub(r"<[^>]+>", " ", t)).lower().replace("j", "i").replace("v", "u"))
    return out


def pour(L, words):
    """Words laid into the Voynich's lines (same pages, line lengths, gaps, paragraph flags); each word a tuple of letters."""
    it = iter(words); out = []
    for lg, pg, ws, gaps, st, en in L: out.append((lg, pg, [tuple(next(it)) for _ in ws], gaps, st, en))
    return out


def shuffle_lines(L, seed):
    """Each page's lines in a random order; paragraph flags stay at their original positions (no writing contact left)."""
    r = random.Random(seed); out = list(L); bypage = {}
    for i, l in enumerate(L): bypage.setdefault(l[1], []).append(i)
    for idx in bypage.values():
        perm = idx[:]; r.shuffle(perm)
        for i, j in zip(idx, perm): out[i] = (L[i][0], L[i][1], L[j][2], L[j][3], L[i][4], L[i][5])
    return out
