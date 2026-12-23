"""Rebuild the line openings of ten manuscripts and ZL3b from the source files."""

import io
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERNE = {
    "H1": ("Brussel, KBR, 1805-1808", "dialogenGreg1_3 dialogenGreg4"),
    "H2": ("Brussel, KBR, 2485", "regelBened"),
    "H3": ("Brussel, KBR, 2849-51", "handelingenapostelen"),
    "H4": ("Brussel, KBR, 2877-78", "HadBrief"),
    "H5": ("Brussel, KBR, 2879-80", "HadBrief"),
    "H6": ("Brussel, KBR, 2979", "evangMat"),
    "H7": ("Brussel, KBR, 3091", "tabernRuusbr"),
    "H8": ("Gent, UB, 941", "HadBrief"),
    "H9": ("Parijs, Bibliothèque Mazarine, 920", "sevenslotenRuus"),
    "H10": ("Parijs, Bibliothèque de l'Arsenal, 8224", "horlogium"),
    "H11": ("Sint-Petersburg, BAN, O 256", "evangMath evangLuc evangMarc evangJoh"),
    "H12": ("Wenen, ÖNB, 12.857", "evang"),
    "H13": ("Wenen, ÖNB, 65", "horlogium"),
}
FRENCH = {
    "F1": "t641_CREMMA-Medieval/src/data/bnf_fr_412-wauchier",
    "F2": "t641_CREMMA-Medieval/src/data/bnf_fr_1728",
    "B1": "t641_Liber/src/data/BnF_Naf_27401",
    "B2": "t641_Liber/src/data/BnF_fr_263",
}
IDS = "F1 D3 H1 H3 H4 H5 H7 H11 H12 H13".split()
END_PUNCT = ".!?;:·"


def tokens(text):
    bare = "".join(c for c in unicodedata.normalize("NFD", text)
                   if not unicodedata.category(c).startswith("M")).casefold()
    out, word = [], []
    for c in bare:
        if c.isalpha():
            word.append(c)
        elif word:
            out.append("".join(word))
            word = []
    if word:
        out.append("".join(word))
    return out


def local(tag):
    return tag.rsplit("}", 1)[-1]


def alto_blocks(folder):
    blocks = []
    for path in sorted(folder.glob("*.xml")):
        if "chocomufin" in path.name:
            continue
        root = ET.parse(path).getroot()
        labels = {e.get("ID"): e.get("LABEL") for e in root.iter() if local(e.tag) == "OtherTag"}

        def label(element):
            return " ".join(labels.get(t, "") for t in element.get("TAGREFS", "").split())

        for block in (e for e in root.iter() if local(e.tag) == "TextBlock"):
            kind = label(block)
            if kind and not kind.lower().startswith("main"):
                continue
            lines = []
            for line in (e for e in block if local(e.tag) == "TextLine"):
                if label(line).lower() not in ("", "default", "main", "defaultline", "mainline"):
                    continue
                text = " ".join(s.get("CONTENT", "") for s in line if local(s.tag) == "String")
                if text.strip():
                    lines.append((text, False))
            if lines:
                blocks.append(lines)
    return blocks


SKIP = {"expan", "ex", "note", "del", "pc"}


def tei_text(element):
    if local(element.tag) in SKIP:
        return ""
    out = element.text or ""
    for child in element:
        out += tei_text(child) + (child.tail or "")
    return out


def tei_words(element, out):
    for child in element:
        name = local(child.tag)
        if name in SKIP:
            continue
        if name == "w":
            out.append((tei_text(child), child.get("prev") is not None))
        elif name == "metamark" and child.get("function") == "hyphen":
            out.append((None, False))
        else:
            tei_words(child, out)


def tei_blocks(dl):
    outer = zipfile.ZipFile(dl / "t652_berlin/Faithful_Transcriptions_all_transcriptions.zip")
    inner = zipfile.ZipFile(io.BytesIO(outer.read("SBB_PK_Mgf516.zip")))
    name = [n for n in inner.namelist() if n.endswith("_all_transcriptions.xml")][0]
    root = ET.fromstring(inner.read(name))
    blocks = []
    for surface in (e for e in root.iter() if local(e.tag) == "surface"):
        lines = []

        def walk(element):
            for child in element:
                if local(child.tag) == "zone":
                    if child.get("type") in (None, "page", "column"):
                        walk(child)
                elif local(child.tag) == "line":
                    words = []
                    tei_words(child, words)
                    text = " ".join(w for w, _ in words if w is not None)
                    if text.strip():
                        lines.append((text, words))
                else:
                    walk(child)

        walk(surface)
        if lines:
            blocks.append(lines)
    return blocks


