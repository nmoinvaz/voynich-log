"""Pages, lines and words of the T1616 manuscripts, with each abbreviated word's expansion.

A word is (form, abbreviated, expansion): an abbreviated word without a recorded expansion has None,
and a word that must not be counted at all has form None.
"""
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import t1616_load as L
import t1616_marks as M

ROOT = Path(__file__).resolve().parents[1]
PINS_SHA = "f17049749323e0885bc0c8ed7a0543af8e96a8679481426d558fb756aa9f8f66"
PLAIN = "spreadsheets/manuscript_data_metadata.xlsx"
RICH = "spreadsheets/manuscript_data_metadata_rich.xlsx"
AGREE, MIN_ALIGNED, BAND = 0.9, 2, 40


def check_pins(dl):
    pins = ROOT / "results" / "t1616" / "SHA256SUMS"
    if sha256(pins.read_bytes()).hexdigest() != PINS_SHA:
        raise SystemExit("SHA256SUMS: unexpected SHA-256")
    for line in pins.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        if sha256((dl / rel).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{rel}: SHA-256 differs from T1616's pin")


def fold(word):
    return unicodedata.normalize("NFC", word.casefold()).replace("\ua75b", "r")


def manuscript(language):
    return {"language": language, "pages": [], "lines": [], "stats": Counter()}


def page_of(ms, page, **extra):
    ms["pages"].append({"id": page, **extra})
    return len(ms["pages"]) - 1


def cremma(dl):
    out = {}
    for folder, path in L.cremma_files(dl):
        ms = out.setdefault(folder, manuscript("Latin"))
        root = ET.fromstring(path.read_bytes())
        tags = {t.get("ID"): t.get("LABEL") for t in root.findall(".//{*}OtherTag")}
        page = page_of(ms, f"{folder}/{path.stem}")
        for block in root.findall(".//{*}TextBlock"):
            role = tags.get(block.get("TAGREFS"), "")
            if role and not role.startswith("MainZone"):
                continue
            for line in block.findall("{*}TextLine"):
                if tags.get(line.get("TAGREFS"), "") in ("DefaultLine", "Main", ""):
                    words = M.words(" ".join(x.get("CONTENT", "") for x in line.findall("{*}String")))
                    ms["lines"].append((page, [(fold(w), M.abbreviated(w), None) for w in words]))
    return out


def expanded(node):
    if node.tag.split("}")[-1] in ("abbr", "note", "del"):
        return ""
    return (node.text or "") + "".join(expanded(e) + (e.tail or "") for e in node)


def flat_expanded(node):
    """L.flat with each choice read as its expansion."""
    tag = node.tag.split("}")[-1]
    if tag in ("abbr", "note", "del"):
        return ""
    if tag == "w":
        return " " + "".join(expanded(node).split()) + " "
    return (node.text or "") + "".join(flat_expanded(e) + (e.tail or "") for e in node)


def german_line(written, full, stats):
    a, b = M.words(written), M.words(full)
    if len(a) != len(b):
        stats["lines_with_unequal_word_counts"] += 1
        return [(None, False, None) for _ in a]
    out = []
    for w, x in zip(a, b):
        if fold(w) != fold(x):
            out.append((fold(w), True, fold(x)))
        else:
            out.append((fold(w), M.abbreviated(w, M.GERMAN_VOWEL_MARKS), None))
    return out


def berlin(dl):
    out = {}
    with ZipFile(dl / L.BERLIN) as archive:
        for name in sorted(archive.namelist()):
            shelf = Path(name).stem
            if not name.endswith(".zip") or shelf not in L.GERMAN:
                continue
            with ZipFile(BytesIO(archive.read(name))) as inner:
                doc = ET.fromstring(inner.read(shelf + "_all_transcriptions.xml"))
            ms = out.setdefault(L.GERMAN[shelf], manuscript("German"))
            seen = 0
            for number, surface in enumerate(doc.findall(".//{*}surface")):
                page = page_of(ms, f"{L.GERMAN[shelf]}/{number}")
                for line in surface.findall(".//{*}line"):
                    seen += 1
                    written = " ".join(L.flat(line).split())
                    full = " ".join(flat_expanded(line).split())
                    ms["lines"].append((page, german_line(written, full, ms["stats"])))
            if seen != len(doc.findall(".//{*}surface//{*}line")):
                raise ValueError(f"{shelf}: surfaces are nested")
    return dict(sorted(out.items()))


def base(word):
    """The plain letters of an abbreviated word, without its marks and signs."""
    return "".join(c for c in unicodedata.normalize("NFD", fold(word))
                   if unicodedata.category(c)[0] == "L" and not M.is_mark(c))


def subsequence(short, long):
    rest = iter(long)
    return all(c in rest for c in short)


def score(word, abbreviated, expansion):
    """How well a written word matches a word of the expanded text, or 0."""
    if not abbreviated:
        return 4 if fold(word) == expansion else 0
    letters = base(word)
    if not letters:
        return 1
    return 2 if letters[0] == expansion[0] and subsequence(letters, expansion) else 0


def align(written, full):
    """[(written index, expanded index)] of the best in-order matching, within a band."""
    n, m = len(written), len(full)
    if not n or not m:
        return []
    band = BAND + abs(n - m)
    best, back = {}, {}
    ranges = [range(max(0, i * m // n - band), min(m + 1, i * m // n + band + 1)) for i in range(n + 1)]
    for i in range(n + 1):
        for j in ranges[i]:
            value, step = 0, None
            if i and (i - 1, j) in best and best[i - 1, j] >= value:
                value, step = best[i - 1, j], (i - 1, j)
            if j and (i, j - 1) in best and best[i, j - 1] >= value:
                value, step = best[i, j - 1], (i, j - 1)
            if i and j and (i - 1, j - 1) in best:
                gain = score(written[i - 1][0], written[i - 1][1], full[j - 1])
                if gain and best[i - 1, j - 1] + gain > value:
                    value, step = best[i - 1, j - 1] + gain, (i - 1, j - 1)
            best[i, j], back[i, j] = value, step
    out, at = [], (n, m)
    while at in back and back[at] is not None:
        before = back[at]
        if before == (at[0] - 1, at[1] - 1):
            out.append((before[0], before[1]))
        at = before
    return out[::-1]


def herne_regions(dl, sheet):
    with ZipFile(dl / L.HERNE) as archive:
        records = L.sheet_rows(archive.read(sheet))
    header = next(records)
    column = {v: k for k, v in header.items()}
    for row in records:
        get = lambda name, default="": row.get(column[name], default)
        shelf = get("codex_sig").split(", ")[-1]
        if shelf not in L.DUTCH:
            continue
        key, works = L.DUTCH[shelf]
        if get("content") not in works or get("region_type", "paragraph") != "paragraph":
            continue
        if get("language") == "middledutch":
            yield key, get


def herne_lexicon(dl):
    """Abbreviated spelling -> expansion, over every aligned region of the Herne manuscripts.

    Returns it with the number of spellings aligned at all."""
    aligned = {}
    for _, get in herne_regions(dl, RICH):
        written = [(w, M.abbreviated(w)) for line in get("text").splitlines() for w in M.words(line)]
        full = [fold(w) for line in get("expanded").splitlines() for w in M.words(line)]
        for i, j in align(written, full):
            if written[i][1]:
                aligned.setdefault(fold(written[i][0]), Counter())[full[j]] += 1
    lexicon = {}
    for spelling, counts in aligned.items():
        expansion, top = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        if counts.total() >= MIN_ALIGNED and top >= AGREE * counts.total():
            lexicon[spelling] = expansion
    return lexicon, len(aligned)


def herne(dl):
    lexicon, spellings = herne_lexicon(dl)
    out, pages = {}, {}
    for key, get in herne_regions(dl, PLAIN):
        ms = out.setdefault(key, manuscript("Middle Dutch"))
        where = (key, get("codex_sig"), get("image_filename"), get("folium"))
        if where not in pages:
            pages[where] = page_of(ms, f"{key}/{get('folium')}/{get('image_filename')}", gt=True)
        page = ms["pages"][pages[where]]
        page["gt"] = page["gt"] and get("transcription") == "GT"
        context = (get("scribe"), get("content"))
        for line in get("text").splitlines():
            words = [(fold(w), M.abbreviated(w)) for w in M.words(line)]
            ms["lines"].append((pages[where], [(w, a, lexicon.get(w) if a else None) for w, a in words],
                                context))
    for ms in out.values():
        ms["stats"]["herne_spellings_aligned"] = spellings
        ms["stats"]["herne_spellings_with_one_expansion"] = len(lexicon)
    return dict(sorted(out.items(), key=lambda kv: (len(kv[0]), kv[0])))


def check_lines(dl, out):
    """Stop unless each manuscript has T1616's lines, word for word."""
    for read in (L.cremma, L.berlin, L.herne):
        for key, lines in read(dl).items():
            theirs = sorted(len(M.words(line)) for line in lines)
            ours = sorted(len(line[1]) for line in out[key]["lines"])
            if theirs != ours:
                raise ValueError(f"{key}: lines differ from T1616's ({len(ours)} against {len(theirs)})")


def corpus(dl):
    """Manuscript -> pages and lines, in T1616's order."""
    dl = Path(dl)
    check_pins(dl)
    out = {**dict(sorted(cremma(dl).items())), **berlin(dl), **herne(dl)}
    check_lines(dl, out)
    return out
