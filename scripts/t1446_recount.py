"""Label and other word types on two or more pages, by paragraph-count band."""
import argparse
import csv
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

BANDS = (("1", 1, 1), ("2-3", 2, 3), ("4-9", 4, 9), ("10+", 10, 10**9))
LOCUS = re.compile(r"<(f\w+)\.\w+,[^>A-Z]*([A-Z])\w*>\s*(.*)")


def clean(text, keep_braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}]", "", text) if keep_braces else re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def voynich(path, keep_braces):
    running, labels = defaultdict(list), set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        page, kind, text = match.groups()
        if kind == "P":
            running[page] += clean(text, keep_braces)
        elif kind == "L":
            labels.update(clean(text, keep_braces))
    return running, labels


def greek(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.findall(r"[^\W\d_]+", text)


def text_of(element, notes):
    """Text of an element, with every tag read as a space."""
    parts = [element.text or ""]
    for child in element:
        if notes or child.tag.rsplit("}", 1)[-1] != "note":
            parts.append(text_of(child, notes))
        parts.append(child.tail or "")
    return " ".join(parts)


def dioscorides(path):
    running, labels = {}, set()
    books = [d for d in ET.parse(path).iter() if d.get("subtype") == "book"]
    for book in books:
        for div in book.iter():
            if div.get("subtype") != "chapter":
                continue
            words = greek(text_of(div, True))
            if not words:
                continue
            running[(book.get("n"), div.get("n"), len(running))] = words
            body = greek(text_of(div, False))
            if div.get("n") != "preface" and body:
                labels.add(body[0])
    return running, labels


def table(running, labels):
    count, pages = Counter(), defaultdict(set)
    for page, words in running.items():
        for word in words:
            count[word] += 1
            pages[word].add(page)
    rows = []
    for name, low, high in BANDS:
        row = {"band": name}
        for group, wanted in (("label", True), ("other", False)):
            types = [w for w in count if low <= count[w] <= high and (w in labels) == wanted]
            many = sum(len(pages[w]) >= 2 for w in types)
            row[f"{group}_types"] = len(types)
            row[f"{group}_on2"] = many
            row[f"{group}_pct"] = 100 * many / len(types) if types else 0.0
        row["passes"] = int(row["other_pct"] - row["label_pct"] >= 10)
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="the dl folder")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    zl = args.data / "ivtff" / "ZL3b-n.txt"
    corpora = [
        ("dioscorides", dioscorides(args.data / "dioscorides" / "dioscorides.xml")),
        ("voynich_braces_kept", voynich(zl, True)),
        ("voynich_braces_deleted", voynich(zl, False)),
    ]
    rows = []
    for name, (running, labels) in corpora:
        print(f"{name}: pages {len(running)}, tokens {sum(map(len, running.values()))}, "
              f"label types {len(labels)}")
        for row in table(running, labels):
            rows.append({"corpus": name, **row})
    for row in rows:
        row["label_pct"] = f"{row['label_pct']:.4f}"
        row["other_pct"] = f"{row['other_pct']:.4f}"
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    csv.writer(sys.stdout, lineterminator="\n").writerows([list(rows[0])] + [list(r.values()) for r in rows])


if __name__ == "__main__":
    main()
