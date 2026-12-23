"""T1651: Latin loaders, units and pouring. The rules are in results/t1651/plan.md.

Run as a script for the self-test.
"""
import hashlib, html, json, re, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import t1632_lib as L
import t442_ivtff as V

ROOT = Path(__file__).resolve().parent.parent
VOWELS = "eaiou"
PAIR = re.compile(r"[cs]([aeiou])")
MIN_N, PAGES, UNITS = 20, 182, 11569
PLINY = "pliny/phi0978.phi001.perseus-lat2.xml"
VULGATE = "bible/Latin.xml"
GC2A = "ivtff/GC2a-n.txt"
CREMMA = "t641_CREMMA-Medieval-LAT/src/data"
SHA = {PLINY: "113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37",
       VULGATE: "5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31",
       GC2A: L.FILES["GC2a"]}
SEGMENT = re.compile(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", re.S)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(dl, name):
    path = Path(dl) / name
    if sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path.read_text(encoding="utf-8")


def fold(text, superscript_breaks=False):
    s = unicodedata.normalize("NFD", text.casefold())
    if superscript_breaks:
        s = "".join("*" if unicodedata.name(c, "").startswith("COMBINING LATIN SMALL LETTER") else c for c in s)
    s = "".join(c for c in s if unicodedata.category(c)[0] != "M")
    return s.replace("v", "u").replace("j", "i")


def units(text, superscript_breaks=False):
    """The vowel of each pair, in text order."""
    return PAIR.findall(fold(text, superscript_breaks))


def pliny_body(source):
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', source)
    books = [body for n, body in zip(parts[1::2], parts[2::2]) if 20 <= int(n) <= 27]
    text = " ".join(books)
    assert len(books) == 8 and not re.search(r"<(note|bibl|head)\b[^>]*/>", text)
    text = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", text, flags=re.S)
    text = re.sub(r"</?add\b[^>]*>", "", text)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def vulgate_body(source):
    segments = SEGMENT.findall(source)
    assert segments and not any("<" in s for s in segments)
    return html.unescape(" ".join(segments))


def cremma_files(dl):
    """Manuscript folder -> its plain ALTO files, both in name order."""
    folders = sorted(p for p in (Path(dl) / CREMMA).iterdir() if p.is_dir())
    return {f.name: sorted(p for p in f.glob("*.xml") if not p.name.endswith(".chocomufin.xml")) for f in folders}


def cremma_page(path):
    """The DefaultLine lines of the MainZone blocks of one ALTO file."""
    root = ET.parse(path).getroot()
    tags = {t.get("ID"): t.get("LABEL") for t in root.findall(".//{*}OtherTag")}
    lines = []
    for block in root.findall(".//{*}TextBlock"):
        if tags.get(block.get("TAGREFS")) != "MainZone":
            continue
        for line in block.findall("{*}TextLine"):
            if tags.get(line.get("TAGREFS")) == "DefaultLine":
                lines.append(" ".join(s.get("CONTENT", "") for s in line.findall("{*}String")))
    return "\n".join(lines)


def voynich_sizes(dl):
    """(page, units) of the pages T1632 scored in GC2a, in manuscript order."""
    read(dl, GC2A)
    strata = [(key, pages) for key, pages in L.load(dl, "GC2a") if len(pages) > 1]
    committed = json.loads((ROOT / "results/t1632/power.json").read_text())["GC2a"]["strata"]
    want = {tuple(s["key"]): sorted(s["sizes"]) for s in committed if len(s["sizes"]) > 1}
    assert {key: sorted(sum(c) for _, c in pages) for key, pages in strata} == want
    size = {page: sum(c) for _, pages in strata for page, c in pages}
    _, loci = V.read(Path(dl) / GC2A)
    order = dict.fromkeys(x["page"] for x in loci if x["ltype"][0] == "P")
    sizes = [(page, size[page]) for page in order if page in size]
    assert len(sizes) == PAGES and sum(n for _, n in sizes) == UNITS
    return sizes


def counts_of(found, vowels=VOWELS):
    return [found.count(v) for v in vowels]


def pour(found, sizes, key, vowels=VOWELS):
    """One stratum: each page takes the next n units of the text."""
    if len(found) < sum(n for _, n in sizes):
        raise SystemExit(f"{key}: only {len(found)} units")
    pages, a = [], 0
    for page, n in sizes:
        pages.append((page, counts_of(found[a:a + n], vowels)))
        a += n
    return [((key, "-", "-"), pages)]


def cremma(dl, superscript_breaks=False):
    """Manuscript -> [(file, units)] of its eligible pages."""
    out = {}
    for name, files in cremma_files(dl).items():
        pages = [(p.name, units(cremma_page(p), superscript_breaks)) for p in files]
        out[name] = [(page, found) for page, found in pages if len(found) >= MIN_N]
    return out


def selftest():
    assert units("Casa suavis, scio; sjc") == ["a", "a", "u", "i", "i"]
    assert units("ſecunda cõsul cũ ĉ a") == ["e", "u", "o", "u", "u"]
    assert units("c\u0363ri") == [] and units("c\u0363ut") == ["u"]
    assert units("c\u0363ut", superscript_breaks=True) == []
    assert units("c\nas e") == []
    assert pliny_body("".join(f'<div type="textpart" subtype="book" n="{n}">s<add>a</add>x<note>sa</note>'
                              for n in range(19, 29))).split() == ["sax"] * 8
    assert vulgate_body("<seg id='b.GEN.1.1' type='verse'>sic &amp; so</seg>") == "sic & so"
    poured = pour(list("eeaiouee"), [("x", 3), ("y", 5)], "t")
    assert poured == [(("t", "-", "-"), [("x", [2, 1, 0, 0, 0]), ("y", [2, 0, 1, 1, 1])])]
    assert L.score(poured, k=len(VOWELS), perms=10)["strata"][0]["section"] == "t"
    print("self-test passed")


if __name__ == "__main__":
    selftest()
