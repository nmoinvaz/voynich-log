"""Recount T974's rank-frequency curvature from its stated rule.

usage: t1003_recount.py DL MEDIEVAL OUT
"""
from collections import Counter
from hashlib import sha256
from html import unescape
from io import BytesIO
from math import floor, log
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERNE = "t652_herne/spreadsheets.zip"
CELLS = [(reading, lang) for reading in ("ZL3b", "IT2a") for lang in "AB"]
BIBLES = ("French", "Dutch")
LOCUS = re.compile(r"<(f\w+)\.\w+,[@+*=&~/](\w\w)[^>]*>\s*(.*)")
PAGE = re.compile(r"<(f\w+)>\s*<!(.*)>")


def voynich_words(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", " ", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}]", "", text)
    # @123; holds no separator, so the word that carries it fails the a-z test below
    return [w for w in re.split(r"[\s.,]+", text) if re.fullmatch("[a-z]+", w)]


def cells_of(path, reading):
    lang, out = {}, {"A": [], "B": []}
    for line in path.read_text(encoding="latin-1").splitlines():
        if m := PAGE.match(line):
            found = re.search(r"\$L=(\w)", m[2])
            lang[m[1]] = found[1] if found else None
        elif (m := LOCUS.match(line)) and m[2].startswith("P") and lang.get(m[1]):
            out[lang[m[1]]] += voynich_words(m[3])
    return {(reading, k): v for k, v in out.items()}


def bible_words(path):
    text = unescape(re.sub(r"<[^>]*>", " ", path.read_text(encoding="utf-8")))
    return re.findall(r"[^\W\d_]+", text.lower())


def sheet_rows(data):
    with ZipFile(BytesIO(data)) as book:
        strings = ["".join(e.itertext()) for e in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for e in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).findall(".//{*}row"):
            row = {}
            for c in e.findall("{*}c"):
                value = "".join(c.itertext())
                col = "".join(ch for ch in c.get("r") if ch.isalpha())
                row[col] = strings[int(value)] if c.get("t") == "s" else value
            yield row


# same row filter and word rule as the T652 reader's Herne part
def h1_words(folder):
    with ZipFile(folder / HERNE) as archive:
        records = sheet_rows(archive.read("spreadsheets/manuscript_data_metadata.xlsx"))
    header = next(records)
    if [header[c] for c in "BHKRS"] != ["codex_sig", "region_type", "text", "content", "language"]:
        raise ValueError("unexpected spreadsheet columns")
    out = []
    for row in records:
        if (row["B"].split(", ")[-1] == "1805-1808"
                and row.get("R") in ("dialogenGreg1_3", "dialogenGreg4")
                and row.get("H", "paragraph") == "paragraph" and row.get("S") == "middledutch"):
            for line in row.get("K", "").splitlines():
                base = unicodedata.normalize("NFD", line.casefold())
                out += "".join(c if c.isalpha() else " " for c in base
                               if not unicodedata.category(c).startswith("M")).split()
    return out


def slope(freq, a, b):
    xs = [log(r) for r in range(a, b + 1)]
    ys = [log(f) for f in freq[a - 1:b]]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def fit(tokens):
    ranked = sorted(Counter(tokens).items(), key=lambda kv: (-kv[1], kv[0]))
    freq = [n for _, n in ranked]
    if len(freq) < 300:
        raise ValueError(f"only {len(freq)} types")
    head, body = slope(freq, 1, 10), slope(freq, 11, 300)
    return ranked, head, body, body - head


def cut(words, n):
    if len(words) < n:
        raise ValueError(f"text of {len(words)} tokens is shorter than {n}")
    start = floor(.45 * (len(words) - n))
    return words[start:start + n]


def save(path, header, rows):
    path.write_text("".join(",".join(map(str, r)) + "\n" for r in [header, *rows]), encoding="utf-8")


def main(dl, meddl, out):
    out.mkdir(parents=True, exist_ok=True)
    herne = meddl / HERNE
    inputs = [dl / "ivtff/ZL3b-n.txt", dl / "ivtff/IT2a-n.txt",
              *(dl / f"bible/{b}.xml" for b in BIBLES), herne]
    save(out / "inputs.csv", ["file", "sha256"],
         [[p.parent.name + "/" + p.name, sha256(p.read_bytes()).hexdigest()] for p in inputs])

    cells = {}
    for reading in ("ZL3b", "IT2a"):
        cells |= cells_of(dl / f"ivtff/{reading}-n.txt", reading)
    texts = {b: bible_words(dl / f"bible/{b}.xml") for b in BIBLES}
    texts["H1"] = h1_words(meddl)

    rows = []
    for reading, lang in CELLS:
        name = f"{reading}-{lang}"
        tokens = cells[reading, lang]
        ranked, head, body, c = fit(tokens)
        save(out / f"ranks_{name}.csv", ["rank", "type", "count"],
             [[i, w, n] for i, (w, n) in enumerate(ranked, 1)])
        rows.append([name, "manuscript", len(tokens), len(ranked), head, body, c])
        for text, words in texts.items():
            ranked, head, body, c = fit(cut(words, len(tokens)))
            rows.append([name, text, len(tokens), len(ranked), head, body, c])
    save(out / "recount.csv", ["cell", "text", "tokens", "types", "head_slope", "body_slope", "C"], rows)
    save(out / "lengths.csv", ["text", "tokens"], [[k, len(v)] for k, v in texts.items()])
    for r in rows:
        print(f"{r[0]:8} {r[1]:10} {r[2]:6} {r[3]:5} {r[6]:+.6f}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
