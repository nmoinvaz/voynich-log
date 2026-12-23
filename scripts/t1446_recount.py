"""Label and other word types on two or more pages, by paragraph-count band.

Usage: t1446_recount.py DL OUTDIR (run from the repository root)
"""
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


def clean(text, keep_braces, split_tilde=False, drop_apostrophe=False):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if split_tilde:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"[{}]", "", text) if keep_braces else re.sub(r"\{[^}]*\}", "", text)
    if drop_apostrophe:
        text = text.replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def voynich(path, para_braces, label_braces, rosettes=False, **how):
    """Paragraph words by page and the set of label words; the two flags say whether {...} letters stay."""
    running, labels = defaultdict(list), set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        page, kind, text = match.groups()
        if not rosettes and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        if kind == "P":
            words = clean(text, para_braces, **how)
            if words:
                running[page] += words
        elif kind == "L":
            labels.update(clean(text, label_braces, **how))
    return running, labels


def greek(text, greek_only=False):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.findall("[α-ως]+" if greek_only else r"[^\W\d_]+", text)


def text_of(element, notes):
    """Text of an element, with every tag read as a space."""
    parts = [element.text or ""]
    for child in element:
        if notes or child.tag.rsplit("}", 1)[-1] != "note":
            parts.append(text_of(child, notes))
        parts.append(child.tail or "")
    return " ".join(parts)


CHAPTER = r'<div type="textpart" subtype="chapter" n="([^"]*)">'


def dioscorides_reviewed(path, greek_only=True, keep_first=False, preface_names=True, minimum=6, headings=True):
    """Chapters as the text between chapter start tags; the first word of each is its name."""
    raw = path.read_text(encoding="utf-8")
    if not headings:
        raw = re.sub(r"<head>.*?</head>|</body>.*", " ", raw, flags=re.S)
    parts = re.split(CHAPTER, raw)
    chapters = list(zip(parts[1::2], parts[2::2]))
    running, labels = {}, set()
    for index, (number, chunk) in enumerate(chapters):
        if index == 0 and not keep_first:
            continue
        words = greek(re.sub(r"<[^>]*>", " ", chunk), greek_only)
        if len(words) < minimum:
            continue
        running[index] = words
        if preface_names or number != "preface":
            labels.add(words[0])
    return running, labels


def dioscorides_blind(path):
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


LOGGED = "results/t093_094_145_146_148.md"
# printed values: band -> (label types, label share, other types, other share), report line
PRINTED = {
    "dioscorides": {"1": (70, "0.0", 17694, "0.0", 18), "2-3": (178, "59.0", 6595, "71.2", 19),
                    "4-9": (295, "83.4", 3132, "96.5", 20), "10+": (128, "99.2", 1751, "100.0", 21)},
    "voynich": {"1": (63, "0.0", 4680, "0.0", 22), "2-3": (70, "98.6", 1074, "98.4", 23),
                "4-9": (74, "100.0", 530, "100.0", 24), "10+": (140, "100.0", 348, "100.0", 25)},
}
COLUMNS = ("label_types", "label_pct", "other_types", "other_pct")


def measure(corpus):
    running, labels = corpus
    return table(running, labels), len(running), sum(map(len, running.values()))


def cells(rows):
    return [f"{row[c]:.1f}" if c.endswith("pct") else str(row[c]) for row in rows for c in COLUMNS]


