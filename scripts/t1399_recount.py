"""Recount of T177 under the reviewed code's conventions, with one-step variants.
Usage: t1399_recount.py DL OUT"""
import csv
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from math import exp, lgamma
from pathlib import Path
from statistics import median

DL, OUT = Path(sys.argv[1]), Path(sys.argv[2])


def voynich(lang, braces="keep", loci="paragraph", apostrophe="drop"):
    pages, langs = {}, {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").split("\n"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            langs[head[1]] = head[2]
            continue
        kind = r"P\w?" if loci == "paragraph" else r"\w\w?"
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?" + kind + r">\s*(.*)", raw)
        if not m or langs.get(m[1]) != lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        if braces == "drop":
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        if apostrophe == "strip":
            t = t.replace("'", "")
        words = [w for w in re.split(r"[.,]", t.strip()) if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault(m[1], []).extend(words)
    return list(pages.values())


def cut(words):
    words = words[:60000]
    return [words[i:i + 170] for i in range(0, len(words) - 169, 170)]


def latin():
    root = ET.parse(DL / "bible/Latin.xml").getroot()
    out = []
    for seg in root.iter("seg"):
        text = unicodedata.normalize("NFC", "".join(seg.itertext()).lower())
        out += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
    return cut(out)


def plain(text):
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def dioscorides(notes="keep"):
    raw = (DL / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    if notes == "drop":
        raw = re.sub(r"<note\b[^>]*/>|<note\b[^>]*>.*?</note>", " ", raw, flags=re.S)
    out = []
    # the first two pieces are the header and the preface
    for chapter in re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)[2:]:
        words = re.findall("[α-ως]+", plain(re.sub(r"<[^>]*>", " ", chapter)))
        if len(words) > 5:
            out += words
    return cut(out)


def lchoose(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def stat(pages, expected="binomial", middle="upper"):
    sizes = [len(p) for p in pages]
    total = sum(sizes)
    tokens = Counter(w for p in pages for w in p)
    found = Counter(w for p in pages for w in set(p))
    ratios = []
    for w, n in tokens.items():
        if n < 20:
            continue
        if expected == "binomial":
            e = sum(1 - (1 - n / total) ** s for s in sizes)
        else:
            base = lchoose(total, n)
            e = sum(1 - (exp(lchoose(total - s, n) - base) if total - s >= n else 0) for s in sizes)
        ratios.append(found[w] / e)
    ratios.sort()
    mid = ratios[len(ratios) // 2] if middle == "upper" else median(ratios)
    return len(pages), total, len(ratios), mid


SETS = ["A", "B", "Latin", "Dioscorides"]


def pages_of(name, braces="keep", loci="paragraph", apostrophe="drop", notes="keep"):
    if name in ("A", "B"):
        return voynich(name, braces, loci, apostrophe)
    return latin() if name == "Latin" else dioscorides(notes)


VARIANTS = [
    ("reviewed, committed loader (braces kept)", {}, {}),
    ("logged-era loader (braces dropped)", {"braces": "drop"}, {}),
    ("all locus types", {"loci": "all"}, {}),
    ("apostrophes removed, word kept", {"apostrophe": "strip"}, {}),
    ("expected without replacement (hypergeometric)", {}, {"expected": "hypergeometric"}),
    ("median averages the two middle ratios", {}, {"middle": "mean"}),
    ("Dioscorides notes removed", {"notes": "drop"}, {}),
]

with OUT.open("w", newline="") as fh:
    out = csv.writer(fh, lineterminator="\n")
    out.writerow(["variant", "set", "pages", "tokens", "types", "median"])
    for label, load, how in VARIANTS:
        for name in SETS:
            p, n, t, m = stat(pages_of(name, **load), **how)
            out.writerow([label, name, p, n, t, f"{m:.6f}"])
