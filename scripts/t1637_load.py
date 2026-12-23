"""T1637 texts as T1600 lines: ("", "", words), letters folded, at least 4 words a line."""
import hashlib
import html
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1619  # noqa: E402

t1600 = t1619.t1600
UNIT, PROSE = ("vulgate", "regimen"), ("pliny", "dioscorides", "cremma")
NAMES = UNIT + PROSE
MIN_WORDS, VERSE_WORDS, PLINY_BOOKS = 4, range(6, 15), range(20, 28)
CREMMA = "t641_CREMMA-Medieval-LAT/src/data"
SEG = r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>"""


def fold(words):
    out = []
    for w in words:
        w = "".join(c for c in unicodedata.normalize("NFD", w.casefold())
                    if not unicodedata.category(c).startswith("M"))
        w = w.replace("æ", "ae").replace("œ", "oe").replace("j", "i").replace("v", "u")
        w = "".join(c for c in w if c.isalpha())
        if w:
            out.append(w)
    return out


def vulgate(dl):
    raw = (dl / "bible/Latin.xml").read_text(encoding="utf-8")
    verses = (fold(re.findall(r"[^\W\d_]+", html.unescape(s))) for s in re.findall(SEG, raw, flags=re.S))
    return [v for v in verses if len(v) in VERSE_WORDS]


def regimen_pages(dl):
    return [dl / "regimen" / p for p in (dl / "regimen/pages.txt").read_text().split()]


def regimen(dl):
    """One <p> block is one verse line."""
    out = []
    for path in regimen_pages(dl):
        for block in re.findall(r"<p>(.*?)</p>", path.read_text(encoding="latin-1"), flags=re.S | re.I):
            out.append(fold(html.unescape(re.sub(r"<[^>]+>", " ", block)).split()))
    return out


def chapters(path, books=None):
    """T373's tei_chapters."""
    s, out = path.read_text(encoding="utf-8"), []
    book = r'<div type="textpart" subtype="book" n="(\d+)">(.*?)(?=<div type="textpart" subtype="book"|</body>)'
    for n, body in re.findall(book, s, re.S):
        if books and int(n) not in books:
            continue
        for ch in re.split(r'<div type="textpart" subtype="chapter" n="[^"]+">', body)[1:]:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", ch, flags=re.S)
            out.append(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return out


def pliny_path(dl):
    return dl / "pliny/phi0978.phi001.perseus-lat2.xml"


def pliny(dl, books=PLINY_BOOKS):
    """T373's latin()."""
    return fold([w for c in chapters(pliny_path(dl), books)
                 for w in re.findall(r"[a-z]+", c.lower().replace("j", "i").replace("v", "u"))])


def dioscorides(dl):
    """T373's greek()."""
    out = []
    for c in chapters(dl / "dioscorides/dioscorides.xml"):
        t = "".join(x for x in unicodedata.normalize("NFD", c.lower()) if not unicodedata.combining(x))
        out += re.findall(r"[α-ω]+", t.replace("ς", "σ"))
    return out


def cremma_files(dl):
    return [p for p in sorted((dl / CREMMA).glob("*/*.xml")) if not p.name.endswith(".chocomufin.xml")]


def cremma(dl):
    """T641's blocks and word split."""
    out = []
    for path in cremma_files(dl):
        root = ET.parse(path)
        tags = {t.get("ID"): t.get("LABEL") for t in root.findall(".//{*}OtherTag")}
        for block in root.findall(".//{*}TextBlock"):
            role = tags.get(block.get("TAGREFS"), "")
            if role and not role.startswith("MainZone"):
                continue
            for line in block.findall("{*}TextLine"):
                if tags.get(line.get("TAGREFS"), "") not in ("DefaultLine", "Main", ""):
                    continue
                text = " ".join(x.get("CONTENT", "") for x in line.findall("{*}String"))
                base = unicodedata.normalize("NFD", text.casefold())
                out.append(fold("".join(c if c.isalpha() else " " for c in base
                                        if not unicodedata.category(c).startswith("M")).split()))
    return out


def shapes(dl):
    """GC2a B's line lengths, in file order."""
    return [len(words) for lang, _, words in t1600.read(dl, "GC2a") if lang == "B"]


def pour(words, lengths):
    """Words laid into the lines in order, the lengths cycled; the last partial line is dropped."""
    out, i, k = [], 0, 0
    while i + lengths[k % len(lengths)] <= len(words):
        n = lengths[k % len(lengths)]
        out.append(words[i:i + n])
        i, k = i + n, k + 1
    return out


def read(dl, name):
    dl = Path(dl)
    if name in ("pliny", "dioscorides"):
        lines = pour({"pliny": pliny, "dioscorides": dioscorides}[name](dl), shapes(dl))
    else:
        lines = {"vulgate": vulgate, "regimen": regimen, "cremma": cremma}[name](dl)
    return [("", "", words) for words in lines if len(words) >= MIN_WORDS]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(dl):
    dl = Path(dl)
    paths = [dl / "ivtff/GC2a-n.txt", dl / "bible/Latin.xml", dl / "regimen/pages.txt", pliny_path(dl),
             dl / "dioscorides/dioscorides.xml", *regimen_pages(dl), *cremma_files(dl)]
    return "".join(f"{sha(p)}  {p.relative_to(dl)}\n" for p in sorted(paths))
