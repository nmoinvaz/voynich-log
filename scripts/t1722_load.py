"""Line loaders for the 36 screened witnesses. A line is dict(toks, raw, block, pil, mark)."""
import collections, io, re, unicodedata, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DL = ROOT / "dl"
PILCROWS = "¶⁋⸿"

def manifest(study):
    text = (ROOT / "results" / study / "SHA256SUMS").read_text()
    return [ln.split(None, 1)[1] for ln in text.splitlines() if ln.strip()]

def natural(s):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", s)]

def tag(e):
    return e.tag.rsplit("}", 1)[-1]

def tokens(s):
    out = []
    for c in unicodedata.normalize("NFD", s.casefold()):
        if unicodedata.category(c)[0] == "M" or unicodedata.category(c) == "Co":
            continue
        out.append(c if c.isalpha() else " ")
    return "".join(out).split()

def line(raw, block, toks=None, mark=None):
    return dict(raw=raw.strip(), block=block, toks=tokens(raw) if toks is None else toks,
                pil=raw.strip()[:1] in tuple(PILCROWS), mark=mark)

T641 = {
    "L1": "H318", "L2": "CLM13027", "L3": "Latin16195", "L4": "BIS-193", "L5": "Mazarine915",
    "L6": "UBL758", "L7": "PalLat373", "F1": "bnf_fr_412-wauchier", "F2": "bnf_fr_1728",
    "B1": "BnF_Naf_27401", "B2": "BnF_fr_263", "B3": "Lisboa_bibl_nac_13[45]",
}

def alto(wid):
    files = [f for f in manifest("t641")
             if f.endswith(".xml") and re.search("/data/" + T641[wid] + "/", f)]
    lines, block = [], 0
    for f in sorted(files, key=natural):
        root = ET.parse(DL / f).getroot()
        labels = {e.get("ID"): e.get("LABEL") for e in root.iter() if tag(e) == "OtherTag"}
        refs = lambda e: [labels.get(r) for r in (e.get("TAGREFS") or "").split()]
        for b in (e for e in root.iter() if tag(e) == "TextBlock"):
            if any(not x.startswith("Main") for x in refs(b) if x):
                continue
            block += 1
            for tl in (e for e in b if tag(e) == "TextLine"):
                if any(x not in ("DefaultLine", "MainLine", "default", "main") for x in refs(tl) if x):
                    continue
                raw = " ".join(s.get("CONTENT") or "" for s in tl if tag(s) == "String")
                lines.append(line(raw, block))
    return lines

VIENNA = {"V02": "02_-_", "V06": "06_-_", "V17": "17_-_", "V19": "19_-_",
          "VA": "Aeneas", "VC": "Cosmas"}

def vienna(wid):
    files = [f for f in manifest("t652")
             if f.startswith("t652_vienna25/src/" + VIENNA[wid]) and f.endswith(".xml")]
    lines, block = [], 0
    for f in sorted(files, key=natural):
        root = ET.parse(DL / f).getroot()
        regions = {e.get("id"): e for e in root.iter() if tag(e) == "TextRegion"}
        order = [e.get("regionRef") for e in root.iter() if tag(e) == "RegionRefIndexed"]
        ids = [r for r in order if r in regions] + [r for r in regions if r not in order]
        for rid in ids:
            g = regions[rid]
            if "marginalia" in (g.get("custom") or "") or g.get("type") == "marginalia":
                continue
            block += 1
            lines += page_lines(g, block)
    return lines

def page_lines(region, block):
    out = []
    for tl in (e for e in region if tag(e) == "TextLine"):
        raw = ""
        for te in (e for e in tl if tag(e) == "TextEquiv"):
            raw = "".join(u.text or "" for u in te if tag(u) == "Unicode")
        out.append(line(raw, block))
    return out

def endp(wid):
    z = zipfile.ZipFile(DL / "t652_endp/xml-only.zip")
    names = [n for n in z.namelist()
             if "/page_xml/LL123_" in n and n.endswith(".xml") and "__MACOSX" not in n]
    lines, block = [], 0
    for n in sorted(names, key=natural):
        root = ET.fromstring(z.read(n))
        regions = {e.get("id"): e for e in root.iter() if tag(e) == "TextRegion"}
        order = [e.get("regionRef") for e in root.iter() if tag(e) == "RegionRefIndexed"]
        ids = [r for r in order if r in regions] + [r for r in regions if r not in order]
        for rid in ids:
            if "dummy" in rid:
                continue
            got = page_lines(regions[rid], block + 1)
            if sum(any(c.isalpha() for c in x["raw"]) for x in got) >= 10:
                block += 1
                lines += got
    return lines

BERLIN = {"D1": "SBB_PK_Mgf1108", "D2": "SBB_PK_Mgf1413", "D3": "SBB_PK_Mgf516",
          "D4": "UBL_Ms688"}

