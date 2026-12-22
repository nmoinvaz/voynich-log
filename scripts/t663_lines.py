"""Reconstruct the frozen T652 blocks with their page and word-length information."""
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t652_sources as src
from t659_final import gc, glyphs, read

MARKS = tuple("-‐‑⸗=¬")
READINGS = ("ZL3b", "IT2a", "GC2a")


def frozen(dl, mutation):
    for group in (src.old.sources, src):
        if group.manifest(dl) != (group.ROOT / "SHA256SUMS").read_text():
            raise ValueError("source hashes changed")
    rows = [[s.strip() for s in line.split("|")[1:-1]]
            for line in (src.ROOT / "candidates.md").read_text().splitlines() if line.startswith("| ")]
    keys = [r[0] for r in rows if r[-1] == "yes"]
    if mutation == "list":
        keys.pop()
    if len(set(keys)) != 21 or len(keys) != 21:
        raise ValueError("T652 panel changed")
    return {key: next(tuple(map(int, r[1:6])) for r in rows if r[0] == key and len(r) == 8)
            for key in keys}


def sources(dl):
    # Keep the T641 vocabulary pools intact, including non-admitted witnesses.
    for _, folder, path in src.old.sources.files(dl):
        key = src.old.IDS[folder]
        for block in src.old.blocks(path):
            yield key, path, block, "Latin" if key in src.old.LATIN else "French"
    for path in sorted((dl / src.VIENNA).glob("*/page/*.xml")):
        stem = path.parents[1].name.split("_")[0]
        key = "V" + {"Aeneas": "A", "Cosmas": "C"}.get(stem, stem)
        for region, lines in src.page_regions(path.read_bytes()):
            if "marginalia" not in str(region.attrib) and lines:
                yield key, path, [(s, w, False, s.endswith("¬")) for s, w in lines], None
    with ZipFile(dl / src.BERLIN) as archive:
        for shelf, key in src.GERMAN.items():
            with ZipFile(BytesIO(archive.read(shelf + ".zip"))) as inner:
                doc = ET.fromstring(inner.read(shelf + "_all_transcriptions.xml"))
            for i, page in enumerate(doc.findall(".//{*}surface")):
                block = [r for el in page.findall(".//{*}line") if (r := src.german(el))]
                if block:
                    yield key, i, block, None
    with ZipFile(dl / src.PARIS) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".xml") and Path(name).name.startswith("LL123_"):
                for region, lines in src.page_regions(archive.read(name)):
                    if len(lines) >= 10 and "dummy" not in region.get("id", ""):
                        yield "P1", name, lines, "Paris"
    with ZipFile(dl / src.HERNE) as archive:
        rows = src.rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx"))
        header = next(rows)
        if header["C"] != "transkribuspage":
            raise ValueError("missing Herne page field")
        for r in rows:
            key, works = src.DUTCH.get(r["B"].split(", ")[-1], (None, ()))
            if r.get("R") not in works or r.get("S") != "middledutch" or r.get("H", "paragraph") != "paragraph":
                continue
            block = [(s.strip(), w) for s in r.get("K", "").splitlines() if (w := src.old.words(s))]
            if block:
                yield key, r["C"], block, "Herne"


def manuscripts(dl, selected):
    vocab = defaultdict(Counter)
    raw = defaultdict(list)
    for key, page, block, pool in sources(dl):
        if pool:
            for _, w in block:
                vocab[pool].update(w[1:-1])
        if key in selected:
            raw[key].append((page, block, pool))
    for key in selected:
        yield key, [(page, block, vocab[pool] if pool else None) for page, block, pool in raw[key]]


def voynich(repo, dl):
    gc.shares.old.vx.setup(repo, dl)
    for name in READINGS:
        table = gc.mapping.tables()["GC"] if name == "GC2a" else None
        path = dl / "ivtff/GC2a-n.txt" if table else repo / f"voynich_20261028/data/{name}-n.txt"
        if table:
            gc.fixture(table)
        meta, tokens = read(path, table)
        _, loci = gc.iv.read(path)
        for section in "AB":
            vocab, blocks = Counter(), []
            previous = None
            for loc in loci:
                page = loc["page"]
                if meta[page].get("L") != section or not loc["ltype"].startswith("P"):
                    continue
                if previous != page or loc["pstart"]:
                    blocks.append((page, [], vocab))
                words = tokens[page, loc["num"]]
                vocab.update(w for w in words[1:-1] if w)
                blocks[-1][1].append(("", words))
                previous = None if loc["pend"] else page
            yield name + "-" + section, blocks


def boundary(block, i, vocab):
    s, w, *flags = block[i]
    first = not i or s.startswith(("¶", "⁋"))
    if vocab is None:
        return first, "marked" if flags[0] or (i and block[i-1][3]) else ""
    if first or not w or not w[0]:
        return first, ""
    prev, earlier = block[i-1]
    if prev.endswith(MARKS):
        return first, "marked"
    if not earlier or not earlier[-1]:
        return first, ""
    if vocab[earlier[-1]+w[0]] > vocab[w[0]]:
        return first, "guessed"
    if not vocab[w[0]] and (not prev or not unicodedata.category(prev[-1]).startswith("P")):
        return first, "guessed"
    return first, ""


def collect(blocks, manuscript, mutate=False):
    rows, terminal, c = [], [], Counter()
    for page, block, vocab in blocks:
        flags = [boundary(block, i, vocab) for i in range(len(block))]
        for i, (s, words, *marks) in enumerate(block):
            first, reason = flags[i]
            c["all"] += 1
            if reason:
                words = words[1:]
                c[reason] += 1
            if words:
                c["first" if first else "later"] += 1
            if not words or not words[-1]:
                c["empty"] += 1
                continue
            ends = i+1 == len(block) or flags[i+1][0]
            if ((marks and marks[-1]) or (not marks and s.endswith(MARKS))
                    or (not ends and flags[i+1][1] and not mutate)):
                c["split"] += 1
                continue
            if not ends and (not block[i+1][1] or not block[i+1][1][0]):
                c["unknown"] += 1
                continue
            sizes = tuple(len(w) if manuscript else len(glyphs(w)) for w in words if w)
            if len(sizes) < 4:
                c["short"] += 1
                continue
            record = page, sizes, bool(words[0]), words[-1].endswith("m")
            (terminal if ends else rows).append(record)
    return rows, terminal, c


def texts(repo, dl, mutation):
    selected = frozen(dl, mutation)
    for key, blocks in manuscripts(dl, selected):
        rows, terminal, c = collect(blocks, True)
        if tuple(c[k] for k in ("all", "first", "later", "marked", "guessed")) != selected[key]:
            raise ValueError(f"T652 inventory mismatch for {key}")
        yield key, rows, terminal, c
    for key, blocks in voynich(repo, dl):
        yield key, *collect(blocks, False)
