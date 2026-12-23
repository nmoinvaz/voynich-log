"""Recount of page-to-page novelty bursts. Usage: t1363_recount.py DATA_DIR OUT_DIR"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from statistics import median


def voynich_pages(path, lang):
    pages, current = [], None
    for line in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s+(<!.*>)?", line)
        if head:
            variables = dict(re.findall(r"\$(\w)=(\w+)", head.group(2) or ""))
            current = {"name": head.group(1), "vars": variables, "tokens": []}
            pages.append(current)
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w?>\s*(.*)", line)
        if not locus or locus.group(1) != "P":
            continue
        text = re.sub(r"<[-~]>", " ", locus.group(2))
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), text)
        current["tokens"] += [t for t in re.split(r"[.,\s]+", text) if t]
    return [p for p in pages if p["vars"].get("L") == lang and len(p["tokens"]) >= 50]


def pliny_words(path):
    ns = "{http://www.tei-c.org/ns/1.0}"
    skip = {ns + "note", ns + "bibl", ns + "head"}
    parts = []

    def walk(element):
        if element.tag not in skip:
            parts.append(element.text or "")
            for child in element:
                walk(child)
                parts.append(child.tail or "")

    for book in ET.parse(path).getroot().iter(ns + "div"):
        if book.get("subtype") == "book" and book.get("n") in {str(n) for n in range(20, 28)}:
            walk(book)
            parts.append(" ")
    return re.findall(r"[^\W\d_]+", "".join(parts).lower())


def cut(words, sizes):
    pages, start = [], 0
    for size in sizes:
        pages.append(words[start:start + size])
        start += size
    if start > len(words):
        raise SystemExit("text too short")
    return pages


def score(pages, names):
    seen, novelty = set(), []
    for tokens in pages:
        new = set(tokens) - seen
        novelty.append(len(new) / len(tokens))
        seen |= new
    residual = [v - median(novelty[max(0, i - 4):i] + novelty[i + 1:i + 5])
                for i, v in enumerate(novelty)]
    centre = median(residual)
    scale = 1.4826 * median(abs(r - centre) for r in residual)
    z = [r / scale for r in residual]
    bursts = [i for i, v in enumerate(z) if v >= 3]
    return {
        "pages": len(pages),
        "bursts": len(bursts),
        "per100": 100 * len(bursts) / len(pages),
        "max_z": max(z),
        "burst_pages": [names[i] for i in bursts],
        "series": [[names[i], len(pages[i]), round(novelty[i], 6), round(residual[i], 6),
                    round(z[i], 4)] for i in range(len(pages))],
    }


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    words = pliny_words(data / "pliny" / "phi0978.phi001.perseus-lat2.xml")
    result = {"pliny_words": len(words)}
    for lang in "AB":
        pages = voynich_pages(data / "ivtff" / "ZL3b-n.txt", lang)
        names = [p["name"] for p in pages]
        voynich = score([p["tokens"] for p in pages], names)
        voynich["burst_vars"] = {p["name"]: p["vars"] for p in pages
                                 if p["name"] in voynich["burst_pages"]}
        cuts = cut(words, [len(p["tokens"]) for p in pages])
        result[lang] = {"voynich": voynich,
                        "pliny": score(cuts, [f"p{i + 1}" for i in range(len(cuts))])}
    (out / "counts.json").write_text(json.dumps(result, indent=1) + "\n")
    print("pliny words", len(words))
    for lang in "AB":
        for text, r in result[lang].items():
            print(lang, text, r["pages"], r["bursts"], f"{r['per100']:.3f}", f"{r['max_z']:.3f}",
                  r["burst_pages"])


if __name__ == "__main__":
    main()
