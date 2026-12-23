"""Physical text blocks of the 36 screened witnesses, read from the pinned transcription files."""
import collections
import hashlib
import io
import os
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

# A line is (words, raw text, mark on first word, hyphen mark at end, pilcrow start).
Line = collections.namedtuple("Line", "words raw link hyphen pilcrow")

ADMITTED = ("F1 B2 B3 V06 VA VC D1 D2 D3 D4 P1 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13").split()

ALTO = {"L1": ["H318"], "L2": ["CLM13027"], "L3": ["Latin16195"], "L4": ["BIS-193"],
        "L5": ["Mazarine915"], "L6": ["UBL758"], "L7": ["PalLat373"],
        "F1": ["bnf_fr_412-wauchier"], "F2": ["bnf_fr_1728"], "B1": ["BnF_Naf_27401"],
        "B2": ["BnF_fr_263"], "B3": ["Lisboa_bibl_nac_134", "Lisboa_bibl_nac_135"]}
VIENNA = {"V02": "02_-_", "V06": "06_-_", "V17": "17_-_", "V19": "19_-_",
          "VA": "Aeneas_", "VC": "Cosmas_"}
BERLIN = {"D1": "SBB_PK_Mgf1108", "D2": "SBB_PK_Mgf1413", "D3": "SBB_PK_Mgf516",
          "D4": "UBL_Ms688"}
HERNE = {"H1": ("Brussel, KBR, 1805-1808", "dialogenGreg1_3 dialogenGreg4"),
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
         "H13": ("Wenen, ÖNB, 65", "horlogium")}
SCREEN = (list(ALTO) + list(VIENNA) + list(BERLIN) + ["P1"] + list(HERNE))


def local(tag):
    return tag.rsplit("}", 1)[-1]


def words(text, split):
    text = unicodedata.normalize("NFD", text.casefold())
    text = "".join(c for c in text if unicodedata.category(c)[0] != "M")
    if split == "nonalpha":
        return "".join(c if c.isalpha() else " " for c in text).split()
    spaced = "".join(" " if unicodedata.category(c)[0] == "P" else c for c in text)
    return [w for w in ("".join(c for c in t if c.isalpha()) for t in spaced.split()) if w]


def block(raw_lines, split):
    """raw_lines: (text, link, hyphen) triples; lines without a word are dropped."""
    out = []
    for text, link, hyphen in raw_lines:
        found = words(text, split)
        if found:
            out.append(Line(found, text.strip(), link, hyphen, text.lstrip().startswith(("¶", "⁋"))))
    return out


def check_manifests(repo, data):
    bad, total = [], 0
    for name in ("t641", "t652"):
        with open(os.path.join(repo, "results", name, "SHA256SUMS"), encoding="utf-8") as f:
            for row in f:
                want, path = row.rstrip("\n").split("  ", 1)
                with open(os.path.join(data, path), "rb") as g:
                    got = hashlib.sha256(g.read()).hexdigest()
                total += 1
                if got != want:
                    bad.append(path)
    return total, bad


def manifest(repo, name):
    with open(os.path.join(repo, "results", name, "SHA256SUMS"), encoding="utf-8") as f:
        return [row.rstrip("\n").split("  ", 1)[1] for row in f]


def alto(repo, data, split):
    paths = [p for p in manifest(repo, "t641") if p.endswith(".xml")]
    out = {}
    for wid, folders in ALTO.items():
        blocks = []
        for folder in folders:
            for path in sorted(p for p in paths if p.split("/")[-2] == folder):
                root = ET.parse(os.path.join(data, path)).getroot()
                tags = {e.get("ID"): e.get("LABEL") for e in root.iter()
                        if local(e.tag) == "OtherTag"}
                label = lambda e: tags.get((e.get("TAGREFS") or "").split(" ")[0])
                for tb in (e for e in root.iter() if local(e.tag) == "TextBlock"):
                    zone = label(tb)
                    if zone is not None and not zone.startswith("MainZone"):
                        continue
                    raw = []
                    for tl in (e for e in tb if local(e.tag) == "TextLine"):
                        kind = label(tl)
                        if kind not in (None, "DefaultLine", "MainLine", "default", "main"):
                            continue
                        text = " ".join(s.get("CONTENT", "") for s in tl
                                        if local(s.tag) == "String")
                        raw.append((text, False, False))
                    blocks.append(block(raw, split))
        out[wid] = [b for b in blocks if b]
    return out


def page_regions(root):
    for region in (e for e in root.iter() if local(e.tag) == "TextRegion"):
        texts = []
        for tl in (e for e in region if local(e.tag) == "TextLine"):
            equiv = [e for e in tl if local(e.tag) == "TextEquiv"]
            uni = [e for q in equiv for e in q if local(e.tag) == "Unicode"]
            texts.append(uni[0].text or "" if uni else "")
        yield region, texts


