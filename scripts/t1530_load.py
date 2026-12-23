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
SPLIT_MARKS = tuple("-‐‑⸗=¬")


def tokens(text):
    bare = unicodedata.normalize("NFD", text.casefold())
    return "".join(c if c.isalpha() else " " for c in bare
                   if not unicodedata.category(c).startswith("M")).split()


def local(tag):
    return tag.rsplit("}", 1)[-1]


def alto_blocks(folder):
    blocks = []
    for path in sorted(folder.glob("*.xml")):
        if "chocomufin" in path.name:
            continue
        root = ET.parse(path).getroot()
        labels = {e.get("ID"): e.get("LABEL") for e in root.iter() if local(e.tag) == "OtherTag"}

        for block in (e for e in root.iter() if local(e.tag) == "TextBlock"):
            role = labels.get(block.get("TAGREFS"), "")
            if role and not role.startswith("MainZone"):
                continue
            lines = []
            for line in (e for e in block if local(e.tag) == "TextLine"):
                if labels.get(line.get("TAGREFS"), "") not in ("DefaultLine", "Main", ""):
                    continue
                text = " ".join(s.get("CONTENT", "") for s in line
                                if local(s.tag) == "String").strip()
                if any(c.isalpha() for c in text):
                    lines.append((text, False))
            if lines:
                blocks.append(lines)
    return blocks


SKIP = {"expan", "note", "del"}


def tei_text(element):
    if local(element.tag) in SKIP:
        return ""
    return (element.text or "") + "".join(tei_text(c) + (c.tail or "") for c in element)


def tei_line(line):
    """Text and the backward and forward word links of one TEI line."""
    text, previous, following, found = [], False, False, False
    for word in (e for e in line.iter() if local(e.tag) == "w"):
        words = tokens(tei_text(word))
        if words:
            if not found:
                previous = word.get("prev") is not None
                found = True
            text += words
            following = word.get("next") is not None
    if text:
        hyphen = any(local(e.tag) == "metamark" and e.get("function") == "hyphen"
                     for e in line.iter())
        return " ".join(text), (previous, following or hyphen)


def tei_blocks(dl):
    outer = zipfile.ZipFile(dl / "t652_berlin/Faithful_Transcriptions_all_transcriptions.zip")
    inner = zipfile.ZipFile(io.BytesIO(outer.read("SBB_PK_Mgf516.zip")))
    name = [n for n in inner.namelist() if n.endswith("_all_transcriptions.xml")][0]
    root = ET.fromstring(inner.read(name))
    blocks = []
    for surface in (e for e in root.iter() if local(e.tag) == "surface"):
        lines = [row for e in surface.iter() if local(e.tag) == "line" if (row := tei_line(e))]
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
            lines = [(x.strip(), False) for x in text.splitlines() if tokens(x)]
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
        out = []
        for i, (text, links) in enumerate(block):
            words = tokens(text)
            stats["physical"] += 1
            first = i == 0 or text.startswith(("¶", "⁋"))
            drop = None
            if seen is None:
                if links[0] or (i and block[i - 1][1][1]):
                    drop = "marked"
            elif not first:
                before = block[i - 1][0]
                if before.endswith(SPLIT_MARKS):
                    drop = "marked"
                elif seen[tokens(before)[-1] + words[0]] > seen[words[0]]:
                    drop = "guessed"
                elif not seen[words[0]] and not unicodedata.category(before[-1]).startswith("P"):
                    drop = "guessed"
            if drop:
                stats[drop] += 1
                words = words[1:]
            if words:
                out.append(words[0])
                stats["first" if first else "later"] += 1
            else:
                stats["empty"] += 1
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
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def zl_class(word):
    glyph = GLYPH.match(word)[0]
    glyph = BENCHED.get(glyph, glyph)
    return glyph if glyph in ZL_CLASSES else "other"


def zl_blocks(dl, delete_braces=False):
    """Paragraph openings of Currier A, then B, from the running-text loci."""
    language, rows = {}, []
    for raw in open(Path(dl) / "ivtff/ZL3b-n.txt", encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            language[head[1]] = head[2]
            continue
        match = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not match:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", match[4]).replace("<->", ".")
        start = "<%>" in text or match[3] == "@"
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", "" if delete_braces else r"\1", text).replace(",", ".")
        words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            rows.append((language.get(match[1]), match[1], zl_class(words[0]), start))
    paragraphs = []
    for wanted in "AB":
        page = None
        for lang, folio, glyph, start in rows:
            if lang != wanted:
                continue
            if start or folio != page:
                page = folio
                paragraphs.append([])
            paragraphs[-1].append(glyph)
    return paragraphs