def write(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="the dl folder")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    zl = args.data / "ivtff" / "ZL3b-n.txt"
    xml = args.data / "dioscorides" / "dioscorides.xml"

    greek_reviewed = measure(dioscorides_reviewed(xml))
    variants = {
        ("dioscorides", "reviewed"): greek_reviewed,
        ("dioscorides", "blind"): measure(dioscorides_blind(xml)),
        ("voynich", "pre_t155_reader"): measure(voynich(zl, False, True)),
        ("voynich", "committed_reader"): measure(voynich(zl, True, True)),
        ("voynich", "braces_deleted_everywhere"): measure(voynich(zl, False, False)),
        ("voynich", "blind_braces_kept"): measure(voynich(zl, True, True, rosettes=True, split_tilde=True,
                                                          drop_apostrophe=True)),
    }
    out = []
    for (corpus, reading), (rows, pages, tokens) in variants.items():
        for row in rows:
            out.append([corpus, reading, pages, tokens, row["band"], row["label_types"], row["label_on2"],
                        f"{row['label_pct']:.4f}", row["other_types"], row["other_on2"],
                        f"{row['other_pct']:.4f}", row["passes"]])
    write(args.out / "recount.csv", ["corpus", "reading", "pages", "tokens", "band", "label_types", "label_on2",
                                    "label_pct", "other_types", "other_on2", "other_pct", "passes"], out)

    # F154 was logged after T155 (F152) made the shared reader keep brace letters
    judged = {"dioscorides": variants["dioscorides", "reviewed"][0],
              "voynich": variants["voynich", "committed_reader"][0]}
    before_t155 = {"dioscorides": judged["dioscorides"], "voynich": variants["voynich", "pre_t155_reader"][0]}
    checks = []

    def add(name, where, logged, recount, other):
        checks.append([name, where, logged, recount, "exact", "yes", "yes" if logged == recount else "no", other])

    for corpus, bands in PRINTED.items():
        for row, old_row in zip(judged[corpus], before_t155[corpus]):
            *values, line = bands[row["band"]]
            for column, logged, mine, theirs in zip(COLUMNS, values, cells([row]), cells([old_row])):
                add(f"{corpus} {row['band']} {column}", f"{LOGGED}:{line}", str(logged), mine, theirs)
    f154 = [("dioscorides", "2-3", "59.0", "71.2"), ("dioscorides", "4-9", "83.4", "96.5"),
            ("dioscorides", "10+", "99.2", "100.0"), ("voynich", "2-3", "98.6", "98.4"),
            ("voynich", "4-9", "100.0", "100.0"), ("voynich", "10+", "100.0", "100.0")]
    for corpus, band, *values in f154:
        index = [row["band"] for row in judged[corpus]].index(band)
        for column, logged, mine, theirs in zip(("label_pct", "other_pct"), values,
                                                cells([judged[corpus][index]])[1::2],
                                                cells([before_t155[corpus][index]])[1::2]):
            add(f"F154 {corpus} {band} {column}", "findings.csv:155", logged, mine, theirs)
    passing = {c: sum(r["passes"] for r in judged[c]) for c in judged}
    other = {c: sum(r["passes"] for r in before_t155[c]) for c in before_t155}
    add("dioscorides passing bands", f"{LOGGED}:27", "2", str(passing["dioscorides"]), str(other["dioscorides"]))
    add("voynich passing bands", f"{LOGGED}:27", "0", str(passing["voynich"]), str(other["voynich"]))
    outcome = ["passes" if n["dioscorides"] >= 3 else "fails" for n in (passing, other)]
    add("control outcome", f"{LOGGED}:27", "fails", outcome[0], outcome[1])
    calls = ["control-failed" if o == "fails" else "control passes" for o in outcome]
    add("call", "findings.csv:155", "control-failed", calls[0], calls[1])
    write(args.out / "checks.csv",
          ["name", "source", "T094", "recount", "tolerance", "deciding", "pass", "pre_t155_reader"], checks)

    base = cells(greek_reviewed[0])
    toggles = [
        ("dioscorides", "tokenizer: every letter run, Latin apparatus included", dict(greek_only=False)),
        ("dioscorides", "first chapter div (book 1 preface) kept", dict(keep_first=True)),
        ("dioscorides", "later prefaces give no name", dict(preface_names=False)),
        ("dioscorides", "chapters of 1-5 words kept", dict(minimum=1)),
        ("dioscorides", "book headings and back matter left out", dict(headings=False)),
    ]
    effects = []
    for corpus, step, change in toggles:
        rows = measure(dioscorides_reviewed(xml, **change))[0]
        effects.append([corpus, step, sum(a != b for a, b in zip(base, cells(rows))),
                        sum(r["passes"] for r in rows)])
    base = cells(judged["voynich"])
    for step, change in (("{...} letters deleted in paragraphs (pre-T155)", dict(para_braces=False)),
                         ("{...} letters deleted in paragraphs and labels", dict(para_braces=False, label_braces=False)),
                         ("<~> splits words", dict(split_tilde=True)),
                         ("apostrophes deleted, word kept", dict(drop_apostrophe=True)),
                         ("fRos folios included", dict(rosettes=True))):
        rows = measure(voynich(zl, **{"para_braces": True, "label_braces": True, **change}))[0]
        effects.append(["voynich", step, sum(a != b for a, b in zip(base, cells(rows))),
                        sum(r["passes"] for r in rows)])
    write(args.out / "effects.csv", ["corpus", "alternative", "values_changed_of_16", "passing_bands"], effects)

    for row in checks:
        if row[6] == "no" or row[3] != row[7]:
            print(",".join(row))
    for row in effects:
        print(",".join(map(str, row)))
    print(f"checks {len(checks)}, failing {sum(r[6] == 'no' for r in checks)}")
    for key, (rows, pages, tokens) in variants.items():
        print(*key, pages, tokens, *cells(rows))


if __name__ == "__main__":
    main()
