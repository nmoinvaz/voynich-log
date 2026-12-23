"""Edge information of Voynich lines and Greek prose units, standard library only."""
import math
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"


def voynich(lang, drop_braces):
    units, page = [], None
    for line in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            found = re.search(r"\$L=(\w)", line)
            page = found.group(1) if found else None
            continue
        locus = re.match(r"<f[\w.]+,.(\w)\w*>\s+(.*)", line)
        if not locus or locus.group(1) != "P" or page != lang:
            continue
        text = re.sub(r"<!.*?>", "", locus.group(2))
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if drop_braces:
            text = re.sub(r"\{.*?\}", "", text)
        text = re.sub(r"@\d+;", "*", text)
        text = re.sub(r"[{}'\s]", "", text)
        units.append([w for w in re.split(r"[.,]", text) if w])
    return [u for u in units if len(u) >= 3]


def body_text(book):
    ns = "{http://www.tei-c.org/ns/1.0}"
    skip = {ns + t for t in ("note", "head", "bibl", "rdg")}
    out = []

    def walk(el):
        if el.tag not in skip:
            out.append(el.text or "")
            for child in el:
                walk(child)
                out.append(child.tail or "")

    walk(ET.parse(DL / book / f"{book}.xml").getroot().find(f".//{ns}body"))
    return "".join(out)


def greek(book, commas):
    # NFD maps the Greek question mark to ";" and the raised dot to U+00B7
    text = unicodedata.normalize("NFD", body_text(book))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    marks = ".;:!?\u00b7" + ("," if commas else "")
    pieces = re.split(f"[{re.escape(marks)}]", text)
    units = [re.findall(r"[^\W\d_]+", p) for p in pieces]
    return [u for u in units if len(u) >= 3]


def entropy(counts):
    total = sum(counts)
    return -sum(c / total * math.log2(c / total) for c in counts if c)


def info(units, edge):
    pairs = Counter()
    for u in units:
        for i, w in enumerate(u):
            if edge == "first":
                pairs[w[0], i == 0] += 1
            else:
                pairs[w[-1], i == len(u) - 1] += 1
    symbols, flags = Counter(), Counter()
    for (s, f), n in pairs.items():
        symbols[s] += n
        flags[f] += n
    hf = entropy(flags.values())
    return (entropy(symbols.values()) + hf - entropy(pairs.values())) / hf


def rows(drop_braces):
    yield "Voynich A lines", voynich("A", drop_braces)
    yield "Voynich B lines", voynich("B", drop_braces)
    for book in ("herodotus", "dioscorides"):
        yield f"{book} sentences", greek(book, False)
        yield f"{book} clauses", greek(book, True)


if __name__ == "__main__":
    for drop in (False, True):
        print("braces deleted" if drop else "braces kept")
        for name, units in rows(drop):
            print(f"{name},{len(units)},{100 * info(units, 'first'):.4f},{100 * info(units, 'last'):.4f}")
