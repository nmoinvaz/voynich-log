"""T1783 loaders, pages and the T1776 page-topic statistic; see results/t1783/plan.md."""
import hashlib, html, re, sys, random, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "results/t1783"
DL = Path.home() / "Source/voynich-log/dl"
MACER = Path.home() / "Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
SEEDS = (1783, 1784, 1785, 1786, 1787)
NTOK = 11000


def base():
    """The namespace of t1776_explore_page.py up to its first run, so measure() is its code."""
    path = REPO / "scripts/t1776_explore_page.py"
    head = path.read_text(encoding="utf-8").split("rng = random.Random(11)\n")[0]
    argv, sys.argv = sys.argv, [str(path), str(REPO)]
    ns = {}
    exec(compile(head, str(path), "exec"), ns)
    sys.argv = argv
    assert ns["NTOK"] == NTOK
    return ns


def share(ns, pages, seed):
    g, w = ns["measure"](pages, random.Random(seed))
    return {"link": g, "beyond": w, "share": 1 - w / g if g > 0 else None}


def voy(ns, stem, key):
    """The script's voy() with the transcription as an argument."""
    L = ns["L"]
    path = DL / f"ivtff/{stem}.txt"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == L.SHA[stem], stem
    pages, n = {}, 0
    for r in (r for r in L.lines(path) if r[0] == key):
        if n >= NTOK: break
        line = [tuple(w) for w in r[2]][:NTOK - n]; n += len(line)
        pages.setdefault(r[1], []).append(line)
    return list(pages.items())


def marks_off(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c)[0] != "M")


def latin(s):
    s = s.replace("\u00ad", "")
    return re.findall(r"[a-z]+", marks_off(s).casefold().replace("j", "i").replace("v", "u"))


def greek(s):
    s = marks_off(s).casefold()
    return "".join(c if unicodedata.category(c)[0] == "L" else " " for c in s).split()


def nines(words):
    return [words[i:i + 9] for i in range(0, len(words), 9)]


def macer():
    """One notice a unit, one verse a line."""
    units = {}
    for row in MACER.read_text(encoding="utf-8").split("\n")[1:]:
        if not row: continue
        f = row.split("\t")
        words = latin(f[-1])
        if words: units.setdefault(f[0], []).append(words)
    return list(units.values())


def dioscorides():
    """The innermost div holding a text is the unit; book headings and prefaces are left out."""
    root = ET.parse(DL / "dioscorides/dioscorides.xml").getroot()
    tag = lambda e: e.tag.split("}")[-1]

    def own(e):
        out = [e.text or ""]
        for k in e:
            if tag(k) not in ("div", "note", "head", "del"): out.append(own(k))
            out.append(k.tail or "")
        return "".join(out)

    units = []

    def walk(e):
        if tag(e) == "div":
            if e.get("n") == "preface": return
            if e.get("subtype") in ("chapter", "section"):
                words = greek(own(e))
                if words: units.append(nines(words))
        for k in e: walk(k)

    walk(next(e for e in root.iter() if tag(e) == "body"))
    return units


def apicius_units():
    """(heading, words) a recipe: a numbered paragraph, or a chapter's unnumbered text."""
    out = []
    for i in range(1, 6):
        raw = (DL / f"apicius/apicius{i}.shtml").read_bytes()
        try: s = raw.decode("utf-8")
        except UnicodeDecodeError: s = raw.decode("cp1252")
        low = s.lower()
        body = s[low.index("<body"):low.index("<table")]
        cur = None
        for p in re.split(r"(?i)<p\b[^>]*>|</p>", body):
            t = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", p)).split())
            # stray bytes the page uses as quotes and dashes
            t = re.sub("[\u00ec\u00ee\u00f1]", " ", t)
            if not t: continue
            if t.startswith(("LIBER ", "DE RE COQUINARIA")) or re.match(r"[IVXL]+\.\s", t):
                cur = None
                continue
            if cur is None or re.match(r"\d+\.\s", t):
                cur = [t, []]
                out.append(cur)
            cur[1].extend(latin(t))
    return [(h, w) for h, w in out if w]


def apicius():
    return [nines(w) for _, w in apicius_units()]


CONTROLS = (("Macer", macer), ("Dioscorides", dioscorides), ("Apicius", apicius))


def take(units):
    """The first NTOK words, unit by unit, each word a tuple of its letters."""
    out, n = [], 0
    for u in units:
        if n >= NTOK: break
        lines = []
        for line in u:
            if n >= NTOK: break
            line = [tuple(w) for w in line][:NTOK - n]; n += len(line); lines.append(line)
        out.append(lines)
    return out


def size(lines):
    return sum(len(l) for l in lines)


def group(units, target):
    """Whole consecutive units a page: add the next while that brings the page no further from target."""
    pages, cur, n = [], [], 0
    for u in units:
        k = size(u)
        if cur and abs(n + k - target) > abs(n - target):
            pages.append(cur); cur, n = [], 0
        cur = cur + u; n += k
    if cur: pages.append(cur)
    return list(enumerate(pages))


def natural(units):
    return list(enumerate(units))


def words_per_page(pages):
    return sum(size(ls) for _, ls in pages) / len(pages)


def pair_count(pages):
    return sum(max(len(l) - 1, 0) for _, ls in pages for l in ls)


def plant(pages, rng):
    """On each page change one letter in a random 20% of its word types, alike for every token there."""
    letters = sorted({c for _, ls in pages for l in ls for w in l for c in w})
    out = []
    for p, lines in pages:
        types = list(dict.fromkeys(w for l in lines for w in l))
        new = {}
        for w in rng.sample(types, round(.2 * len(types))):
            i = rng.randrange(len(w))
            c = rng.choice([x for x in letters if x != w[i]])
            new[w] = w[:i] + (c,) + w[i + 1:]
        out.append((p, [[new.get(w, w) for w in l] for l in lines]))
    return out


def scatter(pages, rng):
    """The same lines dealt to the pages at random, keeping each page's line count."""
    lines = [l for _, ls in pages for l in ls]
    rng.shuffle(lines)
    out, i = [], 0
    for p, ls in pages:
        out.append((p, lines[i:i + len(ls)])); i += len(ls)
    return out
