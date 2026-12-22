"""Read physical manuscript lines without running source distribution code."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t641_ordinary as old

ROOT = Path(__file__).resolve().parents[1] / "results/t652"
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
LATIN = old.LATIN | {"P1", "V02", "V06", "V17", "V19", "VA", "VC"}


def manifest(dl):
    paths = [dl / name for name in (BERLIN, HERNE, PARIS)]
    paths += list((dl / VIENNA).glob("*/page/*.xml"))
    paths += [dl / VIENNA / name for name in ("README.md", "guidelines.md")]
    return "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(dl)}\n" for p in sorted(paths))


def page_regions(data):
    for region in ET.fromstring(data).findall(".//{*}TextRegion"):
        lines = []
        for el in region.findall("{*}TextLine"):
            text = el.findtext("{*}TextEquiv/{*}Unicode", "").strip()
            if tokens := old.words(text):
                lines.append((text, tokens))
        yield region, lines


def vienna(dl, raw):
    for path in sorted((dl / VIENNA).glob("*/page/*.xml")):
        stem = path.parents[1].name.split("_")[0]
        key = "V" + {"Aeneas": "A", "Cosmas": "C"}.get(stem, stem)
        for region, lines in page_regions(path.read_bytes()):
            if "marginalia" not in str(region.attrib) and lines:
                raw[key].append([(s, w, False, s.endswith("¬")) for s, w in lines])


def paris(dl, raw, excluded):
    with ZipFile(dl / PARIS) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".xml"):
                continue
            for region, lines in page_regions(archive.read(name)):
                if Path(name).name.startswith("LL123_"):
                    if len(lines) >= 10 and "dummy" not in region.get("id", ""):
                        raw["P1"].append(lines)
                else:
                    excluded["Paris · unresolved image IDs"] += len(lines)


def written(node):
    if node.tag.split("}")[-1] in ("expan", "note", "del"):
        return ""
    return (node.text or "") + "".join(written(e) + (e.tail or "") for e in node)


def german(line):
    tokens, prev, nxt = [], False, False
    for w in line.findall(".//{*}w"):
        if words := old.words(written(w)):
            if not tokens:
                prev = bool(w.get("prev"))
            tokens.extend(words)
            nxt = bool(w.get("next"))
    if tokens:
        marker = line.find(".//{*}metamark[@function='hyphen']") is not None
        return written(line).strip(), tokens, prev, nxt or marker


def berlin(dl, raw, excluded):
    with ZipFile(dl / BERLIN) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".zip"):
                continue
            shelf = Path(name).stem
            with ZipFile(BytesIO(archive.read(name))) as inner:
                doc = ET.fromstring(inner.read(shelf + "_all_transcriptions.xml"))
            if shelf not in GERMAN:
                excluded[shelf] = len(doc.findall(".//{*}line"))
                continue
            for page in doc.findall(".//{*}surface"):
                block = [row for line in page.findall(".//{*}line") if (row := german(line))]
                if block:
                    raw[GERMAN[shelf]].append(block)


def rows(data):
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


def herne(dl, raw, excluded):
    with ZipFile(dl / HERNE) as archive:
        records = rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx"))
        header = next(records)
        assert [header[c] for c in "BHKRS"] == ["codex_sig", "region_type", "text", "content", "language"]
        for row in records:
            shelf = row["B"].split(", ")[-1]
            lines = row.get("K", "").splitlines()
            if shelf not in DUTCH:
                excluded[row["B"]] += len(lines)
                continue
            key, works = DUTCH[shelf]
            if row.get("R") not in works or row.get("H", "paragraph") != "paragraph":
                continue
            if row.get("S") != "middledutch":
                continue
            block = [(s.strip(), words) for s in lines if (words := old.words(s))]
            if block:
                raw[key].append(block)


def marked(block, count):
    for i, (s, tokens, prev, nxt) in enumerate(block):
        count["lines"] += 1
        first = i == 0 or s.startswith(("¶", "⁋"))
        if prev or (i and block[i-1][3]):
            count["marked"] += 1
            tokens = tokens[1:]
        if tokens:
            count["first" if first else "later"] += 1
            yield first, [word[0] for word in tokens]
        else:
            count["empty"] += 1


def panel(dl):
    raw, excluded = defaultdict(list), Counter()
    vienna(dl, raw)
    berlin(dl, raw, excluded)
    paris(dl, raw, excluded)
    herne(dl, raw, excluded)
    if set(raw) != LATIN - old.LATIN | set(GERMAN.values()) | {v[0] for v in DUTCH.values()}:
        raise ValueError(f"candidate mismatch {sorted(raw)}")
    vocab = defaultdict(Counter)
    for key, blocks in raw.items():
        if key[0] in "PH":
            for block in blocks:
                for _, tokens in block:
                    vocab[key[0]].update(tokens[1:-1])
    clean, counts = {}, defaultdict(Counter)
    for key, blocks in raw.items():
        if key[0] in "PH":
            clean[key] = [list(old.clean(b, vocab[key[0]], counts[key])) for b in blocks]
        else:
            clean[key] = [list(marked(b, counts[key])) for b in blocks]
    return clean, counts, excluded


if __name__ == "__main__":
    print(manifest(Path(sys.argv[4])), end="")