def tei_text(e):
    if tag(e) in ("expan", "note", "del", "metamark"):
        return ""
    parts = [(e.text or "").strip()]
    for c in e:
        parts.append(tei_text(c))
        parts.append((c.tail or "").strip())
    return "".join(parts)

def berlin(wid):
    name = BERLIN[wid]
    outer = zipfile.ZipFile(DL / "t652_berlin/Faithful_Transcriptions_all_transcriptions.zip")
    inner = zipfile.ZipFile(io.BytesIO(outer.read(name + ".zip")))
    root = ET.fromstring(inner.read(name + "_all_transcriptions.xml"))
    xid = "{http://www.w3.org/XML/1998/namespace}id"
    position = {e.get(xid): i for i, e in enumerate(root.iter()) if tag(e) == "w" and e.get(xid)}
    lines, block = [], 0

    def walk(e, words, seq):
        t = tag(e)
        if t in ("note", "del", "expan"):
            return
        if t == "w":
            s = tei_text(e)
            words.append((e, s))
            seq.append(s)
            return
        if t == "metamark":
            seq.append("".join(e.itertext()).strip())
            return
        if t == "pc":
            seq.append(tei_text(e))
            return
        for c in e:
            walk(c, words, seq)

    for surface in (e for e in root.iter() if tag(e) == "surface"):
        for zone in (e for e in surface if tag(e) == "zone"):
            block += 1
            for ln in (e for e in zone if tag(e) == "line"):
                words, seq = [], []
                for c in ln:
                    walk(c, words, seq)
                raw = " ".join(x for x in seq if x)
                toks, first = [], None
                for w, s in words:
                    got = tokens(s)
                    if got and first is None:
                        first = w
                    toks += got
                linked = False
                if first is not None:
                    prev, nxt = first.get("prev"), first.get("next")
                    linked = bool(prev) or bool(
                        nxt and position.get(nxt.lstrip("#"), 1 << 60) < position.get(first.get(xid), 0))
                rec = line(raw, block, toks=toks)
                rec["linked"] = linked
                hy = any(tag(x) == "metamark" and x.get("function") == "hyphen" for x in ln.iter())
                rec["hyphen"] = hy or rec["raw"].endswith(("-", "="))
                lines.append(rec)
    return lines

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

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_sheet = []

def herne_rows():
    if _sheet:
        return _sheet
    outer = zipfile.ZipFile(DL / "t652_herne/spreadsheets.zip")
    z = zipfile.ZipFile(io.BytesIO(outer.read("spreadsheets/manuscript_data_metadata.xlsx")))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    head = None
    for _, row in ET.iterparse(z.open("xl/worksheets/sheet1.xml")):
        if row.tag != NS + "row":
            continue
        cells = {}
        for c in row.findall(NS + "c"):
            v, t = c.find(NS + "v"), c.get("t")
            if t == "s":
                val = shared[int(v.text)]
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(NS + "t"))
            else:
                val = v.text if v is not None else ""
            cells[re.match("[A-Z]+", c.get("r")).group(0)] = val
        row.clear()
        if head is None:
            head = cells
        else:
            _sheet.append({head[k]: cells.get(k, "") for k in head})
    return _sheet

def herne(wid):
    sig, contents = HERNE[wid]
    contents = contents.split()
    rows = [r for r in herne_rows()
            if r["codex_sig"] == sig and r["content"] in contents
            and r["language"] == "middledutch" and r["region_type"] in ("paragraph", "")]
    rows.sort(key=lambda r: (float(r["transkribuspage"] or 0), float(r["reading_order"] or 0)))
    lines = []
    for block, r in enumerate(rows):
        lines += [line(s, block) for s in r["text"].split("\n")]
    return lines

def load(wid):
    if wid in T641:
        return alto(wid)
    if wid in VIENNA:
        return vienna(wid)
    if wid in BERLIN:
        return berlin(wid)
    if wid == "P1":
        return endp(wid)
    return herne(wid)

IDS = (["L%d" % i for i in range(1, 8)] + ["F1", "F2", "B1", "B2", "B3", "V02", "V06", "V17",
       "V19", "VA", "VC", "D1", "D2", "D3", "D4", "P1"] + ["H%d" % i for i in range(1, 14)])

def language(wid):
    if wid[0] == "L" or wid in ("B3", "P1") or wid[0] == "V":
        return "Latin"
    return {"F": "French", "B": "French", "D": "German", "H": "Middle Dutch"}[wid[0]]

def pool(wid):
    """Vocabulary pool; None where only explicit marks are used."""
    if wid[0] in "VD":
        return None
    if wid[0] in "HP":
        return wid[0]
    return language(wid)