def vienna(repo, data, split):
    paths = [p for p in manifest(repo, "t652") if "/page/" in p]
    out = {}
    for wid, start in VIENNA.items():
        blocks = []
        for path in sorted(p for p in paths if p.split("/")[2].startswith(start)):
            root = ET.parse(os.path.join(data, path)).getroot()
            for region, texts in page_regions(root):
                if region.get("type") != "marginalia":
                    blocks.append(block([(t, False, t.rstrip().endswith("¬")) for t in texts],
                                        split))
        out[wid] = [b for b in blocks if b]
    return out


def tei_text(el):
    if local(el.tag) in ("expan", "note", "del"):
        return ""
    return (el.text or "") + "".join(tei_text(c) + (c.tail or "") for c in el)


def berlin(data, split):
    outer = zipfile.ZipFile(os.path.join(data, "t652_berlin",
                                         "Faithful_Transcriptions_all_transcriptions.zip"))
    out = {}
    for wid, name in BERLIN.items():
        inner = zipfile.ZipFile(io.BytesIO(outer.read(name + ".zip")))
        member = [n for n in inner.namelist() if n.endswith("_all_transcriptions.xml")]
        root = ET.fromstring(inner.read(member[0]))
        blocks = []
        for surface in (e for e in root.iter() if local(e.tag) == "surface"):
            raw = []
            stack = [surface]
            lines = []
            while stack:
                e = stack.pop()
                if local(e.tag) in ("note", "del"):
                    continue
                if local(e.tag) == "line":
                    lines.append(e)
                    continue
                stack.extend(reversed(list(e)))
            for line in lines:
                found, hyphen, link = [], False, False
                todo = list(reversed(list(line)))
                while todo:
                    e = todo.pop()
                    tag = local(e.tag)
                    if tag in ("note", "del", "expan"):
                        continue
                    if tag == "w":
                        found.append(tei_text(e))
                        link = link or any(x.get("prev") is not None for x in e.iter())
                        continue
                    if tag == "metamark" and e.get("function") == "hyphen":
                        hyphen = True
                    todo.extend(reversed(list(e)))
                last = [c for c in line if local(c.tag) in ("w", "hi")][-1:]
                hyphen = hyphen or any(x.get("next") is not None for c in last for x in c.iter())
                toks = [t for text in found for t in words("".join(text.split()), split)]
                if toks:
                    raw.append(Line(toks, tei_text(line).strip(), link, hyphen,
                                    tei_text(line).lstrip().startswith(("¶", "⁋"))))
            blocks.append(raw)
        out[wid] = [b for b in blocks if b]
    return out


def paris(data, split):
    z = zipfile.ZipFile(os.path.join(data, "t652_endp", "xml-only.zip"))
    names = sorted(n for n in z.namelist()
                   if n.endswith(".xml") and n.rsplit("/", 1)[-1].startswith("LL123_"))
    blocks = []
    for name in names:
        for region, texts in page_regions(ET.fromstring(z.read(name))):
            b = block([(t, False, False) for t in texts], split)
            if len(b) >= 10 and "dummy" not in region.get("id", ""):
                blocks.append(b)
    return {"P1": blocks}


def sheet_rows(data):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(os.path.join(data, "t652_herne", "spreadsheets.zip"))
    w = zipfile.ZipFile(io.BytesIO(z.read("spreadsheets/manuscript_data_metadata.xlsx")))
    shared = ["".join(t.text or "" for t in si.iter(ns + "t"))
              for si in ET.fromstring(w.read("xl/sharedStrings.xml")).findall(ns + "si")]
    head = None
    for row in ET.fromstring(w.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        cells = {}
        for c in row.findall(ns + "c"):
            col = re.match(r"[A-Z]+", c.get("r")).group(0)
            v, kind = c.find(ns + "v"), c.get("t")
            if kind == "s":
                cells[col] = shared[int(v.text)]
            elif kind == "inlineStr":
                cells[col] = "".join(x.text or "" for x in c.iter(ns + "t"))
            elif v is not None:
                cells[col] = v.text
        if head is None:
            head = cells
        else:
            yield {head[k]: v for k, v in cells.items() if k in head}


def herne(data, split):
    out = {wid: [] for wid in HERNE}
    for row in sheet_rows(data):
        if row.get("language") != "middledutch":
            continue
        if row.get("region_type", "") not in ("paragraph", "", "none"):
            continue
        for wid, (codex, contents) in HERNE.items():
            if row.get("codex_sig") == codex and row.get("content") in contents.split():
                b = block([(t, False, False) for t in row.get("text", "").split("\n")], split)
                if b:
                    out[wid].append(b)
    return out


def load(repo, data, split):
    out = {}
    out.update(alto(repo, data, split))
    out.update(vienna(repo, data, split))
    out.update(berlin(data, split))
    out.update(paris(data, split))
    out.update(herne(data, split))
    return out
