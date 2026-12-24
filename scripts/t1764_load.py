"""The Nuremberg Letterbooks as T1764's pages: one per basic file, text from diplomatic-regularised."""
import hashlib
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

PAGE = "{http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15}"
CORPUS = "t1762_nuremberg"
MERGED = str.maketrans({"ſ": "s", "ʒ": "z", "ı": "i", "ȷ": "j"})
SUMS_SHA256 = "ff641b11ce684e06c899393a3b87bb873a03201ccbdba94cebd333e888b355f2"


def key_of(text):
    text = unicodedata.normalize("NFC", text).lower().translate(MERGED)
    return unicodedata.normalize("NFC", text)


def characters(element, expan=False, bad=False, out=None):
    """(character, inside an expan, unusable) along a Unicode element's written text."""
    out = [] if out is None else out

    def emit(text):
        out.extend((c, expan, bad) for c in text or "" if not (expan and c.isspace()))

    emit(element.text)
    for child in element:
        tag = child.tag.removeprefix(PAGE)
        if tag == "gap":
            out.append(("", expan, True))
        elif tag != "del":
            characters(child, expan or tag == "expan", bad or (tag == "ex" and not expan), out)
        emit(child.tail)
    return out


def word_of(chunk):
    """(form, abbreviated, expansion) as t1731 reads it, or None for a chunk without letters."""
    bad = any(b for _, _, b in chunk)
    letters = [i for i, (c, _, _) in enumerate(chunk) if c and unicodedata.category(c)[0] in "LM"]
    if bad:
        return (None, False, None)
    if not letters:
        return None
    key = key_of("".join(c for c, _, _ in chunk[letters[0]:letters[-1] + 1]))
    return (key, True, key) if any(e for _, e, _ in chunk) else (key, False, None)


def words(element):
    out, chunk = [], []
    for item in [*characters(element), (" ", False, False)]:
        if item[0] == "/" or item[0].isspace():
            if chunk and (word := word_of(chunk)):
                out.append(word)
            chunk = []
        else:
            chunk.append(item)
    return out


def writer_of(line_writers):
    """The writer of at least 80% of the single-writer lines, or None."""
    single = Counter(w for w in line_writers if w and "," not in w)
    if not single:
        return None
    writer, n = single.most_common(1)[0]
    return writer if 5 * n >= 4 * sum(single.values()) else None


def read(dl):
    """[{book, pages}] with pages in basic file order: {id, basic writers, lines [(writerID, words)]}."""
    root = Path(dl) / CORPUS
    sums_bytes = (root / "SHA256SUMS").read_bytes()
    if hashlib.sha256(sums_bytes).hexdigest() != SUMS_SHA256:
        raise SystemExit("SHA256SUMS: unexpected SHA-256")
    sums = {}
    for row in sums_bytes.decode().splitlines():
        digest, name = row.split("  ", 1)
        sums[name.removeprefix("./")] = digest

    def parse(path):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != sums[path.relative_to(root).as_posix()]:
            raise SystemExit(f"{path.relative_to(root)}: unexpected SHA-256")
        return ET.fromstring(data)

    books, at = [], {}
    for folder in sorted((root / "basic").iterdir()):
        pages = []
        for path in sorted(folder.glob("*.xml"), key=lambda f: f.name):
            page = parse(path).find(PAGE + "Page")
            image = page.get("imageFilename")
            if image in at:
                raise ValueError(f"two basic files for {image}")
            at[image] = (folder.name, {"id": path.name, "lines": [],
                                       "basic": [x.get("writerID") for x in page.iter(PAGE + "TextLine")]})
            pages.append(at[image][1])
        books.append({"book": folder.name, "pages": pages})
    for book in books:
        folder = root / "diplomatic-regularised" / book["book"]
        for path in sorted(folder.glob("*.xml"), key=lambda f: int(f.stem)):
            for page in parse(path).findall(PAGE + "Page"):
                name, target = at[page.get("imageFilename")]
                if name != book["book"]:
                    raise ValueError(f"{path.name}: a page of another book")
                for line in page.iter(PAGE + "TextLine"):
                    text = line.find(f"{PAGE}TextEquiv/{PAGE}Unicode")
                    target["lines"].append((line.get("writerID"), [] if text is None else words(text)))
    return books
