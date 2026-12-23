"""Blind recount of T177 from the plan in results/t1399/plan.md."""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from math import lgamma, exp
from pathlib import Path
from statistics import median

DL = Path(sys.argv[1])


def voynich(lang):
    pages, cur, on = [], None, False
    for line in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            on = f"$L={lang}" in line
            if on:
                cur = []
                pages.append(cur)
            continue
        m = re.match(r"<f[^>]*>\s+(.*)", line)
        if not m or not on:
            continue
        t = re.sub(r"<![^>]*>", "", m.group(1))
        t = re.sub(r"<[-~]>", " ", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"[{}']", "", t)
        cur.extend(w for w in re.split(r"[.,\s]+", t) if re.fullmatch("[a-z]+", w))
    return pages


def cut(words):
    words = words[:60000]
    return [words[i:i + 170] for i in range(0, len(words) - 169, 170)]


def latin():
    root = ET.parse(DL / "bible/Latin.xml").getroot()
    text = " ".join("".join(s.itertext()) for s in root.iter("seg"))
    return cut(re.findall(r"[^\W\d_]+", text.lower()))


def dioscorides():
    root = ET.parse(DL / "dioscorides/dioscorides.xml").getroot()
    tei = "{http://www.tei-c.org/ns/1.0}"
    out = []

    def walk(e):
        if e.tag != tei + "note":
            out.append(e.text or "")
            for c in e:
                walk(c)
        out.append(e.tail or "")

    walk(root.find(f".//{tei}body"))
    text = unicodedata.normalize("NFD", " ".join(out))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return cut(re.findall(r"[^\W\d_]+", text))


def lchoose(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def stat(pages):
    sizes = [len(p) for p in pages]
    total = sum(sizes)
    tok = Counter(w for p in pages for w in p)
    obs = Counter(w for p in pages for w in set(p))
    ratios = []
    for w, n in tok.items():
        if n < 20:
            continue
        base = lchoose(total, n)
        e = sum(1 - (exp(lchoose(total - s, n) - base) if total - s >= n else 0) for s in sizes)
        ratios.append(obs[w] / e)
    return len(pages), total, len(ratios), median(ratios)


print("set,pages,tokens,types,median")
for name, pages in [("A", voynich("A")), ("B", voynich("B")),
                    ("Latin", latin()), ("Dioscorides", dioscorides())]:
    p, n, t, m = stat(pages)
    print(f"{name},{p},{n},{t},{m:.6f}")
