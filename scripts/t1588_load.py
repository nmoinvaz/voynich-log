"""T1588 loaders: IVTFF page units, Timm and Latin page cuts, the foot-to-first match."""
import gzip
import hashlib
import itertools
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DL = Path.home() / "Source/voynich-log/dl"
READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
OPTIONS = list(itertools.product(("keep", "delete"), ("space", "join"),
                                 ("space", "join"), ("split", "drop")))
HEADER = re.compile(r"^<(f[^.>]+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<(f[^.>]+)\.[^,>]+,.(\w)\w?>\s*(.*)$")


def words_of(text, opt):
    braces, gap, comma, odd = opt
    text = re.sub(r"<!.*?>|<%>|<\$>", "", text)
    text = re.sub(r"<[-~]>", " " if gap == "space" else "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
    text = text.replace(",", " " if comma == "space" else "")
    out = []
    for tok in re.split(r"[.\s]+", text):
        if not tok:
            continue
        if odd == "split":
            out += re.findall(r"[a-z]+", tok)
        elif re.fullmatch(r"[a-z]+", tok):
            out.append(tok)
    return out


def raw_pages(reading):
    """[(name, quire, [(locus type, text)])] in header order."""
    pages = []
    for line in (DL / "ivtff" / READINGS[reading]).read_text(encoding="latin-1").splitlines():
        head = HEADER.match(line)
        if head:
            quire = re.search(r"\$Q=(\w)", head.group(2) or "")
            pages.append((head.group(1), quire.group(1) if quire else None, []))
            continue
        locus = LOCUS.match(line)
        if locus:
            if locus.group(1) != pages[-1][0]:
                raise ValueError(f"locus outside its page: {line}")
            pages[-1][2].append((locus.group(2), locus.group(3)))
    return [p for p in pages if p[2]]


def pages_of(raw, opt, fros="keep"):
    out = []
    for name, quire, loci in raw:
        if fros == "skip" and name == "fRos":
            continue
        para = [words_of(t, opt) for k, t in loci if k == "P"]
        labels = [w for k, t in loci if k == "L" for w in words_of(t, opt)]
        para = [line for line in para if line]
        foot = (para[-1][-3:] if para else []) + labels
        first = [w for line in para for w in line][:3]
        out.append((name, quire, foot, first))
    return out


def one_edit(a, b):
    if a == b:
        return True
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def match(foot, first, exact=False):
    return int(any(len(a) >= 4 and len(b) >= 4 and (a == b if exact else one_edit(a, b))
                   for a in foot for b in first))


def reader_values(pages):
    pairs = list(zip(pages, pages[1:]))
    within = [(p, q) for p, q in pairs if p[1] == q[1]]
    joins = [(p, q) for p, q in pairs if p[1] != q[1]]
    return {
        "pairs": len(pairs), "within": len(within), "joins": len(joins),
        "exact": sum(match(p[2], q[3], True) for p, q in pairs),
        "one_edit": sum(match(p[2], q[3]) for p, q in pairs),
        "F": sum(match(p[2], q[3]) for p, q in within),
        "R": sum(match(q[2], p[3]) for p, q in within),
        "joinF": sum(match(p[2], q[3]) for p, q in joins),
        "joinR": sum(match(q[2], p[3]) for p, q in joins),
    }


def listed_joins():
    """(from page, to page, foot words shown, first words shown) from results/t294.md."""
    text = (ROOT / "results/t294.md").read_text(encoding="utf-8")
    rows = re.findall(r"^- (\S+) \(quire \w\) -> (\S+) \(quire \w\): foot (.*?)\| first (.*)$", text, re.M)
    return [(a, b, foot.split(), first.split()) for a, b, foot, first in rows]


def join_misses(pages, listed):
    """Joins whose foot or first words differ from the listed ones; only the first 8 foot words are compared."""
    by = {p[0]: p for p in pages}
    return [(a, b) for a, b, foot, first in listed
            if by[a][2][:len(foot)] != foot or (len(foot) < 8 and len(by[a][2]) != len(foot))
            or by[b][3] != first]


def cut(words, per_page=200):
    return [words[i:i + per_page] for i in range(0, len(words) - per_page + 1, per_page)]


def turns(pages):
    return [(p[-3:], q[:3], p[:3], q[-3:]) for p, q in zip(pages, pages[1:])]


def timm_pool():
    meta = json.loads((ROOT / "results/t795/texts.json").read_text())
    pool = []
    for seed in meta["seeds"]:
        data = gzip.decompress((ROOT / f"results/t795/texts/seed{seed}.txt.gz").read_bytes())
        want = meta["sha256"][str(seed)]
        packed = (ROOT / f"results/t795/texts/seed{seed}.txt.gz").read_bytes()
        if want not in (hashlib.sha256(data).hexdigest(), hashlib.sha256(packed).hexdigest()):
            raise ValueError(f"sha256 mismatch for seed {seed}")
        pool += turns(cut(re.findall(r"[a-z]+", data.decode("ascii"))))
    return pool


def latin_books(accents):
    xml = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    books = {}
    for book, verse in re.findall(r"<seg id=['\"]b\.(\w+)\.[^>]*>(.*?)</seg>", xml, re.S):
        verse = verse.lower()
        if accents == "strip":
            verse = "".join(c for c in unicodedata.normalize("NFKD", verse) if not unicodedata.combining(c))
        books.setdefault(book, []).extend(re.findall(r"[a-z]+" if accents != "keep" else r"[^\W\d_]+", verse))
    return books
