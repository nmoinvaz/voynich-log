"""Read the written lines of each manuscript as lists of raw word strings."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import csv
import xml.etree.ElementTree as ET
from zipfile import ZipFile

CREMMA = "t641_CREMMA-Medieval-LAT/src"
BERLIN = "t652_berlin/Faithful_Transcriptions_all_transcriptions.zip"
HERNE = "t652_herne/spreadsheets.zip"
PARIS = "t652_endp/xml-only.zip"
VIENNA = "t652_vienna25/src"
GERMAN = {"SBB_PK_Mgf1108": "D1", "SBB_PK_Mgf1413": "D2", "SBB_PK_Mgf516": "D3", "UBL_Ms688": "D4"}
DUTCH = {
    "1805-1808": ("H1", ["dialogenGreg1_3", "dialogenGreg4"]),
    "2485": ("H2", ["regelBened"]),
    "2849-51": ("H3", ["handelingenapostelen"]),
    "2877-78": ("H4", ["HadBrief"]),
    "2879-80": ("H5", ["HadBrief"]),
    "2979": ("H6", ["evangMat"]),
    "3091": ("H7", ["tabernRuusbr"]),
    "941": ("H8", ["HadBrief"]),
    "920": ("H9", ["sevenslotenRuus"]),
    "8224": ("H10", ["horlogium"]),
    "O 256": ("H11", ["evangMath", "evangLuc", "evangMarc", "evangJoh"]),
    "12.857": ("H12", ["evang"]),
    "65": ("H13", ["horlogium"]),
}


def cremma_files(dl):
    for path in sorted((dl / CREMMA / "data").glob("*/*.xml")):
        if not path.name.endswith(".chocomufin.xml"):
            yield path.parent.name, path


def cremma(dl):
    out = defaultdict(list)
    for folder, path in cremma_files(dl):
        root = ET.fromstring(path.read_bytes())
        tags = {t.get("ID"): t.get("LABEL") for t in root.findall(".//{*}OtherTag")}
        for block in root.findall(".//{*}TextBlock"):
            role = tags.get(block.get("TAGREFS"), "")
            if role and not role.startswith("MainZone"):
                continue
            for line in block.findall("{*}TextLine"):
                if tags.get(line.get("TAGREFS"), "") in ("DefaultLine", "Main", ""):
                    out[folder].append(" ".join(x.get("CONTENT", "") for x in line.findall("{*}String")))
    return out


def written(node):
    if node.tag.split("}")[-1] in ("expan", "note", "del"):
        return ""
    return (node.text or "") + "".join(written(e) + (e.tail or "") for e in node)


def flat(node):
    """Written text of a TEI line, with each outermost w element as one unbroken word."""
    tag = node.tag.split("}")[-1]
    if tag in ("expan", "note", "del"):
        return ""
    if tag == "w":
        return " " + "".join(written(node).split()) + " "
    return (node.text or "") + "".join(flat(e) + (e.tail or "") for e in node)


def berlin(dl):
    out = defaultdict(list)
    with ZipFile(dl / BERLIN) as archive:
        for name in sorted(archive.namelist()):
            shelf = Path(name).stem
            if not name.endswith(".zip") or shelf not in GERMAN:
                continue
            with ZipFile(BytesIO(archive.read(name))) as inner:
                doc = ET.fromstring(inner.read(shelf + "_all_transcriptions.xml"))
            for line in doc.findall(".//{*}surface//{*}line"):
                out[GERMAN[shelf]].append(" ".join(flat(line).split()))
    return out


def sheet_rows(data):
    with ZipFile(BytesIO(data)) as book:
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = ["".join(e.itertext()) for e in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            for _, e in ET.iterparse(sheet):
                if e.tag.endswith("}row"):
                    row = {}
                    for c in e.findall("{*}c"):
                        value = "".join(c.itertext())
                        col = "".join(ch for ch in c.get("r") if ch.isalpha())
                        row[col] = strings[int(value)] if c.get("t") == "s" else value
                    yield row
                    e.clear()


def herne(dl):
    out = defaultdict(list)
    with ZipFile(dl / HERNE) as archive:
        records = sheet_rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx"))
    header = next(records)
    assert [header[c] for c in "BHKRS"] == ["codex_sig", "region_type", "text", "content", "language"]
    for row in records:
        shelf = row["B"].split(", ")[-1]
        if shelf not in DUTCH:
            continue
        key, works = DUTCH[shelf]
        if row.get("R") not in works or row.get("H", "paragraph") != "paragraph":
            continue
        if row.get("S") == "middledutch":
            out[key].extend(row.get("K", "").splitlines())
    return out


def page_lines(data):
    for line in ET.fromstring(data).findall(".//{*}TextLine"):
        yield line.findtext("{*}TextEquiv/{*}Unicode", "")


def paris(dl):
    """Main text of LL123, only used to show that the source expands abbreviations."""
    out = defaultdict(list)
    with ZipFile(dl / PARIS) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".xml") and Path(name).name.startswith("LL123_"):
                out["P1"].extend(page_lines(archive.read(name)))
    return out


def vienna(dl):
    """Only used to show that the source expands abbreviations."""
    out = defaultdict(list)
    for path in sorted((dl / VIENNA).glob("*/page/*.xml")):
        stem = path.parents[1].name.split("_")[0]
        out["V" + {"Aeneas": "A", "Cosmas": "C"}.get(stem, stem)].extend(page_lines(path.read_bytes()))
    return out


def inputs(dl):
    paths = [path for _, path in cremma_files(dl)]
    paths += [dl / CREMMA / "data-registry.csv", dl / BERLIN, dl / HERNE, dl / PARIS]
    paths += sorted((dl / VIENNA).glob("*/page/*.xml"))
    return "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(dl)}\n" for p in sorted(paths))


VERSE = {"CCCC-MSS-236", "Latin6395", "Latin8236", "LaurentianusPluteus33.31", "LaurentianusPluteus39.34"}
DATES = {"D1": "1472", "D2": "1425-1475", "D3": "1457-1460", "D4": "1300-1399",
         "H1": "1395", "H2": "1373", "H3": "1375-1400", "H4": "1350-1400", "H5": "1325-1350",
         "H6": "1350", "H7": "1350-1375", "H8": "1350", "H9": "1325-1400", "H10": "1350",
         "H11": "1325-1350", "H12": "1375-1400", "H13": "1375-1400"}


def info(dl):
    """Manuscript to (language, date, form)."""
    out = {key: ("German" if key[0] == "D" else "Middle Dutch", date, "prose") for key, date in DATES.items()}
    with open(dl / CREMMA / "data-registry.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["Folder"].split("/")[-1]
            first, last = row["notBefore"], row["notAfter"]
            date = first if first == last else f"{first}-{last}"
            out[key] = ("Latin", date, "verse" if key in VERSE else "prose")
    return out


def corpus(dl):
    """Every scored manuscript's physical lines, in a fixed order."""
    out = {}
    for read in (cremma, berlin, herne):
        got = read(dl)
        for key in sorted(got, key=lambda k: (k[0], len(k), k) if read is herne else (k,)):
            out[key] = got[key]
    return out