def xlsx_rows(data):
    book = zipfile.ZipFile(io.BytesIO(data))
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    shared = ["".join(t.text or "" for t in si.iter(ns + "t"))
              for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    header = None
    for row in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        cells = {}
        for c in row:
            value = c.find(ns + "v")
            if value is not None:
                col = re.match("[A-Z]+", c.get("r"))[0]
                cells[col] = shared[int(value.text)] if c.get("t") == "s" else value.text
        if header is None:
            header = cells
            continue
        yield {header[k]: v for k, v in cells.items() if k in header}


def herne_blocks(dl):
    archive = zipfile.ZipFile(dl / "t652_herne/spreadsheets.zip")
    rows = list(xlsx_rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx")))
    out = {}
    for key, (codex, works) in HERNE.items():
        blocks = []
        for row in rows:
            if (row.get("codex_sig") != codex or row.get("content") not in works.split()
                    or row.get("language") != "middledutch"
                    or row.get("region_type") not in (None, "paragraph")):
                continue
            text = row.get("text", "").replace("_x000D_", "")
            lines = [(x, False) for x in text.splitlines() if tokens(x)]
            if lines:
                blocks.append(lines)
        out[key] = blocks
    return out


def vocabulary(books):
    seen = Counter()
    for blocks in books:
        for block in blocks:
            for text, _ in block:
                seen.update(tokens(text)[1:-1])
    return seen


def openings(blocks, seen):
    """Return the kept opening token of each line, block by block, and the loss counts."""
    kept, stats = [], Counter()
    for block in blocks:
        out, previous = [], None
        for position, (text, extra) in enumerate(block):
            words = tokens(text)
            stats["physical"] += 1
            drop = None
            if words and seen is None:
                first = next((flag for word, flag in extra if word is not None and tokens(word)), False)
                marked = bool(previous and previous[1] and previous[1][-1][0] is None)
                if first or marked:
                    drop = "marked"
            elif words and previous:
                before, before_words = previous[0].rstrip(), tokens(previous[0])
                start = words[0]
                if before.endswith(("-", "=")):
                    drop = "marked"
                elif before_words and seen[before_words[-1] + start] > seen[start]:
                    drop = "guessed"
                elif not seen[start] and not before.endswith(tuple(END_PUNCT)):
                    drop = "guessed"
            if drop:
                stats[drop] += 1
                words = words[1:]
            if words:
                out.append(words[0])
                stats["first" if position == 0 else "later"] += 1
            else:
                stats["empty"] += 1
            previous = (text, extra)
        if out:
            kept.append(out)
    return kept, stats


def manuscripts(dl):
    dl = Path(dl)
    french = {k: alto_blocks(dl / v) for k, v in FRENCH.items()}
    herne = herne_blocks(dl)
    french_words, dutch_words = vocabulary(french.values()), vocabulary(herne.values())
    out = {}
    for key in IDS:
        if key == "F1":
            out[key] = openings(french[key], french_words)
        elif key == "D3":
            out[key] = openings(tei_blocks(dl), None)
        else:
            out[key] = openings(herne[key], dutch_words)
    return out


def classed(blocks):
    seen = Counter(word[0] for block in blocks for word in block)
    top = [c for c, _ in sorted(seen.items(), key=lambda kv: (-kv[1], kv[0]))[:11]]
    return [[w[0] if w[0] in top else "X" for w in block] for block in blocks], top + ["X"]


ZL_CLASSES = "q ch sh o d y s t k p f other".split()
BENCHED = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}


def zl_class(word):
    if word[:3] in BENCHED:
        return BENCHED[word[:3]]
    if word[:2] in ("ch", "sh"):
        return word[:2]
    return word[0] if word[0] in "qodystkpf" else "other"


def zl_blocks(dl, delete_braces=False):
    paragraphs, page, currier = [], None, None
    for raw in (Path(dl) / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            currier = re.search(r"\$L=([AB])", head.group(2))
            continue
        match = re.match(r"<(f[^.>]+)\.[^,>]+,(.)(\w)[^>]*>\s*(.*)", raw)
        if not match:
            continue
        folio, mark, kind, text = match.groups()
        if kind != "P" or not currier:
            continue
        start = folio != page or mark == "@" or "<%>" in text
        page = folio
        text = re.sub(r"<![^>]*>", "", text)
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else text.replace("{", "").replace("}", "")
        text = re.sub(r"@\d+;", "@", text)
        words = [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]
        if start:
            paragraphs.append([])
        if words:
            paragraphs[-1].append(zl_class(words[0].lower()))
    return [p for p in paragraphs if p]
